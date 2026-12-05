import json
import os
import sys
import tempfile
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from agent_orchestrator import run_full_agent


class LocalAgentHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        parsed = urlparse(path).path
        if parsed.startswith("/outputs/"):
            return str(ROOT / parsed.lstrip("/"))
        if parsed == "/" or parsed == "":
            return str(ROOT / "public" / "index.html")
        return str(ROOT / "public" / parsed.lstrip("/"))

    def do_POST(self):
        if urlparse(self.path).path != "/api/run":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
            payload = json.loads(body)
            mode = payload.get("mode", "default")
            csv_text = payload.get("csv_content")
            run_tests = bool(payload.get("run_tests", True))

            data_dir = str(ROOT / "Du_lieu" / "De_04")
            out_dir = str(ROOT / "outputs_custom") if mode == "replace" else str(ROOT / "outputs")
            extra_batch = None
            replace_csv = None
            tmp_file = None

            if mode == "replay":
                extra_batch = str(ROOT / "Du_lieu" / "De_04" / "replay_batch.csv")
            elif mode in ("upload", "replace") and csv_text:
                tf = tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8")
                tf.write(csv_text)
                tf.close()
                tmp_file = tf.name
                if mode == "replace":
                    replace_csv = tf.name
                else:
                    extra_batch = tf.name

            try:
                res = run_full_agent(data_dir=data_dir, out_dir=out_dir, extra_batch=extra_batch, replace_csv=replace_csv, run_tests=run_tests)
                self._send_json(200, res)
            finally:
                if tmp_file and os.path.exists(tmp_file):
                    os.remove(tmp_file)
        except ValueError as ve:
            self._send_json(400, {"status": "STOPPED_AT_CHECKPOINT_1", "error": str(ve)})
        except Exception as ex:
            self._send_json(500, {"status": "ERROR", "error": str(ex)})

    def _send_json(self, code: int, obj: dict):
        import math
        def sanitize(v):
            if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
                return None
            if isinstance(v, dict):
                return {k: sanitize(val) for k, val in v.items()}
            if isinstance(v, list):
                return [sanitize(val) for val in v]
            return v
        data = json.dumps(sanitize(obj), ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Chợ Việt Số Data Analytics Agent running at http://localhost:{port}")
    HTTPServer(("0.0.0.0", port), LocalAgentHandler).serve_forever()
