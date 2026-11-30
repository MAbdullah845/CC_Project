import hashlib, json, os, sqlite3, time, uuid
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from compiler.pipeline import compile_source
from compiler.grammar import analyze
from compiler.examples import EXAMPLES

app = FastAPI(title='IntelliVision API', version='1.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])
db = sqlite3.connect('intellivision.db', check_same_thread=False)
db.execute('create table if not exists runs(id text primary key, source_hash text, created real, payload text)')

class CompileReq(BaseModel):
    language: str = 'ivlang-1'
    source: str = Field(max_length=20000)
    options: dict = {}

class GrammarReq(BaseModel):
    productions: str = Field(max_length=5000)

@app.post('/api/v1/compile')
def compile_(r: CompileReq):
    if r.language != 'ivlang-1':
        raise HTTPException(400, 'Unsupported language version')
    t = time.time(); res = compile_source(r.source, r.options); rid = uuid.uuid4().hex[:12]
    res.update(run_id=rid, duration_ms=round((time.time() - t) * 1000, 2))
    db.execute('insert into runs values(?,?,?,?)', (rid, hashlib.sha256(r.source.encode()).hexdigest(), t, json.dumps(res))); db.commit()
    return res

@app.post('/api/v1/grammar/analyze')
def grammar_(r: GrammarReq): return analyze(r.productions)

@app.get('/api/v1/examples')
def examples(): return EXAMPLES

@app.get('/api/v1/runs/{run_id}')
def run(run_id: str):
    row = db.execute('select payload from runs where id=?', (run_id,)).fetchone()
    if not row: raise HTTPException(404, 'Run not found')
    return json.loads(row[0])

app.mount('/', StaticFiles(directory=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'static'), html=True), name='ui')
