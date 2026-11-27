"""Web server for the Siemon patient companion.

Serves the frontend (frontend/index.html and the robot images) and the chat
API that the frontend calls:

    POST /api/chat
    {"question": "...", "history": [{"role": "user"|"assistant", "content": "..."}],
     "lang": "de"|"en"}
    -> {"answer": "...", "blocked": true|false}

"blocked" means the classifier judged the question medical; the frontend then
shows its own refusal and sends the patient to reception.

Every page and API call is password protected (HTTP Basic Auth), so knowing
the server's address is not enough to use the prototype.

Run:
    export GEMINI_API_KEY=...
    export DEMO_PASSWORD=...                      # required; username is "demo"
    .venv/bin/uvicorn server:app --app-dir src                  # this computer only
    .venv/bin/uvicorn server:app --app-dir src --host 0.0.0.0   # reachable from tablets on the network
then open http://localhost:8000
"""

import base64
import binascii
import logging
import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from google.genai import errors
from pydantic import BaseModel, Field

from chatbot import _load_index, answer

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
DEMO_USER = os.environ.get("DEMO_USER", "demo")
MIN_PASSWORD_LENGTH = 10
log = logging.getLogger("uvicorn.error")


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class ChatRequest(BaseModel):
    # Limits keep a single tablet from sending huge (and costly) requests.
    question: str = Field(min_length=1, max_length=1000)
    history: list[Message] = Field(default_factory=list, max_length=40)
    lang: Literal["de", "en"] | None = None


class ChatResponse(BaseModel):
    answer: str
    blocked: bool


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        raise RuntimeError("Set GEMINI_API_KEY before starting the server.")
    if len(os.environ.get("DEMO_PASSWORD", "")) < MIN_PASSWORD_LENGTH:
        raise RuntimeError(
            f"Set DEMO_PASSWORD (at least {MIN_PASSWORD_LENGTH} characters) "
            "before starting the server."
        )
    _load_index()  # load the embedding model now, not on the first question
    yield


# No /docs, /redoc or /openapi.json: they would advertise the API to anyone.
app = FastAPI(
    title="Siemon patient companion",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


def _authorized(header: str | None) -> bool:
    """Check an "Authorization: Basic ..." header against DEMO_USER / DEMO_PASSWORD."""
    if not header or not header.startswith("Basic "):
        return False
    try:
        user, _, password = base64.b64decode(header[6:]).decode("utf-8").partition(":")
    except (binascii.Error, UnicodeDecodeError):
        return False
    # compare_digest takes the same time whether the guess is close or not.
    user_ok = secrets.compare_digest(user.encode(), DEMO_USER.encode())
    password_ok = secrets.compare_digest(
        password.encode(), os.environ.get("DEMO_PASSWORD", "").encode()
    )
    return user_ok and password_ok


@app.middleware("http")
async def require_password(request: Request, call_next):
    """Protect every route, the frontend files included."""
    if not _authorized(request.headers.get("authorization")):
        return Response(
            "Login required",
            status_code=401,
            headers={"WWW-Authenticate": 'Basic realm="Siemon demo", charset="UTF-8"'},
        )
    return await call_next(request)


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    try:
        result = answer(
            req.question, [m.model_dump() for m in req.history], lang=req.lang
        )
    except errors.APIError as e:
        # Rate limit, bad key, Gemini outage: nothing is answered, and the
        # frontend falls back to its built-in FAQ or "please ask reception".
        log.error("Gemini API error: %s", e)
        raise HTTPException(status_code=503, detail="Answer service unavailable")
    return ChatResponse(answer=result["answer"], blocked=result["blocked"])


# Mounted last so /api/... routes take precedence. html=True serves index.html at "/".
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
