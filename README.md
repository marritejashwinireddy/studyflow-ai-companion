# AI-powered Study Companion

A small Python web app with an AI study-coach endpoint and locally stored flashcards.

## Run (offline mode)

```bash
python app.py
```

Visit `http://localhost:8001`.

## Enable OpenAI-powered tutoring

```bash
pip install -r requirements.txt
# PowerShell
$env:OPENAI_API_KEY = "your-key"
python app.py
```

The key is never stored by the app. Without a key, the app continues in an offline coaching mode.
