# HireReady
AI placement preparation assistant.

## Run
    python -m venv .venv
    .venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env        # Mac/Linux: cp
    uvicorn app.main:app --reload

Add your API keys to .env, then open http://127.0.0.1:8000/docs

## Roadmap
1. Resume vs job description analysis (done)
2. RAG over interview notes (embeddings + vector database)
3. Mock interview agent with scoring
4. Evaluation tests
5. UI and deployment
