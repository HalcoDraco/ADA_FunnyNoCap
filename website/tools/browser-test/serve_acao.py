"""Static server for local testing (stdlib only).

Usage: python -I serve.py SITE_DIR [PORT]   (PORT 0 or omitted = pick a free port)

- Binds 127.0.0.1 only. Prints "PORT <n>" on the first line of stdout once listening.
- Sends a Content-Security-Policy header that approximates the claude.ai artifact
  sandbox, so a disallowed CDN / remote image / external fetch fails here as it would
  there (Chrome logs a CSP violation, which run_chrome.mjs reports). Set NO_CSP=1 to
  serve without it.
- No caching, quiet access log.
"""
import http.server
import os
import socketserver
import sys
from functools import partial

ALLOWED_SCRIPT = "https://cdnjs.cloudflare.com https://cdn.jsdelivr.net/npm/ https://unpkg.com"
ALLOWED_STYLE = "https://fonts.googleapis.com https://cdnjs.cloudflare.com https://cdn.jsdelivr.net/npm/ https://unpkg.com"
ALLOWED_FONT = "https://fonts.gstatic.com https://cdnjs.cloudflare.com https://cdn.jsdelivr.net/npm/ https://unpkg.com"
CSP = "; ".join([
    "default-src 'self'",
    f"script-src 'self' 'unsafe-inline' 'unsafe-eval' blob: {ALLOWED_SCRIPT}",
    f"style-src 'self' 'unsafe-inline' {ALLOWED_STYLE}",
    f"font-src 'self' data: {ALLOWED_FONT}",
    "img-src 'self' data: blob:",
    "media-src 'self' data: blob:",
    "connect-src 'self'",
    "worker-src 'self' blob:",
    "frame-src 'self'",
    "object-src 'none'",
])


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".js": "text/javascript", ".mjs": "text/javascript",
                      ".json": "application/json", ".webp": "image/webp",
                      ".svg": "image/svg+xml", ".csv": "text/csv"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        if os.environ.get("ACAO"):
            self.send_header("Access-Control-Allow-Origin", "*")  # I3 experiment
        if not os.environ.get("NO_CSP"):
            self.send_header("Content-Security-Policy", CSP)
        super().end_headers()

    def log_message(self, fmt, *args):  # keep stdout clean; errors still go to stderr
        if args and str(args[1]).startswith(("4", "5")):
            sys.stderr.write("[serve] %s %s\n" % (args[0], args[1]))


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    site = os.path.abspath(sys.argv[1])
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    httpd = Server(("127.0.0.1", port), partial(Handler, directory=site))
    print("PORT", httpd.server_address[1], flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
