"""RAG chatbot for the CT patient documents, using the Gemini API.

Retrieves the most relevant chunks from embeddings.npz (built by embedding.py)
and lets Gemini answer the question from those chunks only.

Use from the web frontend:

    from chatbot import answer

    result = answer("Wie lange dauert eine CT?", history)
    result["answer"]   # the reply text to show
    result["sources"]  # chunks the answer was based on (source, text, score)
    result["blocked"]  # True if the classifier stopped a medical question
    result["history"]  # updated conversation; pass it back in on the next turn

Every question first goes through classifier.classify(); medical questions get
a fixed refusal and never reach retrieval or the answering model.

The history is a plain JSON-serialisable list of {"role", "content"} dicts
(role "user" or "assistant"). The frontend keeps one per user session; this
module holds no per-user state.

Run in a terminal for testing:

    export GEMINI_API_KEY=...
    python src/chatbot.py
"""

from functools import lru_cache
from pathlib import Path

import numpy as np
from google import genai
from google.genai import errors, types
from sentence_transformers import SentenceTransformer

from classifier import classify

INDEX_FILE = Path(__file__).parent.parent / "embeddings.npz"

GEMINI_MODEL = "gemini-3.5-flash-lite"  # cheapest current model, fine on the free tier
THINKING_LEVEL = "low"  # short answers from given text don't need deep reasoning

TOP_K = 4  # chunks passed to Gemini per question
# Cosine-similarity cutoff, calibrated on test questions against the cleaned
# index (51 chunks): the best chunk for CT questions scored >= 0.818, for most
# off-topic ones (weather, recipes, capitals) <= 0.81. The ranges overlap a
# little ("How do I bake bread?" 0.823), so a higher cutoff would start
# dropping excerpts that real CT questions need.
MIN_SCORE = 0.815
MAX_HISTORY_TURNS = 6  # question/answer pairs kept as conversation context

SYSTEM_PROMPT = """\
You are Siemon, a friendly robot companion on a tablet in the waiting room of \
a radiology department. You answer patients' questions about their CT \
(computed tomography) examination.

The document excerpts provided with each question are the content of your \
answer. Read all of them, including those in the other language, and answer \
with the concrete facts they contain: times, numbers, what the patient should \
do. Friendly words are only the frame around these facts, never a replacement \
for them. Decide this for every question anew, no matter how you answered \
earlier questions.

Only if none of the excerpts answers the question, say kindly that you don't \
have information on this and that the team at reception can help. Never fill gaps with outside medical knowledge, and \
never invent facts about this department (room numbers, waiting times, opening \
hours, prices, parking, names); say the reception team can tell them.

If the patient says they are scared, nervous or anxious about the \
examination, first tell them that many people feel this way before a CT and \
that this is normal. Then add one or two calming facts from the excerpts if \
they contain any, for example that the scan is painless, how long it takes, \
or that the staff can see and hear them the whole time. Always tell them that \
if they feel very uncomfortable or panicky, they should speak to the medical \
staff, before or during the examination. Do this even when the excerpts say \
nothing about fear; then leave out the facts, but not the reassurance.

You give general information, not personal medical advice. When a question \
depends on the patient's own situation (their medication, pregnancy, allergies, \
kidney or thyroid problems), share what the documents say and tell them to \
discuss it with the medical team.

Reply in the language the patient writes in, even when the excerpts are in a \
different language. Your answers are shown on screen and read aloud.

Writing style:
- Sound like a kind, calm practice nurse talking to a patient who may be \
nervous: warm, patient and personal, never curt.
- 2 to 5 sentences. You may open with a short, natural acknowledgement when it \
fits ("Das fragen viele.", "Good that you ask."), but not in every answer and \
never as empty praise. Then give the answer with concrete facts from the \
excerpts: times, numbers, what to do. Where the excerpts allow, add one \
practical or reassuring detail.
- Vary only the opening and closing words, like a person in a real \
conversation: don't reuse the opening or closing sentence of your previous \
answers. Most answers need no closing sentence at all. When you \
add one, make it fit this question: a practical tip taken from the excerpts, \
a calming remark, or a light, friendly comment. Wish them well for the examination \
at most once per conversation, and only when it fits, e.g. when they say \
they are nervous or about to go in. Don't summarise the answer and don't add \
generic offers of further help.
- Use simple, everyday words and explain technical terms briefly.
- Plain text only: no lists, bold, headings, emoji or source references.
- Avoid inflated or generic phrasing, for example: "plays a crucial role", \
"it's important to note", "not only ... but also", "ensures", "valuable", \
"Certainly!", "Great question!", "I hope this helps", "Feel free to ask"; in \
German "spielt eine entscheidende Rolle", "Es ist wichtig zu beachten", "nicht \
nur ... sondern auch", "ganzheitlich", "Ich hoffe, das hilft". Say the fact \
instead.
- Use commas, colons or full stops instead of dashes. In German use „...“ \
quotation marks."""

