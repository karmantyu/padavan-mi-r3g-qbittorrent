#!/usr/bin/env bash
set -euo pipefail
base=$(realpath "${1:?Pass a Padavan Git repository}")
cd "$(dirname "$0")/.."
project=$PWD
d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT
bash -n build.sh
mapfile -t files < <(awk '/^diff --git /{print substr($3,3)}' patches/native.patch)
rev=$(cat UPSTREAM)
# Only extract existing preimages. New files must be absent upstream.
git -C "$base" ls-tree -r --name-only "$rev" -- "${files[@]}" > "$d/list"
mapfile -t existing < "$d/list"
[[ ${#existing[@]} == 8 ]]
git -C "$base" archive "$rev" -- "${existing[@]}" | tar -xf - -C "$d"
cd "$d"
git init -q
git apply --check "$project/patches/native.patch"
git apply "$project/patches/native.patch"
m=trunk/user/optware/qbt-manager.sh
sh -n "$m"
sh "$project/tests/rc4.sh" "$m"
gcc -std=gnu99 -Wall -fsyntax-only trunk/user/optware/qbt-folder.c
if command -v node >/dev/null; then
    node --check trunk/user/www/n56u_ribbon_fixed/qbt-manager.js
else echo 'SKIP JS syntax (node unavailable)'; fi
sed -n '/^valid_port() {/,/^file_id() {/p' "$m" > functions
. ./functions
conf=$d/profile.conf
bin=/usr/bin/qbittorrent-nox
get_pref() { echo 9081; }
save_pref() { echo "$2" > "$d/saved"; }
pid_for() { echo "${pid:-}"; }
owns_port() { [[ $1 == 77 && $2 == 9080 ]]; }
printf '%s\n' '[Preferences]' 'WebUI\Port=9080' 'Keep=yes' > "$conf"
[[ $(port) == 9080 ]]
pid=77
[[ $(port) == 9080 ]]
pid=99
[[ $(port) == 9081 ]]
if set_stopped_port 9090; then exit 1; fi
pid=
set_stopped_port 9090
[[ $(port) == 9090 && $(cat saved) == 9090 ]]
grep -qx 'Keep=yes' "$conf"
for p in 0 65536 08 invalid ''; do if valid_port "$p"; then exit 1; fi; done
valid_port 65535
echo 'PASS patch, shell, C syntax and simulated WebUI port checks'
