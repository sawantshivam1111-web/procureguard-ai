from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.pipeline import run_audit_pipeline

app = FastAPI()

class Req(BaseModel):
    tender_text: str
    router: str = 'openrouter/free'
    api_key: str = ''

@app.post('/api/audit')
def audit(r: Req):
    key = r.api_key.strip() or os.environ.get('OPENROUTER_API_KEY', '')
    if not key: raise HTTPException(400, 'Missing OPENROUTER_API_KEY')
    try: return run_audit_pipeline(api_key=key, tender_text=r.tender_text.strip(), model_slug=r.router)
    except Exception as e: raise HTTPException(400, str(e))
