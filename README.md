# Siemon

<p align="center"><img src="frontend/siemon_wave.webp" alt="Siemon, the robot companion, waving" width="200"></p>

Siemon is a prototype patient companion for the waiting room of a radiology department: patients use it on a tablet to learn how a CT examination works and to ask questions in German or English. A chatbot answers from a small set of CT information documents using the Gemini API, and a classifier passes medical questions on to the medical staff instead of answering them.

## Run it locally

You need Python 3.10 or newer and a Gemini API key (the free tier is enough, from https://aistudio.google.com/apikey).

```bash
cd AI-Innovation-Lab
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

export GEMINI_API_KEY=your-key
export DEMO_PASSWORD=choose-a-password   # at least 10 characters
.venv/bin/uvicorn server:app --app-dir src
```

Open http://localhost:8000 and log in with the username `demo` and your `DEMO_PASSWORD`.

The first start downloads the embedding model, so it takes a little longer. The search index (`embeddings.npz`) is included; rebuild it with `.venv/bin/python src/embedding.py` only after changing the documents in `docs/`. To use the app from a tablet on the same network, start the server with `--host 0.0.0.0` and open `http://<your-computer's-IP>:8000` on the tablet.
