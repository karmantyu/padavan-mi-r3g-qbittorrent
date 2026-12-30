"""Padavan jQuery, patched Apply handler and a stateful simulated CGI."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import parse_qs
import os
root=Path(os.environ.get('WEB','optroot/www'))
here=Path(__file__).parent
options=next(x for x in (here/'rq-manager.sh').read_text().splitlines() if x.startswith('defaults=')).split('=')[1]
asp=(root/'Advanced_AiDisk_others.asp').read_text(errors='replace')
handler=asp[asp.index('function applyRule(){'):asp.index('function validForm(){')]
handler=handler.replace('if(validForm()){','if(validForm()){\n'+(here/'apply.js').read_text())
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
 p=b.new_page()
 p.set_default_timeout(6000)
 errors=[];sent=[];state=dict(disk='',opts=options,fail=False)
 p.on('pageerror',lambda e: errors.append(str(e)))
 def serve(r):
    path=r.request.url.split('/')[-1]
    if path=='qbt.cgi':
        assert r.request.headers.get('x-padavan-qbt')=='1'
        args=parse_qs(r.request.post_data);op=args['op'][0]
        if op=='rq_status':body='rwfs=1\nuser=61646d696e\n'+state['disk']+'options='+state['opts']+'\nlan=192.168.0.6\n'
        elif op=='rq_list':
            assert args['value'][0]=='a'*32+':'
            body='OK\n646f776e\n'
        else:
            assert op=='rq_save'
            body='failed' if state['fail'] else 'accepted'
            if not state['fail']:
                sent.append(args['value'][0])
                state['opts']=sent[-1].split(':',4)[-1]
        return r.fulfill(body=body,content_type='text/plain')
    if path=='jquery.js':return r.fulfill(body=(root/path).read_bytes(),content_type='application/javascript')
    if path=='rq-manager2.js':return r.fulfill(body=(here/'rq-manager.js').read_bytes(),content_type='application/javascript')
    if path.endswith('.css'):return r.fulfill(body=(root/'bootstrap/css'/path).read_bytes(),content_type='text/css')
    r.fulfill(body='<meta charset=utf-8><link href="/bootstrap.min.css" rel="stylesheet"><link href="/main.css" rel="stylesheet"><script src="/jquery.js"></script><script>var $j=jQuery.noConflict(),applied=0;function validForm(){return true;}function showLoading(){}'+handler+'</script><form name="form" style="width:725px"><input type=hidden name=action_mode><input type=hidden name=current_page><input type=hidden name=next_page>'+(here/'panel.html').read_text()+'</form><script>document.form.submit=function(){applied++}</script><button id="apply" onclick="applyRule()">Apply</button>',content_type='text/html')
 p.route('**/*',serve)
 p.goto('http://padavan.test/')
 p.fill('#rq_0','3300')
 p.fill('#rq_1','4241')
 p.fill('#rq_2','4241')
 p.click('#apply')
 p.wait_for_function('applied===1')
 assert sent[-1].startswith('0::61646d696e::3300:4241:4241:')
 p.reload()
 p.wait_for_function("document.getElementById('rq_0').value==='3300'")
 p.check('#rq_24');p.click('#apply')
 assert 'separate UDP' in p.inner_text('#rq_result') and p.evaluate('applied')==0
 p.fill('#rq_2','23456');p.select_option('#rq_25','128')
 state['fail']=True
 p.click('#apply');p.wait_for_function("document.getElementById('rq_result').textContent.indexOf('Save failed')>=0")
 assert p.evaluate('applied')==0 and len(sent)==1
 state['fail']=False
 p.click('#rq_save')
 p.wait_for_function("document.getElementById('rq_result').textContent.indexOf('You can save')>=0")
 assert sent[-1].endswith(':1:128:256:1')
 state['disk']='volume='+'a'*32+'|ext4|/media/Transcend\n'
 p.reload()
 p.click('#rq_browse')
 p.select_option('#rq_child','646f776e')
 assert '/media/Transcend/down' in p.inner_text('#rq_save')
 p.click('#rq_toggle')
 assert p.is_checked('#rq_10') and not p.is_checked('#rq_11')
 assert p.is_checked('#rq_24') and p.input_value('#rq_25')=='128'
 assert p.input_value('#rq_4')=='80'
 p.fill('#rq_0','4241');p.click('#rq_save')
 assert 'distinct' in p.inner_text('#rq_result')
 p.fill('#rq_0','3030');p.click('#apply');p.wait_for_function('applied===1')
 assert sent[-1].startswith('a'*32+':646f776e:61646d696e::3030:4241:23456:')
 assert not errors,errors
 print('Apply, failed save, reload, port-only save, conflict checks, uTP settings and one-drive Browse OK')
 b.close()
