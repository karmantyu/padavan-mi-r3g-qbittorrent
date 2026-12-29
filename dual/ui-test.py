"""Use the Padavan jQuery version with an isolated fake USB disk response."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import parse_qs
import os
root=Path(os.environ.get('WEB','optroot/www'))
here=Path(__file__).parent
options=next(x for x in (here/'rq-manager.sh').read_text().splitlines() if x.startswith('defaults=')).split('=')[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
 p=b.new_page()
 p.set_default_timeout(4000)
 errors=[];sent=[]
 p.on('pageerror',lambda e: errors.append(str(e)))
 def serve(r):
    path=r.request.url.split('/')[-1]
    if path=='qbt.cgi':
        assert r.request.headers.get('x-padavan-qbt')=='1'
        args=parse_qs(r.request.post_data);op=args['op'][0]
        if op=='rq_status':body='rwfs=1\nuser=61646d696e\nvolume='+'a'*32+'|ext4|/media/Transcend\noptions='+options+'\nlan=192.168.0.6\n'
        elif op=='rq_list':body='OK\n646f776e\n'
        else:body='accepted';sent.append(args)
        return r.fulfill(body=body,content_type='text/plain')
    if path=='jquery.js':return r.fulfill(body=(root/path).read_bytes(),content_type='application/javascript')
    if path=='rq-manager.js':return r.fulfill(body=(here/path).read_bytes(),content_type='application/javascript')
    if path.endswith('.css'):return r.fulfill(body=(root/'bootstrap/css'/path).read_bytes(),content_type='text/css')
    r.fulfill(body='<meta charset=utf-8><link href="/bootstrap.min.css" rel="stylesheet"><link href="/main.css" rel="stylesheet"><script src="/jquery.js"></script><script>var $j=jQuery.noConflict();</script><form style="width:725px">'+(here/'panel.html').read_text()+'</form>',content_type='text/html')
 p.route('**/*',serve)
 p.goto('http://padavan.test/')
 p.select_option('#rq_drive','a'*32)
 p.click('#rq_browse')
 p.select_option('#rq_child','646f776e')
 assert '/media/Transcend/down' in p.inner_text('#rq_save')
 p.click('#rq_toggle')
 assert p.is_checked('#rq_10') and not p.is_checked('#rq_11')
 assert p.input_value('#rq_4')=='80'
 p.fill('#rq_0','4240');p.click('#rq_save')
 assert 'distinct' in p.inner_text('#rq_result')
 p.fill('#rq_0','3030');p.click('#rq_save')
 p.wait_for_timeout(350)
 assert sent[0]['value'][0]=='a'*32+':646f776e:61646d696e::'+options,sent
 assert not errors,errors
 print('UI: folder selection without Open, limits, valid/invalid ports and payload OK')
 b.close()
