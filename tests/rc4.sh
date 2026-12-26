#!/bin/sh
set -eu
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
sed -n '/^# RC4\./,/^start_at() {/p' "$1" | sed '$d' > "$d/functions"
state=$d
profile=$d/p
legacy=/opt/etc/qBittorrent_entware
bin=unused
. "$d/functions"
mkdir -p "$logs"
conf=$d/q.conf
cat > "$conf" <<'END'
[Application]
FileLogger\Path=/opt/etc/qBittorrent_entware/data/logs
FileLogger\Enabled=false
[BitTorrent]
Session\DiskQueueSize=104857600
Session\DefaultSavePath=/media/Transcend/down
[WebUI]
Port=9080
END
test "$(log_mode "$conf")" = native
tune "$conf" optimized native
tune "$conf" optimized native
test "$(grep -c DiskQueueSize "$conf")" = 1
grep -Fqx 'Session\DiskQueueSize=4194304' "$conf"
grep -Fqx 'FileLogger\Enabled=false' "$conf"
grep -Fqx 'FileLogger\Path=logs' "$conf"
grep -Fqx 'Session\DefaultSavePath=/media/Transcend/down' "$conf"
grep -Fqx 'Port=9080' "$conf"
tune "$conf" defaults keep
! grep -q DiskQueueSize "$conf"
printf 'password=never-show\nhttp://local\nhello\n' > "$d/session"
test "$(filtered "$d/session" 1024)" = hello
rwfs() { return 0; }
usb() { test "$mounted" = yes; }
get_pref() { echo 1; }
pid_for() { :; }
port() { echo 9080; }
uptime_s() { echo "$clock"; }
memory_ok() { test "$ram" = yes; }
message() { :; }
start_at() { echo "$1" >> "$d/calls"; return 1; }
touch "$d/calls"
echo 123 > "$state/armed"
echo 0 > "$state/since"
mounted=yes
ram=yes
for clock in 59 60 239 240 839 840 1500; do retry 123; done
test "$(wc -l < "$d/calls")" = 3
clock=3000
mounted=no
retry 123
mounted=yes
ram=no
retry 123
ram=yes
rm "$state/armed"
retry 123
test "$(wc -l < "$d/calls")" = 3
for i in 1 2 3 4 5; do truncate -s 524288 "$logs/qbittorrent.log.bak$i"; done
truncate -s 524288 "$logs/qbittorrent.log"
trim_logs
test "$(ls "$logs" | wc -l)" = 4
echo "PASS RC4 profile, redaction, rotation, retry limits, memory, unmount and stop"
