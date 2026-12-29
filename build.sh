#!/usr/bin/env bash
set -euo pipefail
trap 'echo "Build failed at line $LINENO: $BASH_COMMAND" >&2' ERR
variant=${3:-standard}
case "$variant" in standard|oc1100) ;; *) exit 2;; esac
project=$(cd "$(dirname "$0")" && pwd)
base=$(realpath "${1:?Padavan checkout with toolchain/out required}")
binary=$(realpath "${2:?Static qBittorrent executable required}")
rev=$(cat "$project/UPSTREAM")
[[ -x "$base/toolchain/out/bin/mipsel-linux-uclibc-gcc" ]]
[[ $(sha256sum "$binary" | cut -d' ' -f1) == $(cut -d' ' -f1 "$project/binary.sha256") ]]
readelf -h "$binary" | grep 'Machine:.*MIPS'
readelf -h "$binary" | grep 'little endian'
if readelf -l "$binary" | grep INTERP; then exit 1; fi
bash "$project/tests/check.sh" "$base"
out=$(mktemp -d "$HOME/mi-r3g-build-XXXXXX")
target="$out/source"
echo "Build directory: $out"
git clone -q --local --no-checkout "$base" "$target"
cd "$target"
git checkout -q --detach "$rev"
git apply "$project/patches/native.patch"
python3 "$project/dual/prepare.py"
cp "$project/MI-R3G.config" trunk/.config
grep -qx 'CONFIG_FIRMWARE_PRODUCT_ID="MI-R3G"' trunk/.config
if grep -E '^CONFIG_FIRMWARE_CPU_900MHZ=y' trunk/.config; then exit 1; fi
if [[ $variant == oc1100 ]]; then
    git apply "$project/patches/mi-r3g-1100.patch"
    sed -i 's/^#CONFIG_FIRMWARE_CPU_900MHZ=y$/CONFIG_FIRMWARE_CPU_900MHZ=y/' trunk/.config
    grep -Fxq 'CONFIG_FIRMWARE_CPU_900MHZ=y' trunk/.config
fi
ln -sT "$base/toolchain/out" toolchain/out
web=trunk/user/www/n56u_ribbon_fixed
cp trunk/user/www/logo/padavan.png "$web/bootstrap/img/padavan_logo.png"
sed -i '/background-image: url("\/bootstrap\/img\/padavan_logo.png");/c\    background: url("/bootstrap/img/padavan_logo.png") center center no-repeat;' "$web/bootstrap/css/main.css"
grep -Fq 'url("/bootstrap/img/padavan_logo.png") center center no-repeat' "$web/bootstrap/css/main.css"
install -m 755 "$binary" trunk/user/optware/qbittorrent-nox
cd trunk
# The upstream wrapper finishes by running make; pipefail retains its exit code.
marker=$(mktemp)
trap 'rm -f "$marker"' EXIT
bash build_firmware.sh 2>&1 | tee "$target/native-build.log"
image=$(find images -maxdepth 1 -name 'MI-R3G*.trx' -newer "$marker" -print -quit)
[[ -n "$image" && -s "$image" ]]
size=$(stat -c %s "$image")
((size <= 20971520)) || { echo "Image exceeds MI-R3G firmware partition: $size" >&2; exit 1; }
unsquashfs -s images/ramdisk | grep -Eq 'Block size[[:space:]]+262144'
unsquashfs -cat images/ramdisk usr/bin/qbittorrent-nox | cmp - "$binary"
unsquashfs -cat images/ramdisk usr/bin/qbt-manager.sh | cmp - user/optware/qbt-manager.sh
unsquashfs -cat images/ramdisk www/qbt-manager.js | cmp - user/www/n56u_ribbon_fixed/qbt-manager.js
unsquashfs -cat images/ramdisk www/bootstrap/img/padavan_logo.png | cmp - user/www/logo/padavan.png
unsquashfs -cat images/ramdisk usr/bin/qbt-folder | cmp - romfs/usr/bin/qbt-folder
readelf -h romfs/usr/bin/qbt-folder | grep -q 'Machine:.*MIPS'
for tool in ubiattach ubidetach ubiformat ubimkvol; do
    [[ -x "romfs/sbin/$tool" || -x "romfs/usr/sbin/$tool" ]] || { echo "Missing RWFS tool: $tool"; exit 1; }
done
python3 - "$image" <<'PY'
from pathlib import Path
import struct,sys,zlib
img=Path(sys.argv[1]).read_bytes()
fs=Path('images/ramdisk').read_bytes()
hdr=bytearray(img[:64])
magic,hcrc,_,size,_,_,crc=struct.unpack_from('>7I',hdr)
hdr[4:8]=bytes(4)
if not (magic==0x27051956 and zlib.crc32(hdr)==hcrc and len(img)==size+64 and
        zlib.crc32(img[64:])==crc and img.endswith(fs) and b'MI-R3G' in hdr):
    sys.exit('Firmware header, payload or appended filesystem mismatch')
PY
if [[ $variant == oc1100 ]]; then
    grep -Fx 'CONFIG_RALINK_MT7621_PLL900=y' linux-3.4.x/.config
else
    grep -Fx '# CONFIG_RALINK_MT7621_PLL900 is not set' linux-3.4.x/.config
fi
for k in UBIFS_FS MTD_UBI AMNEZIAWG; do
    grep -Ex "CONFIG_${k}=(y|m)" linux-3.4.x/.config
done
mkdir "$out/review"
name=MI-R3G_bootloader-clock_qBittorrent-5.3.1_test
if [[ $variant == oc1100 ]]; then name=MI-R3G_1100_qBittorrent-5.3.1_experimental; fi
cp "$image" "$out/review/$name.trx"
cp .config "$out/review/$name.config"
cp linux-3.4.x/.config "$out/review/kernel.config"
(cd "$out/review" && sha256sum *.trx *.config > SHA256SUMS && cat SHA256SUMS)
echo "Review only: $out/review ($size bytes)"
