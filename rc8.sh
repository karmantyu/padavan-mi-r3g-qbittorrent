#!/usr/bin/env bash
set -euo pipefail
variant=${1:?standard or oc1100}
case "$variant" in standard|oc1100) ;; *) exit 2;; esac
project=$(cd "$(dirname "$0")" && pwd)
cd "$project"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
base=$work/padavan
git init -q "$base"
rev=$(cat UPSTREAM)
git -C "$base" fetch --depth=1 https://github.com/andro0045/padavan-ng.git "$rev"
git -C "$base" checkout -q --detach FETCH_HEAD
test "$(git -C "$base" rev-parse HEAD)" = "$rev"
(
 cd "$work"
 curl --retry 3 -fLsS https://github.com/andro0045/padavan-ng/releases/download/release-2026.12.28_10.41.53/toolchain_uClibc-ng-1.0.61.tar.xz -o tc.xz
 digest=$(curl -fsSL --retry 4 https://api.github.com/repos/andro0045/padavan-ng/releases/tags/release-2026.12.28_10.41.53 | jq -er '.assets[]|select(.name=="toolchain_uClibc-ng-1.0.61.tar.xz")|.digest')
 echo "$digest"
 echo "${digest#sha256:}  tc.xz"|sha256sum -c -
 tar tJf "$base/trunk/libs/libav/ffmpeg-4.4.9.tar.xz" | sed -n '1p'
 tar xJf tc.xz -C "$base"
 curl --retry 3 -fLsS https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/download/v1.0.0-rc.1/MI-R3G-qBittorrent-5.3.1-standard-rc1.trx -o rc1.trx
 echo 'cacc266c07887dbf1e91bf0144a3d377e5b03e84637e8bcd6de45a898044d672  rc1.trx' | sha256sum -c -
 unsquashfs -cat -o 1310720 rc1.trx usr/bin/qbittorrent-nox >qbittorrent-nox-5.3.1-mips
 sha256sum -c "$project/binary.sha256"
)
bash build.sh "$base" "$work/qbittorrent-nox-5.3.1-mips" "$variant" 2>&1 | tee "$work/log"
out=$(sed -n 's/^Build directory: //p' "$work/log" | head -1)
test -d "$out/review"
mkdir -p dist
python3 tools/clean-image.py "$out"/review/*.trx "dist/MI-R3G-qBittorrent-5.3.1-$variant-rc8base.trx"
cp "$out/source/trunk/.config" "dist/$variant.config"
cp "$out/source/trunk/linux-3.4.x/.config" "dist/$variant-kernel.config"
(cd dist && sha256sum *"$variant"-rc8base.trx "$variant"*.config > "$variant-SHA256SUMS" && sha256sum -c "$variant-SHA256SUMS")
