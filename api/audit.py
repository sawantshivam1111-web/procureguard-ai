from http.server import BaseHTTPRequestHandler
import json, os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.pipeline import run_audit_pipeline

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            tender_text = body.get("tender_text", "").strip()
            router = body.get("router", "openrouter/free")
            api_key = body.get("api_key", "").strip() or os.environ.get("OPENROUTER_API_KEY", "")
            if not api_key:
                raise ValueError("Missing OPENROUTER_API_KEY in Vercel Environment Variables or UI input.")
            if not tender_text:
                raise ValueError("Tender text is empty.")
            res = run_audit_pipeline(api_key=api_key, tender_text=tender_text, model_slug=router)
            self._send(200, res)
        except Exception as e:
            self._send(400, {"error": str(e)})

    def _send(self, code, payload):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))
