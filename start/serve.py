"""Static preview by default. Explicit --ai enables loopback inference."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import argparse,json,threading,re
from contextlib import nullcontext
from analysis_engine import local_model,assess
from review import render
from portfolio import combine
root=Path(__file__).resolve().parents[1]
assets={'/start/privacy.js','/start/index.html','/start/intake.js','/start/web.js','/start/example.json',
        '/l1/index.html','/l1/ui.js','/l1/core.js'}
assets.update(['/workbook/index.html', '/workbook/work.js', '/workbook/core.js', '/workbook/privacy.js', '/workbook/cmaps.mjs', '/workbook/pdf.mjs', '/workbook/pdf.worker.mjs', '/workbook/read.mjs'])
busy=threading.Lock()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send(self,body,kind,status=200):
        self.send_response(status)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers();self.wfile.write(body)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/':
            self.send_response(302);self.send_header('Location','/workbook/index.html');self.end_headers();return
        if path=='/mode':
            return self.send(json.dumps({'cloud':getattr(self.server,'cloud',False),'model':self.server.model[1] if self.server.model else None}).encode(),'application/json')
        if path not in assets:return self.send_error(404)
        src=(root/path[1:]).resolve()
        if not src.is_relative_to(root) or not src.is_file():return self.send_error(404)
        self.send(src.read_bytes(),{'mjs':'text/javascript','js':'text/javascript','html':'text/html','json':'application/json'}[src.suffix[1:]])
    def do_POST(self):
        host='127.0.0.1:'+str(self.server.server_port)
        if (self.path!='/review' or not self.server.model or self.headers.get('Host')!=host or
            self.headers.get('Origin')!='http://'+host or self.headers.get('Content-Type')!='application/json'):
            return self.send_error(403)
        if not busy.acquire(False):return self.send_error(409)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=150000:raise ValueError()
            payload=json.loads(self.rfile.read(n))
            if not isinstance(payload,dict) or payload.get('privacyReviewed') is not True:return self.send_error(403)
            if 'documents' in payload:
                docs=payload['documents']
                if not isinstance(docs,list) or not 2<=len(docs)<=8 or any(
                    not isinstance(d,dict) or not isinstance(d.get('text'),str) or
                    not re.fullmatch(fr'材料{i:02d}\.(txt|md|csv)',str(d.get('name')))
                    for i,d in enumerate(docs,1)):return self.send_error(400)
            elif not isinstance(payload.get('text'),str):return self.send_error(400)
            if getattr(self.server,'cloud',False) and payload.get('cloudConsent') is not True:return self.send_error(403)
            d=combine(payload['documents'],self.server.model) if 'documents' in payload else assess(payload['text'],self.server.model)
            body=json.dumps({'input':d['intake'],'report':render(d)},ensure_ascii=False).encode()
        except RuntimeError as exc:
            msg=str(exc)
            return self.send(('模型服务不可用').encode(),'text/plain',422)
        except ValueError as exc:
            message=str(exc)
            if message.startswith(('文件名或正文重复','项目名称、代号','请核对 CSV','表头不能为空','本机初评','请选择 2','单句过长','没有测量记录')):
                return self.send(message.encode(),'text/plain',422)
            return self.send('请核对文本与表格格式，或缩短材料。'.encode(),'text/plain',422)
        except Exception:
            return self.send('材料为空、过长或模型未完成分析。请缩短后重试，或使用本机选句。'.encode(),'text/plain',422)
        finally:busy.release()
        self.send(body,'application/json')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--ai',action='store_true')
    parser.add_argument('--model',default='qwen2.5:7b')
    args=parser.parse_args()
    with (local_model(args.model) if args.ai else nullcontext()) as model:
        with ThreadingHTTPServer(('127.0.0.1',0),Handler) as app:
            app.model=model
            print('http://127.0.0.1:%d/' % app.server_port,flush=True)
            try:app.serve_forever()
            except KeyboardInterrupt:pass
