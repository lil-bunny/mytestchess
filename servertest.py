from http.server import SimpleHTTPRequestHandler, HTTPServer
import ssl
import os

class StockfishCORSHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # Essential CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        
        # CRITICAL: Required headers for SharedArrayBuffer
        self.send_header('Cross-Origin-Embedder-Policy', 'require-corp')
        self.send_header('Cross-Origin-Opener-Policy', 'same-origin')
        self.send_header('Cross-Origin-Resource-Policy', 'cross-origin')
        
        # Correct MIME types
        if self.path.endswith('.wasm'):
            self.send_header('Content-Type', 'application/wasm')
        elif self.path.endswith('.js'):
            self.send_header('Content-Type', 'text/javascript')
        
        super().end_headers()
    
    def do_OPTIONS(self):
        """Handle preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Access-Control-Max-Age', '86400')
        self.end_headers()

def download_stockfish():
    """Download a compatible Stockfish.js build"""
    import urllib.request
    
    # Use an older Stockfish build that doesn't require SharedArrayBuffer
    stockfish_url = "https://github.com/nmrugg/stockfish.js/raw/master/stockfish.js"
    
    if not os.path.exists('stockfish.js'):
        print("📥 Downloading compatible Stockfish.js...")
        try:
            urllib.request.urlretrieve(stockfish_url, 'stockfish.js')
            print("✅ Stockfish.js downloaded successfully!")
        except Exception as e:
            print(f"❌ Failed to download Stockfish.js: {e}")
            print("💡 You can download it manually from:")
            print("   https://github.com/nmrugg/stockfish.js/raw/master/stockfish.js")
            return False
    return True

if __name__ == '__main__':
    # Download Stockfish if needed
    if not download_stockfish():
        print("⚠️ Stockfish.js not available. Please download manually.")
    
    server_address = ('', 8000)
    httpd = HTTPServer(server_address, StockfishCORSHandler)
    
    # Try HTTPS first
    try:
        if os.path.exists('cert.pem') and os.path.exists('key.pem'):
            context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            context.load_cert_chain(certfile='cert.pem', keyfile='key.pem')
            httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
            print('🚀 Serving HTTPS on https://localhost:8000/')
            print('🔒 SSL enabled with SharedArrayBuffer support')
        else:
            raise FileNotFoundError("Certificates not found")
    except:
        print('🚀 Serving HTTP on http://localhost:8000/')
        print('⚠️ Note: Some Chess.com features may require HTTPS')
    
    print('📁 Serving files from current directory')
    print('🏁 Ready for Chess.com integration!')
    print('🛑 Press Ctrl+C to stop')
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print('\n🛑 Server stopped')
        httpd.shutdown()