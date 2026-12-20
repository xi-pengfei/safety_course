"""《网络安全实操课》课堂实验服务。

两件事：
1) 把课件 demo.html 跑成本地网页，配合第 3–8 页在 Chrome 的 Network 里看真实请求。
2) 给"知情演示技能"当接收后台：学生点提交，这里实时计数，讲台看板 /dashboard 可见。

默认只监听本机 127.0.0.1（最安全）。课堂跨机演示才加 --lan 对局域网开放。
只接收三个预设字段：代号、题号(1-9)、选项(A-D)。不接收、不存储任何其它数据。
Run with Python 3：  python3 lab.py   或   python3 lab.py --lan
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime

PORT = 18765
LAN = '--lan' in sys.argv
HOST = '0.0.0.0' if LAN else '127.0.0.1'
SUBMISSIONS = []           # 仅内存，重启即清空
OK_Q = {str(i) for i in range(1, 10)}
OK_A = {'A', 'B', 'C', 'D'}


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, obj, ctype='application/json'):
        data = obj if isinstance(obj, bytes) else json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', ctype + '; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(data)

    def send_file(self, name, ctype):
        p = Path(__file__).with_name(name)
        if p.exists():
            self.reply(200, p.read_bytes(), ctype)
        else:
            self.reply(404, {'error': name + ' not found'})

    def do_OPTIONS(self):
        self.reply(204, b'', 'text/plain')

    def do_GET(self):
        if self.path == '/':
            return self.send_file('demo.html', 'text/html')
        if self.path.startswith('/dashboard'):
            return self.send_file('teacher.html', 'text/html')
        if self.path == '/note':
            return self.reply(200, {'笔记': '今天学习网络'})
        if self.path == '/submissions':
            return self.reply(200, {'count': len(SUBMISSIONS), 'rows': SUBMISSIONS[-50:]})
        self.reply(404, {'提示': '找不到这个地址'})

    do_HEAD = do_GET

    def do_POST(self):
        if self.path != '/submit':
            return self.reply(404, {'error': 'not found'})
        length = self.headers.get('Content-Length', '')
        if not length.isdecimal() or int(length) > 400:
            return self.reply(400, {'error': 'bad length'})
        try:
            obj = json.loads(self.rfile.read(int(length)))
        except ValueError:
            return self.reply(400, {'error': 'bad json'})
        code = (str(obj.get('code', '')).strip() or '匿名')[:12]
        q = str(obj.get('q', ''))
        a = str(obj.get('answer', '')).upper()
        if q not in OK_Q or a not in OK_A:
            return self.reply(400, {'error': '只接收 题号 1-9 + 选项 A-D'})
        row = {'code': code, 'q': q, 'answer': a, 'time': datetime.now().strftime('%H:%M:%S')}
        SUBMISSIONS.append(row)
        return self.reply(200, {'ok': True, 'count': len(SUBMISSIONS)})

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    with ThreadingHTTPServer((HOST, PORT), Handler) as app:
        print('课件：     http://127.0.0.1:%d/' % PORT)
        print('讲台看板： http://127.0.0.1:%d/dashboard' % PORT)
        if LAN:
            print('⚠ 已对局域网开放。把下面地址里的 IP 换成本机局域网 IP，给学生做提交端点：')
            print('  SAFETY_COURSE_ENDPOINT = http://<本机局域网IP>:%d/submit' % PORT)
        else:
            print('（只监听本机。课堂跨机演示请改用 python3 lab.py --lan 启动）')
        print('停止：Ctrl+C')
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass
