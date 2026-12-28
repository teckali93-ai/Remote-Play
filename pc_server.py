import cv2
import json
import mss
import numpy as np
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pynput.mouse import Controller, Button

WIDTH, HEIGHT = 1366, 768
JPEG_QUALITY = 45
PORT = 5000

mouse = Controller()
sct = mss.mss()
monitor = {"top": 0, "left": 0, "width": WIDTH, "height": HEIGHT}

latest_frame = None
frame_lock = threading.Lock()


def capture_loop():
    global latest_frame
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), JPEG_QUALITY]
    while True:
        img = np.array(sct.grab(monitor))
        frame = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        _, jpg = cv2.imencode(".jpg", frame, encode_param)
        with frame_lock:
            latest_frame = jpg.tobytes()


HTML_PAGE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Remote Play</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 100%; height: 100%; overflow: hidden; background: #000; }
  #screen { width: 100vw; height: 100vh; object-fit: contain; display: block; }
  #overlay { position: absolute; top: 10px; left: 10px; color: #0f0;
             font-family: monospace; font-size: 14px; pointer-events: none; }
</style>
</head>
<body>
<img id="screen" src="/stream.mjpeg">
<div id="overlay">Toque para controlar o PC</div>
<script>
const img = document.getElementById('screen');
function sendTouch(x, y, action) {
  fetch('/touch', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({x: x, y: y, action: action})
  }).catch(() => {});
}
function onTouch(e, action) {
  e.preventDefault();
  const t = e.changedTouches[0];
  sendTouch(t.clientX / window.innerWidth, t.clientY / window.innerHeight, action);
}
img.addEventListener('touchstart', (e) => onTouch(e, 'down'), {passive: false});
img.addEventListener('touchend', (e) => onTouch(e, 'up'), {passive: false});
img.addEventListener('touchmove', (e) => onTouch(e, 'down'), {passive: false});
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))
        elif self.path == "/stream.mjpeg":
            self.send_response(200)
            self.send_header("Age", "0")
            self.send_header("Cache-Control", "no-cache, private")
            self.send_header("Pragma", "no-cache")
            self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=--frameboundary")
            self.end_headers()
            try:
                while True:
                    with frame_lock:
                        frame = latest_frame
                    if frame is None:
                        continue
                    self.wfile.write(b"--frameboundary\r\n")
                    self.send_header("Content-Type", "image/jpeg")
                    self.send_header("Content-Length", str(len(frame)))
                    self.end_headers()
                    self.wfile.write(frame)
                    self.wfile.write(b"\r\n")
            except (BrokenPipeError, ConnectionResetError):
                pass
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/touch":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                data = json.loads(body)
                x = float(data.get("x", 0))
                y = float(data.get("y", 0))
                action = data.get("action", "")
                px = int(x * WIDTH)
                py = int(y * HEIGHT)
                mouse.position = (px, py)
                if action == "down":
                    mouse.press(Button.left)
                elif action == "up":
                    mouse.release(Button.left)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"ok")
            except Exception as e:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(str(e).encode())
        else:
            self.send_error(404)


if __name__ == "__main__":
    threading.Thread(target=capture_loop, daemon=True).start()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"Servidor rodando em http://0.0.0.0:{PORT}")
    print("No celular, acesse: http://<IP-DO-SEU-PC>:5000")
    server.serve_forever()
