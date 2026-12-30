from pathlib import Path
import tempfile,subprocess
with tempfile.TemporaryDirectory() as d:
 p=Path(d)
 base=p/'data'
 base.mkdir()
 m=p/'mounts'
 line=f'ubi0:user {base} ubifs rw,relatime 0 0\n'
 m.write_text(line)
 s=Path(__file__).with_name('rwfs.sh').read_text().replace('/mnt/opt',str(base)).replace('/proc/mounts',str(m)).replace('/tmp/padavan-',d+'/').replace('pidof ','false ')
 import os
 q=[os.getenv('QEMU','/usr/bin/qemu-mipsel'),'-L','optroot','optroot/bin/busybox']
 q=[str(Path(x).absolute()) if x!='-L' else x for x in q]
 s=''.join(f'{a}() {{ {" ".join(q)} {a} "$@"; }}\n' for a in 'cp mv mkdir rm rmdir awk find touch du'.split())+'sync() { :; }\n'+s
 def run(action,ok=True,script=s):
    r=subprocess.run(q+['sh','-c',script,'test',action],capture_output=True,text=True)
    assert (r.returncode==0)==ok,(action,r.stdout,r.stderr)
    return r.stdout
 for name in ['qbittorrent-native','rqbit-native','etc','bin','other']:
    (base/name).mkdir()
    (base/name/'data').write_text('original')
 run('cleanup',False)
 (base/'etc/entware_release').touch()
 (base/'bin/opkg').touch()
 assert 'legacy=1' in run('status')
 m.write_text(line+f'/dev/sda1 {base}/etc vfat rw 0 0\n')
 run('cleanup',False)
 m.write_text(line)
 (p/'rqbit').mkdir()
 (p/'rqbit/run').touch()
 run('backup',False)
 run('cleanup',False)
 (p/'rqbit/run').unlink()
 (base/'lib').symlink_to(base/'other')
 run('cleanup',False)
 (base/'lib').unlink()
 run('backup',False,s.replace('$(free_k)','10'))
 run('backup')
 run('backup')
 run('cleanup')
 assert not (base/'etc').exists()
 for name in ['qbittorrent-native','rqbit-native','other']:
    assert (base/name/'data').read_text()=='original'
 (base/'rqbit-native/data').write_text('modified')
 run('restore')
 assert (base/'rqbit-native/data').read_text()=='original'
 print('RWFS checks OK')
