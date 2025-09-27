import os
import ssl
from http.server import SimpleHTTPRequestHandler, HTTPServer


class StockfishCORSHandler(SimpleHTTPRequestHandler):
    """HTTP handler with CORS and correct MIME types for Stockfish assets."""

    def end_headers(self):
        # CORS (restrict to chess.com; adjust if you need others)
        self.send_header("Access-Control-Allow-Origin", "https://www.chess.com")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

        # SharedArrayBuffer related headers (uncomment if needed by your client)
        # self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        # self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        # self.send_header("Cross-Origin-Resource-Policy", "cross-origin")

        # Correct MIME for WASM and JS
        if self.path.endswith(".wasm"):
            self.send_header("Content-Type", "application/wasm")
        elif self.path.endswith(".js"):
            self.send_header("Content-Type", "text/javascript")

        super().end_headers()

    def do_OPTIONS(self):
        # Preflight handler for CORS
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "https://www.chess.com")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "86400")
        self.end_headers()


def run_server():
    # On Render, PORT is provided via env var; default to 8000 locally
    port = int(os.environ.get("PORT", 8000))
    host = "0.0.0.0"  # required for container platforms like Render

    server_address = (host, port)
    httpd = HTTPServer(server_address, StockfishCORSHandler)

    # By default, do NOT use SSL on Render (Render terminates TLS at the edge).
    # Optionally enable local HTTPS for development with env LOCAL_HTTPS=true
    use_local_https = os.environ.get("LOCAL_HTTPS", "false").lower() in ("1", "true", "yes")
    cert_path = os.environ.get("SSL_CERT", "cert.pem")
    key_path = os.environ.get("SSL_KEY", "key.pem")

    if use_local_https and os.path.exists(cert_path) and os.path.exists(key_path):
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(certfile=cert_path, keyfile=key_path)
        httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
        scheme = "https"
    else:
        scheme = "http"

    print(f"Serving {scheme.upper()} on {scheme}://{host}:{port}/ ...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")
        httpd.shutdown()


if __name__ == "__main__":
    run_server()