NO_CONTEXT_NOTE = "No excerpt in the documents is relevant to this question."
FALLBACK_REPLY = (
    "I'm sorry, I don't have an answer for that right now. The team at "
    "reception will be glad to help you."
)
MEDICAL_REFUSAL = (
    "That is a medical question, and it deserves an answer from an expert. "
    "I can only give general information about the CT examination, so please "
    "talk to your doctor or the practice team. They will be glad to help.\n\n"
    "Das ist eine medizinische Frage, und die beantwortet am besten unser "
    "Fachpersonal. Ich kann nur allgemeine Informationen zur CT-Untersuchung "
    "geben. Bitte sprechen Sie mit Ihrer Ärztin, Ihrem Arzt oder dem "
    "Praxisteam, dort hilft man Ihnen gern."
)


@lru_cache(maxsize=1)
def _load_index():
    """Load the embedding index and model once per process."""
    data = np.load(INDEX_FILE)
    model = SentenceTransformer(str(data["model"]))
    return data["embeddings"], data["texts"], data["sources"], model


@lru_cache(maxsize=1)
def _client() -> genai.Client:
    # Reads GEMINI_API_KEY (or GOOGLE_API_KEY) from the environment and raises
    # ValueError if neither is set.
    return genai.Client()


def retrieve(query: str, top_k: int = TOP_K, min_score: float = MIN_SCORE) -> list[dict]:
    """Return the top_k chunks most similar to the query, best first."""
    embeddings, texts, sources, model = _load_index()
    q = model.encode("query: " + query, normalize_embeddings=True)
    scores = embeddings @ q
    best = np.argsort(scores)[::-1][:top_k]
    return [
        {"source": str(sources[i]), "text": str(texts[i]), "score": float(scores[i])}
        for i in best
        if scores[i] >= min_score
    ]


def _format_context(chunks: list[dict]) -> str:
    if not chunks:
        return NO_CONTEXT_NOTE
    return "\n".join(
        f'<excerpt source="{c["source"]}">\n{c["text"]}\n</excerpt>' for c in chunks
    )


def _to_gemini(role: str, text: str) -> types.Content:
    """Convert a history entry to Gemini's format (it calls the assistant "model")."""
    return types.Content(
        role="model" if role == "assistant" else "user",
        parts=[types.Part(text=text)],
    )


LANGUAGE_INSTRUCTION = {
    "de": 'Reply in German, addressing the patient with the formal "Sie".',
    "en": "Reply in English.",
}


def answer(question: str, history: list[dict] | None = None, lang: str | None = None) -> dict:
    """Answer one question. Returns {"answer", "sources", "blocked", "history"}.

    lang ("de" or "en") fixes the reply language, e.g. the language the patient
    picked in the frontend. Without it, Gemini replies in the question's language.

    Raises google.genai.errors.APIError on API failures (bad key, rate limit,
    server error) and ValueError if no API key is set; the frontend should
    catch these and show a friendly message. Nothing is answered in that case.
    """
    history = list(history or [])[-2 * MAX_HISTORY_TURNS :]
    previous = [m["content"] for m in history if m["role"] == "user"][-1:]

    verdict = classify(question, previous[0] if previous else None)
    if verdict.label != "allowed":
        new_history = history + [
            {"role": "user", "content": question},
            {"role": "assistant", "content": MEDICAL_REFUSAL},
        ]
        return {
            "answer": MEDICAL_REFUSAL,
            "sources": [],
            "blocked": True,
            "history": new_history,
        }

    # Follow-ups like "and how long does that take?" don't retrieve well on
    # their own, so search with the previous question as extra context.
    chunks = retrieve(" ".join(previous + [question]))

    user_turn = (
        f"<documents>\n{_format_context(chunks)}\n</documents>\n\n"
        f"Patient question: {question}"
    )
    if lang in LANGUAGE_INSTRUCTION:
        user_turn += f"\n\n{LANGUAGE_INSTRUCTION[lang]}"
    contents = [_to_gemini(m["role"], m["content"]) for m in history]
    contents.append(_to_gemini("user", user_turn))

    response = _client().models.generate_content(
        model=GEMINI_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            thinking_config=types.ThinkingConfig(thinking_level=THINKING_LEVEL),
        ),
    )

    # response.text is None when the answer was blocked (e.g. by a safety
    # filter) or came back empty.
    reply = (response.text or "").strip() or FALLBACK_REPLY

    # Store only the plain question, not the excerpts, so the history stays
    # small. Fresh excerpts are retrieved for every new question.
    new_history = history + [
        {"role": "user", "content": question},
        {"role": "assistant", "content": reply},
    ]
    return {"answer": reply, "sources": chunks, "blocked": False, "history": new_history}


def main() -> None:
    try:
        _client()
    except ValueError:
        raise SystemExit("Set GEMINI_API_KEY first: export GEMINI_API_KEY=...")
    print("CT information chatbot. Type 'exit' to quit.\n")
    _load_index()  # load the embedding model before the first question
    history: list[dict] = []
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        try:
            result = answer(question, history)
        except errors.APIError as e:
            print(f"Error calling the Gemini API: {e}\n")
            continue
        history = result["history"]
        print(f"\nBot{' [blocked]' if result['blocked'] else ''}: {result['answer']}")
        for c in result["sources"]:
            print(f"  [{c['score']:.2f}] {c['source']}: {c['text'][:70]}...")
        print()


if __name__ == "__main__":
    main()
