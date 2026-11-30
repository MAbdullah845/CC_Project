# IntelliVision backend (FastAPI + Python compiler engine)

Run (UI opens at http://127.0.0.1:8000 , API docs at /docs):
    pip install -r requirements.txt
    uvicorn api.main:app --reload        # API docs at http://127.0.0.1:8000/docs
    python -m pytest -q                  # 20 tests

Endpoints: POST /api/v1/compile, POST /api/v1/grammar/analyze, GET /api/v1/examples, GET /api/v1/runs/{id}
Modules: compiler/{lexer,grammar,parser,semantic,ir,optimizer,backend,runtime,pipeline}.py
Input limits: 5000 characters, 500 lines. Runs are stored in SQLite (intellivision.db).
