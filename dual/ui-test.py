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
from login_markup import use_page_apply
qb=use_page_apply(qb)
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
    if path=='storage':return r.fulfill(body='<meta charset=utf-8><script src="/jquery.js"></script><script>var $j=jQuery.noConflict();function login_safe(){return true;}function support_mtd_rwfs(){return true;}</script>'+(here/'rwfs.html').read_text(),content_type='text/html')
    if path=='qbt.cgi':
        assert r.request.headers.get('x-padavan-qbt')=='1'
        args=parse_qs(r.request.post_data);op=args['op'][0]
        if op=='rq_list' and args.get('value')==['a800']:body='total=85440\nused=8980\nfree=72062\nqbittorrent-native=12093\nrqbit-native='+state.get('size','4')+'\nready=1\nlegacy=1\nitem=bin\n'
        elif op=='rq_status':body='rwfs=1\nrange=192.168.0.0/24\nresult=Folder saved\n'+state.get('running','')+'user=61646d696e\n'+state['disk']+binding+'options='+state['opts']+'\nlan=192.168.0.6\n'
        elif op=='rq_secret':body='test-temporary'
        elif op=='rq_stop':
            state['running']='result=Stopped\n';body='accepted'
        elif op=='rq_start':
            state['running']='running=1\n';body='accepted'
        elif op=='port':
            state['qb']=args['value'][0];body='accepted'
        elif op=='access':
            if state.get('deny'):return r.fulfill(body='failed',content_type='text/plain')
            state['access']=args['value'][0]
            policy=state['access'].split(':')[0]
            state['policy']='result=access completed.\npolicy='+('false' if policy=='off' else 'true')+'\nnets='+policy+'\n'
            state['wait']=True
            body='accepted'
        elif op=='status':body=('busy=1\n' if state.pop('wait',False) else state.get('policy',''))+state.get('qb_run','')+'port='+state.get('qb','9080')+'\npeerport=51413\nrwfs=1\nversion=5.3.1\nusb=1\nchosen='+key+'\nfolder='+b'down/qbittorrent'.hex()+'\n'+vol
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
    if path=='rq-manager7.js':return r.fulfill(body=(here/'rq-manager.js').read_bytes(),content_type='application/javascript')
    if path.endswith('.css'):return r.fulfill(body=(root/'bootstrap/css'/path).read_bytes(),content_type='text/css')
    r.fulfill(body='<meta charset=utf-8><link href="/bootstrap.min.css" rel="stylesheet"><link href="/main.css" rel="stylesheet"><script src="/jquery.js"></script><script>var $j=jQuery.noConflict(),applied=0;function validForm(){return true;}function showLoading(){}'+handler+'</script><form name="form" style="width:725px"><input type=hidden name=action_mode><input type=hidden name=current_page><input type=hidden name=next_page>'+qb+(here/'panel.html').read_text()+'</form><script>document.form.submit=function(){applied++}</script><button id="apply" onclick="applyRule()">Apply</button>',content_type='text/html')
 p.route('**/*',serve)
 p.goto('http://padavan.test/')
 assert not p.get_by_text('Apply access settings',exact=True).count()
 for sel in ['#qb_disable','#rq_random']:
    assert p.locator(sel).evaluate("""box=>{
      const range=document.createRange()
      range.selectNodeContents(box.nextSibling)
      const t=range.getBoundingClientRect(), c=box.getBoundingClientRect()
      return t.left>=c.right && t.top<c.bottom && t.bottom>c.top
    }"""),sel
 p.check('#rq_random')
 p.fill('#rq_0','3300')
 p.fill('#rq_1','4241')
 p.fill('#rq_2','4241')
 p.click('#apply')
 p.wait_for_function('applied===1')
 assert sent[-1].startswith('0::61646d696e:0:3300:4241:4241:')
 p.reload()
 p.wait_for_function("document.getElementById('rq_0').value==='3300'")
 assert not p.locator('#rq_buffers').is_visible()
 assert 'Save a drive' in p.inner_text('#rq_result') and 'Stop rqbit to edit' not in p.inner_text('#rq_panel')
 for client,title in [('qbt','qBittorrent'),('rq','rqbit 9.1.0')]:
    h=p.locator('#'+client+'_panel th').first
    assert h.inner_text()==title+' (built into firmware)'
    assert h.evaluate("el=>getComputedStyle(el).backgroundColor")=='rgb(227, 227, 227)'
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
 p.click('#qb_migration_toggle')
 assert p.is_visible('#qb_import')
 p.click('#qb_migration_toggle')
 assert not p.is_visible('#qb_import')
 p.reload()
 p.wait_for_function("document.getElementById('rq_0').value==='3030' && document.getElementById('qb_port').value==='9080'")
 prompts=[]
 def dialog(d):
    prompts.append(d.message)
    if len(prompts)==1:d.dismiss()
    else:d.accept()
 p.on('dialog',dialog)
 p.fill('#rq_0','9080')
 p.fill('#rq_1','51413')
 p.click('#apply')
 assert p.evaluate('applied')==0 and 'TCP 9080' in prompts[0] and 'UDP 51413' in prompts[0]
 p.click('#apply')
 p.wait_for_function('applied===1')
 assert sent[-1].startswith('0::61646d696e::9080:51413:')
 p.reload()
 p.wait_for_function("document.getElementById('rq_conflicts').textContent.includes('TCP 9080')")
 p.fill('#qb_port','51413')
 button('port','qb').click()
 p.wait_for_function("document.getElementById('qb_open').href.includes(':51413/')")
 assert len(prompts)==3 and 'TCP 51413' in prompts[-1] and state['qb']=='51413'
 state['running']='running=1\nrss=7168\npeak=9216\nlive_tcp=6\nlive_utp=0\nrouting_table_size=193\noutstanding_requests=4\nrestarts=2\nlast=Unexpected exit (137)\n'
 p.reload()
 p.wait_for_function("document.getElementById('rq_status').textContent.startsWith('Running')")
 assert p.is_checked('#rq_24') and not p.is_visible('#rq_buffers')
 assert p.input_value('#rq_26')=='512'
 assert '7.0 MiB' in p.inner_text('#rq_memory') and '9.0 MiB' in p.inner_text('#rq_memory')
 assert 'TCP: 6' in p.inner_text('#rq_peers') and 'uTP: 0' in p.inner_text('#rq_peers')
 assert '193' in p.inner_text('#rq_dht') and '4' in p.inner_text('#rq_dht')
 assert '137' in p.inner_text('#rq_last') and '2' in p.inner_text('#rq_restarts')
 assert not errors,errors
 print('Bidirectional conflict warnings, Cancel, Save anyway, migration and runtime counters OK')
 assert p.is_visible('#rq_secret') and p.is_enabled('#rq_secret')
 with p.expect_event('dialog'):
    p.click('#rq_secret')
 assert prompts[-1]=='test-temporary'
 for panel in ['qbt','rq']:
    labels=p.locator('#'+panel+'_panel tr > th').all_inner_texts()
    common=['Status','Service','Runtime','Startup','Download drive','Download folder','Ports','WebUI login','Diagnostics','Last action']
    assert [l for l in labels if l in common]==common,labels
 p.click('#rq_stop')
 p.wait_for_function("!document.getElementById('rq_start').disabled")
 assert not p.is_visible('#rq_secret')
 p.uncheck('#rq_24')
 p.select_option('#rq_access','edit')
 assert p.input_value('#rq_nets')=='192.168.0.0/24'
 assert p.inner_text('#rq_result')=='Stopped'
 p.fill('#rq_nets','192.168.0.0/24, 127.0.0.0/24')
 p.click('#rq_start')
 p.wait_for_function("document.getElementById('rq_status').textContent.startsWith('Running')")
 assert sent[-1].startswith('0:'+b'192.168.0.0/24,127.0.0.0/24'.hex()+':') and sent[-1].endswith(':0:128:512:1')
 assert p.is_enabled('#rq_secret')
 state['running']+='custom=1\nactive_count=2\ncompleted_count=3\nseeding_count=1\nup_bps=0\ndown_bps=1048576\nuptime_seconds=3701\n'
 p.reload()
 p.wait_for_function("document.getElementById('rq_status').textContent.startsWith('Running')")
 assert not p.is_visible('#rq_secret')
 assert not errors,errors
 print('Layout, temporary password, Start with pending edits and LAN opt-in OK')
 assert 'Seeding: 1' in p.inner_text('#rq_torrents')
 assert '1.00 MiB/s' in p.inner_text('#rq_speeds')
 assert '1h 1m 41s' in p.inner_text('#rq_uptime')
 state['qb_run']='running=1\nprofile=1\n'
 p.reload()
 p.wait_for_function("document.getElementById('qb_status').textContent.includes('Running') && document.getElementById('rq_status').textContent.includes('Running')")
 for sel in ['#qb_watch','#qb_auto','#qb_port','#qb_nets','#qb_access','#qbt_panel [data-op=port]','#rq_0','#rq_12','#rq_13']:
    assert p.is_disabled(sel),sel
 assert p.is_enabled('#qbt_panel [data-op=stop]') and p.is_enabled('#rq_stop')
 state['qb_run']='profile=1\n'
 p.reload()
 p.wait_for_function("document.getElementById('qb_status').textContent.includes('Stopped')")
 assert p.is_enabled('#qb_port') and p.is_enabled('#qb_auto') and p.is_enabled('#qb_watch')
 p.select_option('#qb_access','edit')
 p.fill('#qb_nets','192.168.0.0/24, 127.0.0.0/24')
 p.click('#apply')
 p.wait_for_function('applied===1')
 assert state['access']=='192.168.0.0/24,127.0.0.0/24:keep:new'
 state['deny']=True
 p.select_option('#qb_access','off')
 with p.expect_event('dialog'):
    p.click('#apply')
 assert p.evaluate('applied')==1 and p.input_value('#qb_access')=='off'
 state['deny']=False
 p.click('#apply')
 p.wait_for_function('applied===2')
 assert state['access']=='off:keep:new'
 p.goto('http://padavan.test/storage')
 p.wait_for_function("document.getElementById('d_clean').disabled===false")
 assert p.inner_text('#d_space')=='Total 83.44 MiB · Used 8.77 MiB · Available 70.37 MiB · Reserved 4.29 MiB',repr(p.inner_text('#d_space'))
 assert p.inner_text('#d_sizes')=='qBittorrent 11.81 MiB · rqbit 4 KiB'
 assert p.inner_text('#dual8 tr:first-child th')=='Internal storage'
 assert p.locator('#dual8 tr:first-child th').evaluate("el=>getComputedStyle(el).backgroundColor")=='rgb(227, 227, 227)'
 assert p.is_disabled('#d_restore') and not errors,errors
 state['size']='32'
 p.click('#d_refresh')
 p.wait_for_function("document.getElementById('d_sizes').textContent.includes('32 KiB')")
 assert 'Updated' in p.inner_text('#d_note') and 'Last action' not in p.inner_text('#dual8')
 assert p.is_enabled('#d_refresh') and not errors,errors
 print('Storage refresh, new size, timestamp and runtime locks OK')
 b.close()
