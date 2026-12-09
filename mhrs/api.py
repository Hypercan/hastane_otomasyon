"""Yerel demo HTTP API; gerçek hasta kimlik doğrulaması içermez."""
import json
import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from .service import AppointmentService


def make_handler(service):
    class Handler(BaseHTTPRequestHandler):
        def send_json(self, status, data):
            body = json.dumps(data, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if urlparse(self.path).path == "/health":
                self.send_json(200, {"status": "ok", "module": 4, "demo": True})
            else:
                self.send_json(404, {"error": "not_found"})

        def do_POST(self):
            if self.path not in ("/v1/chat", "/v1/commands"):
                return self.send_json(404, {"error": "not_found"})
            try:
                length = int(self.headers.get("Content-Length", 0))
                if not 0 < length <= 16000:
                    raise ValueError("İstek boyutu geçersiz.")
                payload = json.loads(self.rfile.read(length))
                result = service.command(payload) if self.path == '/v1/commands' else service.handle(payload)
                self.send_json(200, result)
            except (ValueError, UnicodeDecodeError) as exc:
                self.send_json(400, {"error": "invalid_request", "output": str(exc)})
            except Exception:
                logging.exception("Demo API işlem hatası")
                self.send_json(500, {"error": "internal_error", "output": "İşlem tamamlanamadı; tekrar deneyebilirsiniz."})

        def log_message(self, format, *args):
            logging.info(format, *args)
    return Handler


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    server = ThreadingHTTPServer((os.getenv("MHRS_API_HOST", "0.0.0.0"), int(os.getenv("MHRS_API_PORT", "8000"))), make_handler(AppointmentService()))
    server.serve_forever()
