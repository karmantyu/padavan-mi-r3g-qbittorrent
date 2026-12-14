#!/usr/bin/env python3
"""Offline MI-R3G image postprocessor. Never writes to a device or replaces input."""
import argparse, hashlib, lzma, os, re, stat, struct, subprocess, tempfile, zlib
from pathlib import Path

OFFSET = 0x140000
LIMIT = 20971520
QBT = '4d97e23473eb6e178623cc8733a3a86b26ce6ba1d1d7afea8db8f0cb946ff671'
HOME = re.compile(rb"/home/[^/\x00\s]+/(?=(?:mi-r3g-build-[A-Za-z0-9]+/|padavan/|RT288x_SDK/))")
RPATH = {'sbin/'+p for p in ('parted','exportfs','rpc.mountd','rpc.nfsd')}
def require(cond, msg):
    if not cond:
        raise ValueError(msg)

def check(b):
    h = bytearray(b[:64])
    magic, crc, _, size, _, _, data_crc = struct.unpack_from('>7I',h)
    h[4:8] = bytes(4)
    require(magic==0x27051956 and zlib.crc32(h)==crc and h[36:43]==b'MI-R3G\0', 'header')
    require(len(b)==size+64<=LIMIT and zlib.crc32(b[64:])==data_crc, 'size/CRC')
    require(h[60:]==struct.pack('>I',OFFSET) and b[OFFSET:OFFSET+4]==b'hsqs', 'layout')
    require(struct.unpack_from('<I',b,OFFSET+12)[0]==262144 and struct.unpack_from('<H',b,OFFSET+20)[0]==4, 'SquashFS')
    kernel = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE)
    code = kernel.decompress(b[64:OFFSET],max_length=32<<20)
    require(kernel.eof and not HOME.search(code), 'kernel')
    return b[OFFSET:]

def clean(path, data):
    if not HOME.search(data):
        return data
    if path == 'usr/share/terminfo/v/vt220':
        return HOME.sub(lambda m: b'/build/'+b'x'*(len(m[0])-8)+b'/',data)
    require(data[:6]==b'\x7fELF\x01\x01' and struct.unpack_from('<H',data,18)[0]==8, path)
    buf = bytearray(data)
    if path in RPATH:
        off = struct.unpack_from('<I',buf,28)[0]
        stride,num = struct.unpack_from('<HH',buf,42)
        dyn, = [struct.unpack_from('<I',buf,p+4)[0] for p in range(off,off+stride*num,stride)
                if struct.unpack_from('<I',buf,p)[0]==2]
        tags = []
        while struct.unpack_from('<I',buf,dyn+8*len(tags))[0]:
            tags.append(struct.unpack_from('<II',buf,dyn+8*len(tags)))
        j, = [i for i,(tag,val) in enumerate(tags) if tag==15]
        # Move only DT_VERSYM. DT_MIPS_RLD_MAP_REL is position dependent.
        require(tags[-1][0]==0x6ffffff0 and not any(t==29 for t,v in tags),path)
        struct.pack_into('<II',buf,dyn+8*j,*tags[-1])
        struct.pack_into('<II',buf,dyn+8*(len(tags)-1),0,0)
        buf,count = re.subn(rb'/home/[^\x00]+?/source/trunk/stage/lib(?=\x00)',lambda m: bytes(len(m[0])),buf)
        require(count==1,path)
    # Use equal-length metadata so that string offsets and section sizes stay fixed.
    def replace(m):
        return b'/build/'+b'x'*(len(m[0])-8)+b'/'
    buf = HOME.sub(replace,buf)
    require(len(buf)==len(data) and not HOME.search(buf),path)
    return bytes(buf)

def inventory(root, edit=False):
    items = {}
    for p in [root,*root.rglob('*')]:
        name = str(p.relative_to(root))
        st = p.lstat()
        if stat.S_ISLNK(st.st_mode):
            value = os.readlink(p)
            require(not HOME.search(os.fsencode(value)),name)
        elif stat.S_ISDIR(st.st_mode):
            value = None
        else:
            require(stat.S_ISREG(st.st_mode) and st.st_nlink==1,name)
            data = p.read_bytes()
            if edit:
                new = clean(name,data)
                if new!=data:
                    print('Cleaned',name,flush=True)
                    p.write_bytes(new)
                    os.chmod(p,stat.S_IMODE(st.st_mode))
                    os.utime(p,ns=(st.st_atime_ns,st.st_mtime_ns))
                data = new
            require(not HOME.search(data),name)
            value = hashlib.sha256(data).hexdigest()
            if name in RPATH:
                dynamic = subprocess.check_output(['readelf','-d',p])
                require(b'RPATH' not in dynamic and b'RUNPATH' not in dynamic,name)
        items[name] = (st.st_mode,int(st.st_mtime),value)
    require(items['usr/bin/qbittorrent-nox'][2]==QBT,'qBittorrent')
    require(RPATH.union({'usr/sbin/lpd','usr/sbin/u2ec'})<=items.keys(),'missing components')
    return items

def unpack(fs,root):
    subprocess.run(['unsquashfs','-no-progress','-no-xattrs','-processors','2','-d',root,fs],check=True,umask=0)

def modes(fs):
    rows=subprocess.check_output(['unsquashfs','-lln',fs]).splitlines()
    return sorted((r.split()[0],r.split()[1],r.split(None,5)[5]) for r in rows if r.strip())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    require(os.geteuid()!=0,'Run without sudo')
    require(not args.output.exists() and args.source.is_file(),'check input or output')
    image = args.source.read_bytes()
    fs = check(image)
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        (d/'in').write_bytes(fs)
        unpack(d/'in',d/'root')
        expected=inventory(d/'root',True)
        subprocess.run(['mksquashfs',d/'root',d/'out','-comp','xz','-b','262144','-noI',
                        '-noappend','-all-root','-no-exports','-no-xattrs','-nopad','-no-progress',
                        '-processors','2','-mkfs-time',str(struct.unpack_from('<I',fs,8)[0])],check=True)
        result=bytearray(image[:OFFSET])+(d/'out').read_bytes()
        struct.pack_into('>I',result,12,len(result)-64)
        struct.pack_into('>I',result,24,zlib.crc32(result[64:]))
        result[4:8]=bytes(4)
        struct.pack_into('>I',result,4,zlib.crc32(result[:64]))
        require(result[64:OFFSET]==image[64:OFFSET] and check(result)==(d/'out').read_bytes(),'layout')
        require(modes(d/'in')==modes(d/'out'),'mode, owner or path changed')
        unpack(d/'out',d/'verify')
        actual=inventory(d/'verify')
        require(actual==expected, 'inventory mismatch '+str([k for k in expected if actual.get(k)!=expected[k]][:10]))
        with args.output.open('xb') as f:
            f.write(result)
        print(hashlib.sha256(result).hexdigest(), args.output, len(result))
if __name__=='__main__':
    main()
