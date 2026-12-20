"""Run with Python 3. Only serves the course and an in-memory lesson on loopback."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json

HOST = '127.0.0.1:18765'
class Course(BaseHTTPRequestHandler):
    note = '今天学习网络'
    def reply(self, code, obj):
        page = isinstance(obj, bytes)
        data = obj if page else json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', ('text/html' if page else 'application/json') + '; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.headers.get('Host') != HOST:
            return self.reply(403, {})
        if self.path == '/':
            return self.reply(200, Path(__file__).with_name('demo.html').read_bytes())
        if self.path == '/note':
            return self.reply(200, {'笔记':Course.note})
        self.reply(404, {'提示':'找不到这个地址'})
    def submit(self):
        if self.headers.get('Host') != HOST or self.headers.get('Origin') != 'http://' + HOST:
            return self.reply(403, {})
        if self.headers.get('Content-Type') != 'application/json':
            return self.reply(415, {})
        length = self.headers.get('Content-Length','')
        if not length.isdecimal() or len(length)>4 or int(length)>512:
            return self.reply(400, {})
        try:
            obj = json.loads(self.rfile.read(int(length)))
        except ValueError:
            return self.reply(400, {})
        if self.command=='POST' and self.path=='/answers' and obj=={'答案':'443'}:
            return self.reply(200, {'批改':'正确，HTTPS 默认使用 443'})
        if self.command=='PUT' and self.path=='/note' and obj=={'笔记':'我会看请求了'}:
            Course.note=obj['笔记']
            return self.reply(200, {'笔记':Course.note})
        self.reply(400, {})
    do_POST = do_PUT = submit

if __name__ == '__main__':
    with ThreadingHTTPServer(('127.0.0.1',18765),Course) as app:
        print('Chrome 打开 http://' + HOST + '/    停止请按 Ctrl+C')
        try: app.serve_forever()
        except KeyboardInterrupt: pass
