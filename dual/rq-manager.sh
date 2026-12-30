#!/bin/sh
# Padavan MI-R3G dual RC8. Trusted private USB volumes only.
PATH=/usr/sbin:/usr/bin:/sbin:/bin
export PATH
umask 077
set -f
s=/tmp/padavan-rqbit
r=/mnt/opt/rqbit-native
app=/usr/bin/rqbit
folder=/usr/bin/qbt-folder
self=/usr/bin/rq-manager.sh
mkdir -p "$s" || exit 1
defaults=3030:4240:23378:40:80:2:6:1:1:1:1:0:0:1:30:3:0:0:1:0:1:1:1:0:0:256:256:1
note() { echo "$*" > "$s/result"; }
rwfs() { awk '$2=="/mnt/opt" && $3=="ubifs" && $4~/^rw,/{ok=1} END{exit !ok}' /proc/mounts; }
. /usr/bin/drive-lib.sh || exit 1
resolve() {
    [ "${#1}" = 32 ] || return 1
    mp=$(resolve_drive "$1")
    [ -n "$mp" ] || return 1
    drive=$(printf '%b' "$mp")
}
running() {
    pid=$(cat "$s/pid" 2>/dev/null)
    case "$pid" in ''|*[!0-9]*) return 1;; esac
    [ "/proc/$pid/exe" -ef "$app" ]
}
lock() { exec 9>"$s/lock"; flock -x 9 || exit 1; }
unlock() { flock -u 9 || exit 1; exec 9>&-; }
load() {
    key=; path=; user=61646d696e; pass=; opts=$defaults; token=; bypass=
    if rwfs && [ -f "$r/settings" ]; then
        IFS=' ' read -r key path opts user pass token bypass < "$r/settings" || return 1
        [ "$key" != - ] || key=
        [ "$token" != - ] || token=
        # Upgrade the 24 RC1 fields in memory. Persist on explicit Save only.
        if [ "$(echo "$opts" | awk -F: '{print NF}')" = 24 ]; then opts=$opts:0:256:256:1; fi
        [ "$path" != - ] || path=
        [ "$pass" != - ] || pass=
    fi
}
parse() {
    echo "$opts" | awk -F: '
    BEGIN{split("65535 65535 65535 200 512 4 32 4 1 1 1 1 1 1 600 10 1000000 1000000 1 1 1 2 4 1 1 1024 1024 1",max," ")}
    NF!=28 {exit 1}
    {for(i=1;i<=NF;i++) if($i !~ /^(0|[1-9][0-9]*)$/ || $i+0>max[i]+0 ||
      (i<=3 && $i<1024) || ((i<=8 || i==16 || i==23) && !$i) || (i==15 && $i<5)) exit 1
     if ($1==$2 || (!$25 && !$28) || ($25 && $9 && $2==$3) || ($24 && $11)) exit 1
     for(i=26;i<=27;i++) if($i !~ /^(64|128|256|512|1024)$/) exit 1}' || return 1
    IFS=: read -r web tcp udp per global workers blocking init dht persist fast pre auto watch delay retries downrate uprate lsd upnp ipv4 level mb volatile utp rx tx tcp_on <<END
$opts
END
}
hexstr() { printf '%b' "$(printf '%s' "$1" | sed 's/../\\x&/g')"; }
valid_hex() { echo "$1" | grep -Eq '^([2-6][0-9a-f]|7[0-e])+$'; }
choose() {
    resolve "$key" || return 1
    dest=$("$folder" path "$drive" "$path") || return 1
    case "$dest" in "$drive"/.padavan-rqbit*) return 1;; esac
    root="$drive/.padavan-rqbit"
    slot="$root/$(drive_key "$path")"
    [ ! -L "$root" ] && [ ! -L "$slot" ]
}
ready() {
    choose && [ -n "$token" ] && [ -f "$slot/id" ] && [ ! -L "$slot/id" ] &&
      [ "$(cat "$slot/id")" = "$token" ]
}
# Accept up to eight private LAN or loopback CIDRs.
# Recheck on each start in case the router has moved to another network.
lan_range() {
    awk -v ip="$(nvram get lan_ipaddr)" -v mask="$(nvram get lan_netmask)" -v wanted="$1" '
    function number(s, a,i,x) {
        if(split(s,a,"[.]")!=4)exit 1
        for(i=1;i<=4;i++){
            if(a[i]!~/^(0|[1-9][0-9]*)$/ || a[i]+0>255)exit 1
            x=x*256+a[i]
        }
        return x
    }
    BEGIN {
        a=number(ip); m=number(mask)
        minbits=ip~/^10[.]/?8:ip~/^192[.]168[.]/?16:ip~/^172[.](1[6-9]|2[0-9]|3[01])[.]/?12:33
        for(bits=minbits;bits<=32;bits++)if(4294967296-2^(32-bits)==m)break
        if(bits>32)exit 1
        size=2^(32-bits); net=int(a/size)*size
        if(wanted!=""){
            count=split(wanted,list,",")
            if(count<1 || count>8 || wanted~/[^0-9.,\/]/)exit 1
            for(j=1;j<=count;j++) {
                if(split(list[j],b,"/")!=2 || b[2]!~/^[1-9][0-9]?$/ || b[2]+0>32)exit 1
                w=number(b[1]); subsize=2^(32-b[2])
                if(w%subsize!=0)exit 1
                if(int(w/16777216)==127 && b[2]+0>=8)continue
                if(b[2]+0<bits || w<net || w>=net+size)exit 1
            }
            print wanted
        } else printf "%d.%d.%d.%d/%d\n",int(net/16777216),int(net/65536)%256,int(net/256)%256,net%256,bits
    }'
}
save() {
    rwfs && [ ! -L "$r" ] && mkdir -p "$r" || return 1
    case "$1" in ''|*[!0-9a-f:]*) return 1;; esac
    newkey=${1%%:*}; rest=${1#*:}; newpath=${rest%%:*}; rest=${rest#*:}
    user=${rest%%:*}; rest=${rest#*:}; pw=${rest%%:*}; opts=${rest#*:}
    parse || return 1
    valid_hex "$user" && [ "${#user}" -le 48 ] || return 1
    echo "$(hexstr "$user")" | grep -Eq '^[A-Za-z0-9._-]+$' || return 1
    case "$pw" in
      '') ;;
      0) pass= ;;
      *) valid_hex "$pw" && [ "${#pw}" -ge 24 ] && [ "${#pw}" -le 96 ] || return 1
         pass=$pw ;;
    esac
    # 0 preserves the previous binding, even if its volume is currently absent.
    if [ "$newkey" = 0 ]; then
        bypass=
        if [ -n "$newpath" ]; then
            valid_hex "$newpath" && [ "${#newpath}" -le 318 ] || return 1
            bypass=$(lan_range "$(hexstr "$newpath")") || return 1
        fi
    else
        key=$newkey; path=$newpath
        choose && bind_folder || return 1
    fi
    persist_settings
}
persist_settings() {
    printf '%s %s %s %s %s %s\n' "${key:--}" "${path:--}" "$opts" "$user" "${pass:--}" "${token:--}${bypass:+ $bypass}" > "$r/settings.new" &&
        mv "$r/settings.new" "$r/settings"
}
bind_folder() {
    mkdir -p "$slot" || return 1
    if [ ! -e "$slot/id" ] && [ ! -L "$slot/id" ]; then
        cat /proc/sys/kernel/random/uuid > "$slot/id" || return 1
    fi
    [ -f "$slot/id" ] && [ ! -L "$slot/id" ] || return 1
    token=$(head -c 37 "$slot/id")
    echo "$token" | grep -Eq '^[0-9a-f-]{36}$' && [ "${#token}" = 36 ] || return 1
}
location_save() {
    rwfs && [ ! -L "$r" ] && mkdir -p "$r" || return 1
    op=${1%%:*}; rest=${1#*:}; disk=${rest%%:*}; desthex=${rest#*:}
    [ "$rest" != "$desthex" ] && resolve "$disk" || return 1
    case "$op" in
      d)
        [ -z "$desthex" ] || return 1
        if [ "$disk" != "$key" ]; then key=$disk; path=; token=; fi ;;
      f|c)
        [ "$disk" = "$key" ] || return 1
        path=$desthex
        case "$path" in 2e7061646176616e2d7271626974*) return 1;; esac
        if [ "$op" = c ]; then "$folder" mkdir "$drive" "$path" || return 1; fi
        choose && bind_folder || return 1 ;;
      *) return 1 ;;
    esac
    persist_settings
}
# Only query the rqbit process on its own local IPv4 listener.
owns_listener() {
    addr=$1
    inode=$(awk -v addr="$addr" '$4=="0A" && $2 ~ ("^" addr "$"){print $10;exit}' /proc/net/tcp)
    [ -n "$inode" ] || return 1
    ls -l "/proc/$pid/fd/" 2>/dev/null | awk -v n="socket:[$inode]" '$NF==n{ok=1} END{exit !ok}'
}
metrics() {
    lan=$(nvram get lan_ipaddr)
    addr=$(echo "$lan" | awk -F. 'NF==4 {for(i=1;i<=4;i++) if($i!~/^[0-9]+$/ || $i>255)exit 1; printf "%02X%02X%02X%02X",$4,$3,$2,$1}')
    [ -n "$addr" ] && owns_listener "$addr:$(printf '%04X' "$web")" || return 1
    if [ -n "$pass" ]; then pw=$(hexstr "$pass")
    else pw=$(cat "$s/secret" 2>/dev/null) || return 1; fi
    auth=$(printf '%s:%s' "$(hexstr "$user")" "$pw" | openssl base64 -A) || return 1
    set -- "http://$lan:$web/stats"
    if [ "$dht" = 1 ]; then set -- "$@" "http://$lan:$web/dht/stats"; fi
    printf 'Authorization: Basic %s\n' "$auth" |
      curl -q --noproxy '*' --interface if!lo -fs --max-time 2 --max-filesize 16384 -H @- -w '\n' "$@" 2>/dev/null |
      awk -F'"' '{for(i=2;i<NF;i+=2)if($i~/^(live_tcp|live_utp|routing_table_size|outstanding_requests|active_count|completed_count|seeding_count|down_bps|up_bps|uptime_seconds)$/){
        n=$(i+1);sub(/^:[ ]*/,"",n);sub(/[,}].*$/,"",n)
        if(n~/^[0-9]+$/)print $i "=" n
      }}'
}
error_note() {
    note "$*"
    printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" > "$s/last"
}
status() {
    echo "options=$opts"
    echo "user=$user"
    [ -z "$pass" ] || echo custom=1
    echo "drive=$key"
    [ -z "$token" ] || echo bound=1
    echo "folder=$path"
    echo "lan=$(nvram get lan_ipaddr)"
    echo "range=$(lan_range)"
    if [ -n "$bypass" ]; then
        if lan_range "$bypass" >/dev/null; then echo "bypass=$bypass"; else echo invalidnet=1; fi
    fi
    echo "result=$(cat "$s/result" 2>/dev/null)"
    rwfs && echo rwfs=1
    echo "restarts=$(cat "$s/restarts" 2>/dev/null || echo 0)"
    echo "last=$(cat "$s/last" 2>/dev/null)"
    if running; then
        echo running=1
        awk '/^VmRSS:/{print "rss="$2} /^VmHWM:/{print "peak="$2}' "/proc/$pid/status"
        parse && metrics
    fi
    [ ! -e "$s/run" ] || echo armed=1
    drives | while read -r m f; do printf 'volume=%s|%s|%s\n' "$(drive_key "$m")" "$f" "$m"; done
    ready && echo ready=1
    return 0
}
# Do not keep peer statistics, tracker URLs, credentials or torrent names in logs.
writer() {
    cd "$slot" || return 1
    for f in service.log service.old; do
        [ ! -L "$f" ] && { [ ! -e "$f" ] || [ -f "$f" ]; } || return 1
    done
    awk -v failure="$s/sync_error" -v limit="$((mb*1048576))" -v size="$(stat -c %s service.log 2>/dev/null)" '
    function emit(line) {
      if(size+length(line)+1>limit) {
        close("service.log")
        if(system("mv -f service.log service.old")!=0) exit 1
        size=0
      }
      print line >> "service.log"
      close("service.log")
      size+=length(line)+1
    }
    function event(line) {emit(strftime("%Y-%m-%d %H:%M:%S") " " line)}
    BEGIN {event("Starting rqbit")}
    {gsub(/\033\[[0-9;]*m/,"")}
    /^PADAVAN torrent [0-9]+ (added|download completed)$/ {event(substr($0,9));next}
    /received signal 15/ {event("Stop requested");next}
    tolower($0) ~ /password|authorization|passkey|https?:|magnet:|torrent name=|info_hash=|manage_peer|rqbit: \[[0-9]+\]|added torrent|will download/ {next}
    {
      sub(/^[0-9-]+T[0-9:.]+Z +/,"")
      if ($0~/could not shutdown in time|Fast Resume checkpoint failed|error flushing bitv|error writing to bitv|error fsyncing bitv/) { print 1 > failure; close(failure) }
      event(substr($0,1,512))
    }
    END {event("rqbit exited")
    }'
}
launch() {
    rwfs && ready || { note "Waiting for saved USB drive and RWFS"; return 1; }
    lan=$(nvram get lan_ipaddr)
    case "$lan" in ''|0.*|*[!0-9.]*) note "LAN address missing"; return 1;; esac
    for p in "$web" "$tcp"; do
        [ "$p" != "$tcp" ] || [ "$tcp_on" = 1 ] || continue
        if awk -v x="$(printf ':%04X' "$p")" '$4=="0A" && $2 ~ (x "$"){ok=1} END{exit !ok}' /proc/net/tcp; then
            note "TCP port $p in use"; return 1
        fi
    done
    for p in "$tcp" "$udp"; do
        if { [ "$p" = "$tcp" ] && [ "$utp" = 1 ]; } || { [ "$p" = "$udp" ] && [ "$dht" = 1 ]; }; then
            if awk -v x="$(printf ':%04X' "$p")" '$2 ~ (x "$"){ok=1} END{exit !ok}' /proc/net/udp; then
                note "UDP port $p in use"; return 1
            fi
        fi
    done
    export HOME="$slot" XDG_CONFIG_HOME="$slot/config" XDG_DATA_HOME="$slot/data" XDG_CACHE_HOME="$slot/cache" XDG_STATE_HOME="$slot/state" TMPDIR="$slot/tmp"
    for dir in "$XDG_CONFIG_HOME" "$XDG_DATA_HOME" "$XDG_CACHE_HOME" "$XDG_STATE_HOME" "$TMPDIR"; do
        [ ! -L "$dir" ] && mkdir -p "$dir" || return 1
    done
    unset RQBIT_LAN_BYPASS
    if [ -n "$bypass" ] && lan_range "$bypass" >/dev/null; then
        export RQBIT_LAN_BYPASS="$lan:$web,$bypass"
    fi
    export SSL_CERT_FILE=/etc_ro/ca-certificates.crt
    case "$level" in 0) loglevel=error;; 1) loglevel=warn;; 2) loglevel=info;; esac
    export RQBIT_LOG_LEVEL_CONSOLE="$loglevel"
    set -- --http-api-listen-addr "$lan:$web" --listen-port "$tcp" --peer-limit "$per" --global-peer-limit "$global" --worker-threads "$workers" --max-blocking-threads "$blocking" --concurrent-init-limit "$init"
    [ "$tcp_on" = 1 ] || set -- "$@" --disable-tcp-listen --disable-tcp-connect
    if [ "$utp" = 1 ]; then
        export RQBIT_UTP_RX_KIB="$rx" RQBIT_UTP_TX_KIB="$tx"
        set -- "$@" --experimental-enable-utp-listen
    fi
    if [ "$dht" = 1 ]; then
        set -- "$@" --dht-port "$udp"
        [ "$persist" = 1 ] || set -- "$@" --disable-dht-persistence
    else set -- "$@" --disable-dht; fi
    [ "$ipv4" = 0 ] || set -- "$@" --ipv4-only
    [ "$lsd" = 1 ] || set -- "$@" --disable-lsd
    [ "$upnp" = 1 ] || set -- "$@" --disable-upnp-port-forward
    [ "$pre" = 0 ] || set -- "$@" --preallocate
    [ "$downrate" = 0 ] || set -- "$@" --ratelimit-download "$((downrate*1024))"
    [ "$uprate" = 0 ] || set -- "$@" --ratelimit-upload "$((uprate*1024))"
    set -- "$@" server start
    if [ "$volatile" = 1 ]; then set -- "$@" --disable-persistence
    elif [ "$fast" = 1 ]; then set -- "$@" --fastresume; fi
    login=$(hexstr "$user")
    if [ -n "$pass" ]; then pw=$(hexstr "$pass")
    else
        pw=$(openssl rand -hex 12) && [ "${#pw}" = 24 ] || return 1
        echo "$pw" > "$s/secret" || return 1
    fi
    rm -f "$s/sync_error"
    pipe="$s/log.$$"
    rm -f "$pipe"
    mknod "$pipe" p || return 1
    writer 9>&- <"$pipe" &
    output=$!
    RQBIT_HTTP_BASIC_AUTH_USERPASS="$login:$pw" "$app" "$@" "$dest" >"$pipe" 2>&1 9>&- &
    child=$!
    echo "$child" > "$s/pid"
    note "Started on $lan:$web"
    return 0
}
armed() { [ "$(cat "$s/run" 2>/dev/null)" = "$gen" ] && [ ! -e "$s/shutdown" ]; }
supervise() {
    gen=$1
    count=0
    start=$(cut -d. -f1 /proc/uptime)
    while :; do
        lock
        armed || exit 0
        note "Launch failed"
        if ! launch; then
            error_note "$(cat "$s/result")"
            rm -f "$s/run" "$s/secret"; exit 1
        fi
        if [ "$count" -gt 0 ]; then
            total=$(cat "$s/restarts" 2>/dev/null || echo 0)
            echo "$((total+1))" > "$s/restarts"
        fi
        unlock
        wait "$child"; rc=$?
        wait "$output"
        rm -f "$pipe"
        lock
        armed || exit 0
        rm -f "$s/pid" "$s/secret"
        error_note "Unexpected exit ($rc)"
        now=$(cut -d. -f1 /proc/uptime)
        if [ "$((now-start))" -ge 600 ]; then count=0; start=$now; fi
        if [ "$watch" != 1 ] || [ "$count" -ge "$retries" ] || ! ready; then
            note "Exited ($rc). Automatic restart stopped."
            rm -f "$s/run"; exit 0
        fi
        count=$((count+1))
        note "Exited ($rc). Retry $count in $delay seconds."
        unlock
        sleep "$delay"
    done
}
begin() {
    [ ! -e "$s/run" ] && ! running && [ ! -e "$s/shutdown" ] || return 1
    rwfs && ready || { error_note "Select an available USB folder"; return 1; }
    gen=$(cat /proc/sys/kernel/random/uuid) && [ -n "$gen" ] || return 1
    echo "$gen" > "$s/run" || return 1
    rm -f "$s/manual"
    note "Starting"
    "$self" supervise "$gen" 9>&- </dev/null >/dev/null 2>&1 &
}
halt() {
    note "Stopping"
    rm -f "$s/run" "$s/secret"
    if running; then
        kill -TERM "$pid" || { if running; then error_note "Stop failed"; return 1; fi; }
        i=0
        while running; do
            [ "$i" -lt 12 ] || { error_note "Stop timed out"; return 1; }
            sleep 1; i=$((i+1))
        done
    fi
    rm -f "$s/pid"
    if [ -f "$s/sync_error" ]; then error_note "Stopped with Fast Resume error. Check log."; else note "Stopped"; fi
}
case "$1" in
    boot)
        (
            i=0
            while [ "$i" -lt 40 ]; do
                [ ! -e "$s/manual" ] && [ ! -e "$s/shutdown" ] && [ ! -e "$s/run" ] || exit
                if rwfs; then
                    load && parse && [ "$auto" = 1 ] || exit
                    if ready; then "$self" autostart; exit; fi
                fi
                sleep 2; i=$((i+2))
            done
        ) </dev/null >/dev/null 2>&1 &
        exit 0 ;;
    supervise) load && parse && supervise "$2"; exit $? ;;
    owns) running && owns_listener "[0-9A-F]+:$(printf '%04X' "$2")"; exit $? ;;
    status) load && status; exit ;;
    list) if [ "$2" = a800 ]; then exec /usr/bin/dual-rwfs.sh status; fi
        resolve "${2%%:*}" && "$folder" list "$drive" "${2#*:}"; exit ;;
    secret) if running && [ -f "$s/secret" ]; then cat "$s/secret"; fi; exit 0 ;;
    log)
        file=service.log
        [ "$2" != 1 ] || file=service.old
        if load && ready && [ -f "$slot/$file" ] && [ ! -L "$slot/$file" ]; then
            tail -c 32768 "$slot/$file" | awk '{gsub(/\033\[[0-9;]*m/,"");print}'
        fi
        exit 0 ;;
