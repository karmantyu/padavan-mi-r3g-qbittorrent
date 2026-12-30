"""Private temporary mounts, loopback-only peers and the actual MIPS CLI."""
import os,subprocess as sp, tempfile, time, signal, base64, urllib.request, json
from pathlib import Path
root=Path.cwd()
qemu=Path(os.environ.get("QEMU","/usr/bin/qemu-mipsel")).resolve()
client=Path(os.environ.get("CLIENT","client/rqbit")).resolve()
folder=Path(os.environ.get("FOLDER","qbt-folder.c"))
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp); drive=t/'RQTEST'; slot=drive/'Folder á';slot.mkdir(parents=True)
    s=t/'state'; r=t/'rwfs'; cmd=t/'rq-service'
    mounts=t/'mounts'
    mounts.write_text(f'/dev/sda1 {drive} vfat rw,noatime 0 0\nubi0:user /mnt/opt ubifs rw,noatime 0 0\n')
    # The helper's /media prefix stays seven bytes in the original code.
    (t/'folder.c').write_text(folder.read_text().replace('/proc/mounts',str(mounts)).replace('strncmp(argv[2], "/media/", 7)', '0').replace("strchr(argv[2]+7, '/')","0"))
    sp.run(['gcc',t/'folder.c','-o',t/'folder'],check=True)
    lib=(root/'dual/drive-lib.sh').read_text().replace('/proc/mounts',str(mounts))
    probe=t/'drives'
    probe.write_text(lib+'\ndrives\n')
    real=mounts.read_text()
    mounts.write_text('/dev/sda1 /media/Transcend ext4 rw,noatime,data=ordered 0 0\n/dev/sdb1 /media/Other vfat ro,noatime 0 0\n/dev/sdc1 /media/RQTEST vfat rw,noatime 0 0\n')
    awk=sp.check_output([qemu,'-L',root/'optroot',root/'optroot/bin/busybox','sh','-c','awk() { "$Q" -L "$R" "$R/bin/busybox" awk "$@"; }; . "$1"','test',probe],env=dict(os.environ,Q=str(qemu),R=str(root/'optroot')),text=True)
    assert awk.splitlines()==['/media/Transcend ext4','/media/RQTEST vfat'],awk
    print('Real BusyBox mount filter: Transcend and RQTEST OK, read-only drive excluded')
    mounts.write_text(real)
    prefix=str(t)+'/'
    lib=lib.replace('/media/',prefix).replace('$2) > 7','$2) > '+str(len(prefix))).replace('$2, 8','$2, '+str(len(prefix)+1))
    script=(root/'dual/rq-manager.sh').read_text().replace('. /usr/bin/drive-lib.sh || exit 1',lib).replace('/proc/mounts',str(mounts)).replace('/mnt/opt/rqbit-native',str(r)).replace('/tmp/padavan-rqbit',str(s)).replace('/usr/bin/qbt-folder',str(t/'folder')).replace('/usr/bin/rq-manager.sh',str(cmd)).replace('/usr/bin/rqbit',str(qemu)).replace('nvram get lan_ipaddr','echo 127.0.0.1').replace('"$app" "$@"',f'"$app" "{client}" --disable-trackers --dht-bootstrap-addrs 127.0.0.1:16881 "$@"')
    script=script.replace('/etc_ro/ca-certificates.crt',str(Path(os.environ.get('CERT','/etc/ssl/certs/ca-certificates.crt')).resolve()))

    # Simulate the LAN with loopback only. Keep the production private-range validation for other IPs.
    script=script.replace('nvram get lan_netmask','echo 255.255.255.0').replace('minbits=ip~','minbits=ip=="127.0.0.1"?8:ip~')
    busy=str(root/'optroot/bin/busybox')
    qbb=f"{qemu} -L {root}/optroot {busy}"
    # Verify production rules on a private /24 independently of the loopback transport test.
    validator=(root/'dual/rq-manager.sh').read_text().split('lan_range() {',1)[1].split('\n}',1)[0]
    validator=validator.replace('nvram get lan_ipaddr','echo 192.168.0.6').replace('nvram get lan_netmask','echo 255.255.255.0')
    vcmd='awk(){ '+qbb+' awk "$@"; }; lan_range() {'+validator+'\n}\nlan_range "$1"'
    for networks,valid in [('192.168.0.0/24,127.0.0.0/24',True),('192.168.1.0/24',False),('192.168.0.0/16',False),('192.168.0.1/32,192.168.1.0/24',False)]:
        result=sp.run([qemu,'-L',root/'optroot',busy,'sh','-c',vcmd,'test',networks])
        assert (result.returncode==0)==valid,networks
    inner=t/'manager.sh'
    wrappers=''.join(f'{ap}() {{ {qbb} {ap} "$@"; }}\n' for ap in ['grep','awk','sed','flock','md5sum','cut','head','stat','mknod','tail','ls'])
    wrappers+=f'curl() {{ {qemu} -L {root}/optroot {root}/optroot/usr/bin/curl "$@"; }}\n'
    wrappers+=f'openssl() {{ {qemu} -L {root}/optroot {root}/optroot/usr/bin/openssl "$@"; }}\n'
    from qb_ports import patch
    qb=patch((root/'optroot/usr/bin/qbt-manager.sh').read_text())
    # Use the actual manager functions, with isolated storage and simulated listener owners.
    shell=qb[qb.index('get_pref()'):qb.index('load_drive()')]+qb[qb.index('valid_port()'):qb.index('file_id()')]
    shell+=qb[qb.index('work_action()'):qb.index('case "$1" in\n status)')].replace('/usr/bin/rq-manager.sh owns','rq_owns')
    shell+='peer_info() {\n'+qb[qb.index('    echo "port=$(port)"'):qb.index('    echo "chosen=')]+'\n}\n'
    test=t/'qport'
    test.write_text(wrappers+shell+r"""
root=$1
conf=$root/q.conf
rwfs() { return 0; }
pid_for() { echo "$active"; }
listening() { return 0; }
owns_port() { return 0; }
rq_owns() { [ "$1" = 3030 ]; }
fail() { echo "$1"; }
printf '[BitTorrent]\nSession\\Port=51413\n[WebUI]\nPort=9080\n' > "$conf"
active=101
work_action port 3030 || exit 1
[ "$(port)" = 9080 ] && [ "$(get_pref next_port)" = 3030 ] || exit 2
peer_info | grep -q '^peerport=51413$' || exit 3
active=
[ "$(port)" = 3030 ] || exit 4
work_action port 3030 || exit 5
[ "$(profile_port)" = 3030 ] && [ ! -f "$root/manager/next_port" ] || exit 6
if work_action port 8080; then exit 7; fi
""")
    sp.run([qemu,'-L',root/'optroot',busy,'sh',test,t],check=True)
    print('qBittorrent deferred and stopped saves, peer port and other listener protection OK')
    inner.write_text(script.replace('set -f','set -f\n'+wrappers))
    cmd.write_text(f'#!/bin/sh\nexec {qbb} sh {inner} "$@"\n');cmd.chmod(0o755)

    def run(op,val='',bad=False):
        a=sp.run([cmd,op,val],capture_output=True,timeout=18,text=True)
        assert bool(a.returncode)==bad,(op,a.returncode,a.stdout,a.stderr)
        return a.stdout
    def status():
        return dict(x.split('=',1) for x in run('status').splitlines() if '=' in x)
    def wait(fn,secs=28):
        for i in range(secs*4):
            if fn():return
            time.sleep(.25)
        raise AssertionError(status())
    def alive():return 'running' in status()
    try:
        st=status()
        key=st['volume'].split('|')[0]
        dest=slot.name.encode().hex()
        assert dest in run('list',key+':')
        assert not run('list',key+':2e2e',True)
        settings=st['options'].split(':')
        settings[:3]=['13030','14240','23379'];settings[12]='1';settings[14]='5';settings[18]='0';settings[21]='2'
        assert settings[24:]==['0','256','256','1']
        volumes=mounts.read_text()
        mounts.write_text(volumes.splitlines(True)[1])
        run('save','0::61646d696e::'+':'.join(settings))
        assert status()['options']==':'.join(settings) and not status()['drive']
        run('start',bad=True)
        mounts.write_text(volumes)
        v=key+':'+dest+':61646d696e::'+':'.join(settings)
        run('save',v.replace('14240','13030'),True)
        run('folder','f:'+key+':'+dest,True)
        run('folder','d:'+key+':')
        assert status()['drive']==key and 'ready' not in status()
        run('start',bad=True)
        run('folder','c:'+key+':'+('new folder'.encode().hex()))
        assert (drive/'new folder').is_dir()
        run('folder','f:'+key+':2e2e',True)
        run('folder','f:'+key+':'+dest)
        assert status()['folder']==dest
        run('folder','d:'+key+':')
        assert status()['folder']==dest
        print('Separate drive, mkdir, folder, and same-drive re-save OK')
        assert status().get('ready')=='1'
        old=(r/'settings').read_text()
        (r/'settings').write_text(old.replace(':0:256:256:1 ', ' '))
        assert status()['options']==':'.join(settings) and status()['ready']=='1'
        mounts.write_text(volumes.splitlines(True)[1])
        run('save','0::61646d696e::'+':'.join(settings))
        mounts.write_text(volumes)
        assert (r/'settings').read_text()==old
        run('save',v.replace(':0:256:256:1',':1:128:256:1').replace('23379','14240'),True)
        run('save',v.replace(':0:256:256:1',':0:256:256:0'),True)
        run('save',v.replace(':0:256:256:1',':1:12:256:1'),True)
        assert (r/'settings').read_text()==old
        print('No-drive persistence, offline binding, RC1 upgrade and validation OK')
        run('boot');wait(alive)
        run('save',v,True)
        run('folder','d:'+key+':',True)
        args=Path('/proc/'+(s/'pid').read_text().strip()+'/cmdline').read_bytes().split(b'\x00')
        assert b'--experimental-enable-utp-listen' not in args
        assert b'--fastresume' in args and b'--preallocate' not in args
        assert args[args.index(b'--global-peer-limit')+1]==b'80'
        assert args[args.index(b'--dht-port')+1]==b'23379'
        assert str(slot).encode() in args
        time.sleep(3)
        def request(path):
            cred=base64.b64encode(('admin:'+run('secret').strip()).encode()).decode()
            req=urllib.request.Request('http://127.0.0.1:13030/'+path,headers={'Authorization':'Basic '+cred})
            return urllib.request.urlopen(req,timeout=5).read()
        try:
            urllib.request.urlopen('http://127.0.0.1:13030/dht/stats',timeout=5)
            raise AssertionError('missing authentication')
        except urllib.error.HTTPError as ex:
            assert ex.code==401
        assert b'<html' in request('web/')
        assert 'routing_table_size' in json.loads(request('dht/stats'))
        snap=status()
        assert int(snap['peak'])>=int(snap['rss'])>0
        assert snap['live_tcp']==snap['live_utp']=='0'
        assert 'routing_table_size' in snap and 'outstanding_requests' in snap
        run('owns','13030')
        run('owns','14240')
        run('owns','13031',True)
        # Exercise the actual embedded WebUI endpoint, anonymous logging, and a loopback transfer.
        import hashlib
        home=t/'seed';home.mkdir()
        piece=os.urandom(65536)
        (home/'test.bin').write_bytes(piece)
        torrent=b'd4:infod6:lengthi65536e4:name8:test.bin12:piece lengthi65536e6:pieces20:'+hashlib.sha1(piece).digest()+b'ee'
        env=dict(os.environ,HOME=str(home),XDG_DATA_HOME=str(home),XDG_CACHE_HOME=str(home),XDG_CONFIG_HOME=str(home),SSL_CERT_FILE=str(Path(os.environ["CERT"]).resolve()))
        seed=sp.Popen([qemu,client,'--listen-port','14241','--http-api-listen-addr','127.0.0.1:13031','--disable-upnp-port-forward','--disable-trackers','--disable-lsd','--ipv4-only','--disable-dht','server','start',home],env=env,stdout=sp.DEVNULL,stderr=sp.STDOUT)
        try:
            time.sleep(2)
            urllib.request.urlopen('http://127.0.0.1:13031/torrents?overwrite=true',torrent,timeout=5).read()
            wait(lambda:json.load(urllib.request.urlopen('http://127.0.0.1:13031/torrents/0/stats/v1',timeout=5))['finished'])
            auth=base64.b64encode(('admin:'+run('secret').strip()).encode()).decode()
            req=urllib.request.Request('http://127.0.0.1:13030/torrents?initial_peers=127.0.0.1:14241',torrent,{'Authorization':'Basic '+auth})
            urllib.request.urlopen(req,timeout=5).read()
            wait(lambda:json.loads(request('torrents/0/stats/v1'))['finished'])
            assert (slot/'test.bin').read_bytes()==piece
            log=run('log')
            assert 'torrent 0 added' in log and 'torrent 0 download completed' in log and '\x1b' not in log and 'test.bin' not in log, log[-500:]
            print('MIPS transfer, byte comparison and filtered live event log OK')
        finally:
            seed.terminate()
            try:seed.wait(timeout=4)
            except sp.TimeoutExpired:seed.kill();seed.wait()
        print('Folder, validation, boot, login and WebUI OK',flush=True)
        print(run('log')[-380:])
        old=(s/'pid').read_text()
        os.kill(int(old),signal.SIGKILL)
        wait(lambda:alive() and (s/'pid').read_text()!=old)
        assert status()['restarts']=='1' and 'Unexpected exit' in status()['last']
        print('Crash recovery OK',flush=True)
        run('stop');wait(lambda:not alive())
        wait(lambda:status()['result']=='Stopped')
        log=run('log')
        assert 'Fast Resume snapshots synced: 1' in log and 'flusher task is dead' not in log and 'error running rqbit: cancelled' not in log, log[-850:]
        bitmap=list(drive.rglob('*.bitv'))
        assert len(bitmap)==1 and bitmap[0].read_bytes()[0] & 128
        print('Fast Resume on-disk snapshot and manual stop acknowledgement OK')
        run('boot');time.sleep(6)
        assert not alive()
        def access(net):
            return '0:'+net.encode().hex()+':61646d696e::'+':'.join(settings)
        for net in ['0.0.0.0/0','192.168.1.0/24','127.0.0.1/32,10.0.0.0/8','127.0.0.1/32,','127.0.0.5/24','127.0.0.0/33']:
            run('save',access(net),True)
        run('save',access('127.0.0.3/32,127.0.0.1/32'))

        assert status().get('bypass')=='127.0.0.3/32,127.0.0.1/32'
        run('start');wait(alive);time.sleep(2)
        import http.client
        def probe_http(src,headers):
            c=http.client.HTTPConnection('127.0.0.1',13030,timeout=6,source_address=(src,0))
            c.request('GET','/stats',headers=headers)
            resp=c.getresponse();resp.read();c.close()
            return resp.status
        assert probe_http('127.0.0.1',{})==200
        assert probe_http('127.0.0.3',{})==200
        wait(lambda:json.loads(request('torrents/0/stats/v1'))['finished'])
        snap=status()
        assert snap.get('seeding_count')=='1' and snap.get('completed_count')=='1' and snap.get('active_count')=='1',snap
        assert all(k in snap for k in ['down_bps','up_bps','uptime_seconds'])
        run('folder','c1ea',True)
        print('Restarted torrent, live counts, speeds, uptime and protected logs OK')
        assert probe_http('127.0.0.2',{})==401
        assert probe_http('127.0.0.1',{'Origin':'https://example.org'})==401
        assert probe_http('127.0.0.1',{'Host':'example.org'})==401
        assert probe_http('127.0.0.1',{'X-Forwarded-For':'127.0.0.1'})==401
        assert probe_http('127.0.0.2',{'Authorization':'Basic '+base64.b64encode(('admin:'+run('secret').strip()).encode()).decode()})==200
        run('stop');wait(lambda:not alive())
        wait(lambda:status()['result']=='Stopped')
        run('folder','c1ea')
        assert not run('log') and not run('log','1') and bitmap[0].exists()
        run('save',access(''))
        print('Local subnet only, denied other address, origin, host and forwarded requests, fallback auth and Stop -> Start OK',flush=True)
        settings[24:27]=['1','128','256']
        settings[8]='0'
        settings[10]='0'
        settings[11]='1'
        password='tmp-check123!'
        run('save',key+':'+dest+':61646d696e:'+password.encode().hex()+':'+':'.join(settings))
        run('start');wait(alive);time.sleep(2)
        assert not run('secret') and probe_http('127.0.0.1',{})==401
        snap=status()
        assert snap['restarts']=='1' and 'Unexpected exit' in snap['last']
        assert 'routing_table_size' not in snap and snap.get('live_tcp')=='0',snap
        args=Path('/proc/'+(s/'pid').read_text().strip()+'/cmdline').read_bytes()
        assert b'--experimental-enable-utp-listen' in args
        env=Path('/proc/'+(s/'pid').read_text().strip()+'/environ').read_bytes()
        assert b'RQBIT_UTP_RX_KIB=128' in env and b'RQBIT_UTP_TX_KIB=256' in env
        assert ':37A0 ' in Path('/proc/net/udp').read_text()
        assert b'--disable-dht' in args and b'--preallocate' in args and b'--fastresume' not in args
        assert password.encode() not in args and password not in run('log')
        run('detach',str(drive));assert not alive()
        run('boot');wait(alive);time.sleep(2)
        run('shutdown');assert not alive()
        print('Stop, remount, detach and shutdown OK')
    finally:
        if s.exists():
            print(run('log')[-340:])
            run('shutdown')
