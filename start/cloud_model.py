"""Server-side Chat Completions transport. No redirects or automatic retries."""
import http.client
import json
import re
from urllib.parse import urlsplit

DEFAULT_URL='https://tokenhub.tencentmaas.com/v1/chat/completions'
DEFAULT_MODEL='deepseek/deepseek-flash'

class CloudError(Exception):
    pass

class CloudModel:
    def __init__(self,url,model,key):
        u=urlsplit(url)
        if (u.scheme!='https' or not u.hostname or u.username is not None or u.query or u.fragment
                or not re.fullmatch(r'[a-zA-Z0-9.-]+',u.hostname)
                or not re.fullmatch(r'/[a-zA-Z0-9_./-]*chat/completions',u.path)
                or not re.fullmatch(r'[a-zA-Z0-9_./:-]{1,120}',model)
                or not key or not key.isascii() or not key.isprintable() or key.strip()!=key):
            raise ValueError('配置无效')
        self.host=u.hostname
        self.port=u.port or 443
        self.path=u.path
        self.name=model
        self.destination=f'{self.host}:{self.port} · {model}'
        self._key=key

    def generate(self,req):
        if req['model']!=self.name:
            raise CloudError('模型配置已变更，请重新打开页面。')
        args=dict(model=self.name,stream=False,max_tokens=8000,temperature=0,
                  messages=[dict(role='system',content=req['system']),dict(role='user',content=req['prompt'])])
        if self.host=='tokenhub.tencentmaas.com' and self.name==DEFAULT_MODEL:
            args['thinking']={'type':'disabled'}
        conn=http.client.HTTPSConnection(self.host,self.port,timeout=180)
        try:
            conn.request('POST',self.path,json.dumps(args,ensure_ascii=False).encode(),
                         {'Content-Type':'application/json','Authorization':'Bearer '+self._key})
            res=conn.getresponse()
            if res.status!=200:
                msg={401:'模型密钥未通过验证。',403:'请检查模型访问权限。',402:'请检查模型额度或计费状态。',429:'模型请求受限，请稍后再试。'}
                raise CloudError(msg.get(res.status,'模型服务请求失败，请检查服务地址和模型名称。'))
            item=json.loads(res.read(2000000))['choices'][0]
            answer=item['message']['content']
            if item.get('finish_reason')!='stop' or not isinstance(answer,str) or not answer.strip():
                raise CloudError('模型未完成报告，请检查输出长度限制。')
            return dict(done=True,response=answer)
        except (OSError,http.client.HTTPException,KeyError,IndexError,TypeError,ValueError,AttributeError):
            raise CloudError('云端连接失败或返回格式不兼容。') from None
        finally:
            conn.close()
