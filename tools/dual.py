"""Offline measurements only. Retain the RC4 kernel, validate every unpacked entry."""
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
    app=root/'usr/bin/rqbit'
    assert not app.exists()
    before=app.parent.stat()
    shutil.copyfile('client/rqbit',app)
    os.chmod(app,0o755)
    os.utime(app,(int(before.st_mtime),)*2)
    os.utime(app.parent,ns=(before.st_atime_ns,before.st_mtime_ns))
    expected=inventory(root)
    assert {k:v for k,v in expected.items() if k!='usr/bin/rqbit'}==original
    assert expected['usr/bin/rqbit'][2]==hashlib.sha256(Path('client/rqbit').read_bytes()).hexdigest()
    print('Original entries preserved', len(original))
    for name in ['usr/bin/qbittorrent-nox','usr/bin/rqbit']:
        print(name,expected[name][2])
    for block,tuned in [(262144,False),(524288,False),(1048576,False),(1048576,True)]:
        path=t/'root.sq'
        env=os.environ.copy()
        if tuned: env['LD_PRELOAD']=str(Path('xz-size.so').resolve())
        args=['mksquashfs',root,path,'-comp','xz','-b',str(block),'-all-root','-noappend','-no-exports','-no-progress','-no-xattrs','-nopad','-processors','3','-mkfs-time',str(struct.unpack_from('<I',fs,8)[0])]
        if block==262144: args+=['-noI']
        subprocess.run(args,env=env,check=True)
        dest=t/'verify'
        unpack(path,dest)
        assert inventory(dest)==expected
        shutil.rmtree(dest)
        raw=path.read_bytes()
        path.unlink()
        assert raw[:4]==b'hsqs' and struct.unpack_from('<I',raw,12)[0]==block and struct.unpack_from('<H',raw,20)[0]==4
        b=bytearray(image[:offset])+raw
        struct.pack_into('>I',b,12,len(b)-64)
        struct.pack_into('>I',b,24,zlib.crc32(b[64:]))
        b[4:8]=bytes(4)
        struct.pack_into('>I',b,4,zlib.crc32(b[:64]))
        assert b[64:offset]==image[64:offset] and zlib.crc32(b[64:])==struct.unpack_from('>I',b,24)[0]
        assert zlib.crc32(b[:4]+bytes(4)+b[8:64])==struct.unpack_from('>I',b,4)[0]
        table.append(f'{variant} block={block} tuned={tuned} bytes={len(b)} spare={limit-len(b)}')
        if len(b)<=limit and tuned:
            (out/f'{variant}.lab-only.bin').write_bytes(b)
    print(*table,sep='\n')
    (out/'sizes.txt').write_text('\n'.join(table)+'\n')
    (out/'hashes.txt').write_text(''.join(f'{v[2]}  {k}\n' for k,v in sorted(expected.items()) if isinstance(v[2],str) and len(v[2])==64))
