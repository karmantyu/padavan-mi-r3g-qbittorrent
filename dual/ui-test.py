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
qb=asp[asp.index('<table class="table" id="qbt_panel"'):asp.index('<script src="/qbt-manager.js"></script>')]+'<script src="/storage3.js"></script><script src="/qbt-manager.js"></script>'
key='a'*32
vol='volume='+key+'|ext4|/media/Transcend\n'
binding=''
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
 p=b.new_page()
 p.set_default_timeout(6000)
 errors=[];sent=[];state=dict(disk='',opts=options,fail=False)
 p.on('pageerror',lambda e: errors.append(str(e)))
 def serve(r):
    global binding
    path=r.request.url.split('/')[-1]
    if path=='qbt.cgi':
        assert r.request.headers.get('x-padavan-qbt')=='1'
        args=parse_qs(r.request.post_data);op=args['op'][0]
        if op=='rq_status':body='rwfs=1\nresult=Folder saved\n'+state.get('running','')+'user=61646d696e\n'+state['disk']+binding+'options='+state['opts']+'\nlan=192.168.0.6\n'
        elif op=='status':body='rwfs=1\nversion=5.3.1\nusb=1\nchosen='+key+'\nfolder='+b'down/qbittorrent'.hex()+'\n'+vol
        elif op in ('list','rq_list'):
            dest=args['value'][0].split(':')[1]
            body='OK\n'+('646f776e' if not dest else b'rqbit'.hex())+'\n'
        elif op=='rq_folder':
            kind,disk,folder=args['value'][0].split(':')
            assert disk==key
            binding='drive='+key+'\n'
            if kind in ('f','c'):binding+='folder='+folder+'\nready=1\nbound=1\n'
            body='accepted'
        else:
            assert op=='rq_save'
            body='failed' if state['fail'] else 'accepted'
            if not state['fail']:
                sent.append(args['value'][0])
                state['opts']=sent[-1].split(':',4)[-1]
        return r.fulfill(body=body,content_type='text/plain')
    if path=='jquery.js':return r.fulfill(body=(root/path).read_bytes(),content_type='application/javascript')
    if path in ('storage3.js','qbt-manager.js'):return r.fulfill(body=(here/('storage.js' if path=='storage3.js' else path)).read_bytes(),content_type='application/javascript')
    if path=='rq-manager4.js':return r.fulfill(body=(here/'rq-manager.js').read_bytes(),content_type='application/javascript')
    if path.endswith('.css'):return r.fulfill(body=(root/'bootstrap/css'/path).read_bytes(),content_type='text/css')
    r.fulfill(body='<meta charset=utf-8><link href="/bootstrap.min.css" rel="stylesheet"><link href="/main.css" rel="stylesheet"><script src="/jquery.js"></script><script>var $j=jQuery.noConflict(),applied=0;function validForm(){return true;}function showLoading(){}'+handler+'</script><form name="form" style="width:725px"><input type=hidden name=action_mode><input type=hidden name=current_page><input type=hidden name=next_page>'+qb+(here/'panel.html').read_text()+'</form><script>document.form.submit=function(){applied++}</script><button id="apply" onclick="applyRule()">Apply</button>',content_type='text/html')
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
 assert not p.locator('#rq_buffers').is_visible()
 assert not p.inner_text('#rq_result') and 'Stop rqbit to edit' not in p.inner_text('#rq_panel')
 for client,title in [('qbt','qBittorrent'),('rq','rqbit 9.1.0')]:
    h=p.locator('#'+client+'_panel th').first
    assert h.inner_text()==title+' (built into firmware)'
    assert h.evaluate("el=>getComputedStyle(el).backgroundColor")=='rgb(224, 239, 249)'
 p.check('#rq_24')
 assert p.is_visible('#rq_buffers') and p.is_enabled('#rq_26')
 p.select_option('#rq_26','512')
 p.uncheck('#rq_24')
 assert not p.is_visible('#rq_buffers')
 p.check('#rq_24')
 assert p.input_value('#rq_26')=='512'
 p.click('#apply')
 assert 'separate UDP' in p.inner_text('#rq_result') and p.evaluate('applied')==0
 p.fill('#rq_2','23456');p.select_option('#rq_25','128')
 state['fail']=True
 p.click('#apply');p.wait_for_function("document.getElementById('rq_result').textContent.indexOf('Save failed')>=0")
 assert p.evaluate('applied')==0 and len(sent)==1
 state['fail']=False
 p.click('#apply')
 p.wait_for_function('applied===1')
 assert sent[-1].endswith(':1:128:512:1')
 state['disk']=vol
 p.reload()
 def button(op,client='rq'):
    return p.locator(('#rq_panel' if client=='rq' else '#qbt_panel')+' [data-op="'+op+'"]')
 assert not p.locator('#rq_save').count()
 p.select_option('#rq_drive',key)
 button('drive').click()
 button('browse').click()
 p.select_option('#rq_child','646f776e')
 assert '/media/Transcend/down' in button('folder').inner_text()
 button('openfolder').click()
 p.select_option('#rq_child',b'rqbit'.hex())
 assert '/media/Transcend/down/rqbit' in button('folder').inner_text()
 button('folder').click()
 p.wait_for_function("document.getElementById('rq_dest').textContent==='/down/rqbit on the saved drive'")
 assert p.inner_text('#qb_dest')=='/down/qbittorrent on the saved drive'
 button('browse','qb').click()
 p.select_option('#qb_child','646f776e')
 assert '/media/Transcend/down' in button('folder','qb').inner_text()
 assert p.inner_text('#rq_dest')=='/down/rqbit on the saved drive'
 p.fill('#rq_0','3301')
 button('rescan').click()
 button('browse').click()
 p.fill('#rq_newdir','Új mappa')
 button('mkdir').click()
 p.wait_for_function("document.getElementById('rq_dest').textContent==='/Új mappa on the saved drive'")
 assert p.input_value('#rq_0')=='3301'
 p.click('#rq_toggle')
 assert p.is_checked('#rq_10') and not p.is_checked('#rq_11')
 assert p.is_checked('#rq_24') and p.input_value('#rq_25')=='128'
 assert p.input_value('#rq_4')=='80'
 p.fill('#rq_0','4241');p.click('#apply')
 assert 'distinct' in p.inner_text('#rq_result')
 p.fill('#rq_0','3030');p.click('#apply');p.wait_for_function('applied===1')
 assert sent[-1].startswith('0::61646d696e::3030:4241:23456:')
 assert not errors,errors
 print('Apply, failed save, reload, port-only save, conflict checks, uTP settings and shared drive and folder UI, independence and mkdir OK')
 state['running']='running=1\n'
 p.reload()
 p.wait_for_function("document.getElementById('rq_status').textContent.startsWith('Running')")
 assert p.is_checked('#rq_24') and not p.is_visible('#rq_buffers')
 assert p.input_value('#rq_26')=='512'
 b.close()