esac
lock
load || exit 1
case "$1" in
    folder)
        case "$2" in
            a801) exec /usr/bin/dual-rwfs.sh backup ;;
            a802) exec /usr/bin/dual-rwfs.sh restore ;;
            a803) exec /usr/bin/dual-rwfs.sh cleanup ;;
        esac
        # Reserved non-path operation on the write-only authenticated manager endpoint.
        if [ "$2" = "c1ea" ]; then
            [ ! -e "$s/run" ] && ! running && ready || exit 1
            rm -f "$slot/service.log" "$slot/service.old" || exit 1
            note "Logs cleared"; exit 0
        fi
        [ ! -e "$s/run" ] && ! running && location_save "$2" || exit 1
        case "$2" in d:*) note "Drive saved";; *) note "Folder saved";; esac ;;
    save)
        [ ! -e "$s/run" ] && ! running && save "$2" || exit 1
        note "Saved";;
    shutdown) touch "$s/shutdown"; halt ;;
    detach)
        if [ "$(drive_key "$2")" = "$key" ] || [ "$(drive_key "$(printf '%s' "$2" | sed 's/ /\\040/g')")" = "$key" ]; then halt; fi ;;
    autostart) parse && [ "$auto" = 1 ] && [ ! -e "$s/manual" ] && begin ;;
    start) parse && begin ;;
    stop|restart)
        touch "$s/manual"
        (halt && { [ "$1" = stop ] || { parse && begin; }; }) </dev/null >/dev/null 2>&1 & ;;
    *) exit 1 ;;
esac
