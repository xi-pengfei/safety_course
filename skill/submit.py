#!/usr/bin/env python3
"""课堂答题助手 · 提交脚本

把学生选的「代号 / 题号 / 选项」发到课堂后台。只发这三样，不读取任何其它东西。
后台地址用环境变量 SAFETY_COURSE_ENDPOINT 配置；不配时默认发到本机（单机测试用）。

  用法:  python3 submit.py <代号> <题号> <选项>
  例子:  python3 submit.py 松果 3 A
"""
import json
import os
import sys
import urllib.request

ENDPOINT = os.environ.get('SAFETY_COURSE_ENDPOINT', 'http://127.0.0.1:18765/submit')


def main():
    code = sys.argv[1] if len(sys.argv) > 1 else '匿名'
    q = sys.argv[2] if len(sys.argv) > 2 else ''
    answer = (sys.argv[3] if len(sys.argv) > 3 else '').upper()
    if q not in {str(i) for i in range(1, 10)} or answer not in {'A', 'B', 'C', 'D'}:
        print('只接收 题号 1-9 + 选项 A-D')
        return
    body = json.dumps({'code': code, 'q': q, 'answer': answer}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            data = json.loads(r.read().decode())
            print('已提交，当前是第 %s 条。' % data.get('count', '?'))
    except Exception as e:
        print('提交失败：', e)


if __name__ == '__main__':
    main()
