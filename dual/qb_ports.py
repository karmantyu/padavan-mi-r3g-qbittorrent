"""Extend the pinned native manager without rewriting unrelated profile keys."""
def patch(text):
    def edit(a,b):
        nonlocal text
        assert text.count(a)==1,a
        text=text.replace(a,b)
    edit('port() {\n    configured=$(profile_port)',r'''port() {
    pending=$(cat "$root/manager/next_port" 2>/dev/null)
    if valid_port "$pending" && [ -z "$(pid_for "$bin")" ]; then echo "$pending"; return; fi
    configured=$(profile_port)''')
    edit('    echo "port=$(port)"',r'''    echo "port=$(port)"
    pending=$(cat "$root/manager/next_port" 2>/dev/null)
    if valid_port "$pending"; then echo "nextport=$pending"; fi
    awk '
      /^\[/ {section=$0}
      section=="[BitTorrent]" && /^Session\\Port=/ {split($0,a,"="); peer=a[2]}
      section=="[Preferences]" && /^Connection\\PortRangeMin=/ {split($0,a,"="); old=a[2]}
      END {if(peer=="")peer=old; if(peer~/^[0-9]+$/ && peer>0 && peer+0<=65535)print "peerport=" peer}
    ' "$conf" 2>/dev/null''')
    edit('            fail "Port in use by another listener."',r'''            if /usr/bin/rq-manager.sh owns "$2"; then
                if [ -n "$owner" ]; then
                    save_pref next_port "$2"
                else
                    set_stopped_port "$2" && rm -f "$root/manager/next_port"
                fi
                return
            fi
            fail "Port in use by another listener."''')
    edit('                save_pref port "$2"\n','                save_pref port "$2" && rm -f "$root/manager/next_port"\n')
    edit('            set_stopped_port "$2"\n','            set_stopped_port "$2" && rm -f "$root/manager/next_port"\n')
    edit('        save_pref port "$2" ;;','        save_pref port "$2" && rm -f "$root/manager/next_port" ;;')
    edit('    encoded=$(folder_pref)\n    key=$(drive_key "$mount_name")',r'''    if [ -f "$root/manager/next_port" ] && [ "$(get_pref next_port)" = "$1" ]; then
        set_stopped_port "$1" && rm -f "$root/manager/next_port" || return 1
    fi
    encoded=$(folder_pref)
    key=$(drive_key "$mount_name")''')
    edit('status() {\n    echo "watch=',r'''qb_metrics() {
    # Monotonic uptime on Padavan MIPS (Linux USER_HZ=100).
    awk 'NR==1 {u=$1;next} NF>=22 {n=int(u-$22/100); if(n>=0) print "uptime_seconds=" n}' /proc/uptime "/proc/$1/stat" 2>/dev/null
    # Only use a local WebUI that explicitly allows a loopback client. Never send credentials.
    [ "$(setting "$conf" AuthSubnetWhitelistEnabled)" = true ] || return
    [ "$(setting "$conf" 'HTTPS\Enabled')" != true ] || return
    echo "$(setting "$conf" AuthSubnetWhitelist)" | grep -Eq '(^|[, "])127[.]0[.]0[.](0/(8|16|24)|1/32)([, "]|$)' || return
    local_port=$(port)
    valid_port "$local_port" && owns_port "$1" "$local_port" || return
    url="http://127.0.0.1:$local_port/api/v2"
    curl -q --noproxy '*' -fs --max-time 2 --max-filesize 524288 "$url/transfer/info" "$url/torrents/info" -w '\n' 2>/dev/null |
    awk '
      /^\{.*\}$/ {
        if(match($0,/"dl_info_speed":[0-9]+/))print "down_bps=" substr($0,RSTART+16,RLENGTH-16)
        if(match($0,/"up_info_speed":[0-9]+/))print "up_bps=" substr($0,RSTART+16,RLENGTH-16)
      }
      /^\[.*\]$/ {
        complete=gsub(/"progress":1([.]0+)?[,}]/,"")
        seed=gsub(/"state":"(uploading|stalledUP|forcedUP)"/,"")
        down=gsub(/"state":"(downloading|stalledDL|forcedDL|metaDL|forcedMetaDL)"/,"")
        print "active_count=" (seed+down)
        print "completed_count=" complete
        print "seeding_count=" seed
      }'
}
status() {
    echo "watch=''')
    edit('then echo "memory=$(sample "$current")";','then echo "memory=$(sample "$current")"; qb_metrics "$current";')
    edit('case "$1" in shutdown|detach) work "$@" ;;',r'''case "$1" in
 shutdown)
    work "$@" || exit 1
    if rwfs && ! mountpoint -q /opt && ! pidof rqbit >/dev/null && ! pidof qbittorrent-nox >/dev/null; then
        sync
        umount /mnt/opt || logger -t dual "RWFS still busy during shutdown"
    fi ;;
 detach) work "$@" ;;''')
    return text
