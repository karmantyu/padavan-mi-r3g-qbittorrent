"""Assemble Dual v1.0.0 with the rebuilt kernel and verify every unpacked entry."""
from pathlib import Path
import runpy, os, sys, struct, zlib, hashlib, subprocess, tempfile, shutil
lib=runpy.run_path("tools/clean-image.py")
check,unpack,inventory,offset,limit=[lib[k] for k in ("check","unpack","inventory","OFFSET","LIMIT")]
variant=sys.argv[1]
src=next(Path('base').glob('*.trx'))
image=src.read_bytes()
fs=check(image)
out=Path('results')
table=[]
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    (t/'src').write_bytes(fs)
    root=t/'root'
    unpack(t/'src',root)
    original=inventory(root)
    srcdir=Path("dual")
    assert b'/usr/bin/rq-manager.sh' in (root/'usr/sbin/httpd').read_bytes()
    assert 'CONFIG_SQUASHFS_FRAGMENT_CACHE_SIZE=3\n' in Path(f'base/{variant}-kernel.config').read_text()
    added={'usr/bin/dual-rwfs.sh':(srcdir/'rwfs.sh',0o755),'usr/bin/drive-lib.sh':(srcdir/'drive-lib.sh',0o644),
           'www/storage3.js':(srcdir/'storage.js',0o644),'usr/bin/rqbit':(Path('client/rqbit'),0o755),
           'usr/bin/rq-manager.sh':(srcdir/'rq-manager.sh',0o755),
           'www/rq-manager7.js':(srcdir/'rq-manager.js',0o644)}
    changed={'www/Advanced_SettingBackup_Content.asp','www/qbt-manager.js','usr/bin/qbt-manager.sh','www/Advanced_AiDisk_others.asp'}
    for dest,(source,mode) in added.items():
        assert dest not in original
        p=root/dest
        shutil.copyfile(source,p)
        os.chmod(p,mode)
        os.utime(p,(original[str(Path(dest).parent)][1],)*2)
    def insert(filename,needle,extra):
        p=root/filename
        data=p.read_bytes()
        assert data.count(needle)==1
        p.write_bytes(data.replace(needle,needle+extra))
    insert('usr/bin/qbt-manager.sh',b'umask 077\n',b'''case "$1" in
    boot) /usr/bin/rq-manager.sh boot ;;
    shutdown) /usr/bin/rq-manager.sh shutdown ;;
    detach) /usr/bin/rq-manager.sh detach "$2" || exit 1 ;;
esac
''')
    manager=root/'usr/bin/qbt-manager.sh'
    lib=(srcdir/'drive-lib.sh').read_bytes()
    assert manager.read_bytes().count(lib)==1
    manager.write_bytes(manager.read_bytes().replace(lib,b'. /usr/bin/drive-lib.sh || exit 1\n'))
    from qb_ports import patch
    manager.write_bytes(patch(manager.read_text()).encode())
    (root/'www/qbt-manager.js').write_bytes((srcdir/'qbt-manager.js').read_bytes())
    settings=root/'www/Advanced_SettingBackup_Content.asp'
    pos=settings.read_bytes()
    marker=b'<table width="100%" cellpadding="4" cellspacing="0" class="table" id="tbl_rwfs"'
    assert pos.count(marker)==1
    settings.write_bytes(pos.replace(marker,(srcdir/'rwfs.html').read_bytes()+marker))
    page=root/'www/Advanced_AiDisk_others.asp'
    anchor=b'<script src="/qbt-manager.js"></script>'
    from login_markup import use_page_apply
    page.write_bytes(use_page_apply(page.read_bytes().decode('latin1')).encode('latin1'))
    assert page.read_bytes().count(anchor)==1
    page.write_bytes(page.read_bytes().replace(anchor,b'<script src="/storage3.js"></script>\n<script src="/qbt-manager.js?v=2"></script>'+b'\n'+(srcdir/'panel.html').read_bytes()))
    insert('www/Advanced_AiDisk_others.asp', b'function applyRule(){\n\tif(validForm()){',
           b"\n"+(srcdir/"apply.js").read_bytes())
    for name in changed|{'usr/bin','www'}:
        os.utime(root/name,(original[name][1],)*2)
    expected=inventory(root)
    assert expected.keys()==original.keys()|added.keys()
    assert {k for k in original if expected[k]!=original[k]}==changed
    for name,(source,mode) in added.items():
        assert expected[name][2]==hashlib.sha256(source.read_bytes()).hexdigest()
    print('Base entries retained',len(original),'updated',sorted(changed),'added',sorted(added))
    for name in ['usr/bin/qbittorrent-nox','usr/bin/rqbit']:
        print(name,expected[name][2])
    block=1048576
    tuned=True
    path=t/'root.sq'
    env=os.environ.copy()
    if tuned: env['LD_PRELOAD']=str(Path('xz-size.so').resolve())
    args=['mksquashfs',root,path,'-comp','xz','-b',str(block),'-all-root','-noappend','-no-exports','-no-progress','-no-xattrs','-nopad','-processors','3','-mkfs-time',str(struct.unpack_from('<I',fs,8)[0])]
    subprocess.run(args,env=env,check=True)
    dest=t/'verify'
    unpack(path,dest)
    assert inventory(dest)==expected
    shutil.rmtree(dest)
    raw=path.read_bytes()
    path.unlink()
    assert raw[:4]==b'hsqs' and struct.unpack_from('<I',raw,12)[0]==block and struct.unpack_from('<H',raw,20)[0]==4
    raw+=bytes(-len(raw)%4)
    b=bytearray(image[:offset])+raw
    struct.pack_into('>I',b,12,len(b)-64)
    struct.pack_into('>I',b,24,zlib.crc32(b[64:]))
    b[4:8]=bytes(4)
    struct.pack_into('>I',b,4,zlib.crc32(b[:64]))
    assert b[64:offset]==image[64:offset] and zlib.crc32(b[64:])==struct.unpack_from('>I',b,24)[0]
    assert zlib.crc32(b[:4]+bytes(4)+b[8:64])==struct.unpack_from('>I',b,4)[0]
    table.append(f'{variant} block={block} tuned={tuned} bytes={len(b)} spare={limit-len(b)}')
    assert len(b)<=limit,table
    (out/f'MI-R3G-Dual-v1.0.0-{variant}.trx').write_bytes(b)
    print(*table,sep='\n')
    (out/'sizes.txt').write_text('\n'.join(table)+'\n')
    (out/'hashes.txt').write_text(''.join(f'{v[2]}  {k}\n' for k,v in sorted(expected.items()) if isinstance(v[2],str) and len(v[2])==64))

