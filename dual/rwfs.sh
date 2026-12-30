#!/bin/sh
# Called only by the authenticated local rqbit manager.
umask 077
set -f
base=/mnt/opt
qb=/tmp/padavan-qbt-native
rq=/tmp/padavan-rqbit
profiles="qbittorrent-native rqbit-native"
legacy="bin etc home lib libexec root sbin share tmp usr var"
mounted() {
    awk '$1~/^ubi[0-9]+:user$/ && $2=="/mnt/opt" && $3=="ubifs" && $4~/^rw,/ {ok=1}
         $2=="/opt" || index($2,"/mnt/opt/")==1 || index($2,"/opt/")==1 {busy=1}
         END{exit !ok || busy}' /proc/mounts
}
idle() {
    [ ! -e "$qb/armed" ] && [ ! -e "$rq/run" ] &&
    ! pidof qbittorrent-nox >/dev/null && ! pidof rqbit >/dev/null
}
exists() { [ -e "$1" ] || [ -L "$1" ]; }
entware() {
    [ ! -L bin ] && [ ! -L etc ] && [ -f etc/entware_release ] && [ -f bin/opkg ]
}
size() {
    [ -d "$1" ] && [ ! -L "$1" ] || { echo 0; return; }
    du -sk "$1" | awk 'NR==1{print $1}'
}
clean_tree() {
    [ -d "$1" ] && [ ! -L "$1" ] || return 1
    bad=$(find "$1" ! -type d ! -type f) && [ -z "$bad" ]
}
free_k() { df -k "$base" | awk 'END{print $(NF-2)}'; }
backup=.dual-backup
new=.dual-stage
old=.dual-previous
cd "$base" || exit 1
if [ "$1" = status ]; then
    awk '$2=="/mnt/opt"&&$3=="ubifs"{ok=1} END{exit !ok}' /proc/mounts || { echo offline=1; exit; }
    df -k "$base" | awk 'END{print "total="$(NF-4);print "used="$(NF-3);print "free="$(NF-2)}'
    for dir in $profiles $backup; do echo "$dir=$(size "$dir")"; done
    if entware; then
        echo legacy=1
        for dir in $legacy; do if exists "$dir"; then echo "item=$dir"; fi; done
    fi
    if [ -f "$backup/.ready" ]; then echo snapshot=1; fi
    if exists "$new" || exists "$old"; then echo interrupted=1; fi
    if mounted && idle && [ ! -d "$qb/busy" ]; then echo ready=1; fi
    exit 0
fi
# rq-manager holds its own service lock. Block concurrent qBittorrent changes.
mounted && idle && mkdir -p "$qb" && mkdir "$qb/busy" || exit 1
trap 'rmdir "$qb/busy"' EXIT
mounted && idle && ! exists "$new" && ! exists "$old" || exit 1
case "$1" in
    cleanup)
        entware || exit 1
        for dir in $legacy; do [ ! -L "$dir" ] || exit 1; done
        for dir in bin home lib libexec root sbin share tmp usr var etc; do
            rm -rf "$dir" || exit 1
        done ;;
    backup|restore)
        if exists "$backup"; then clean_tree "$backup" && [ -f "$backup/.ready" ] || exit 1; fi
        from=.
        if [ "$1" = restore ]; then
            clean_tree "$backup" && [ -f "$backup/.ready" ] || exit 1
            from=$backup
        fi
        need=4096
        found=0
        for dir in $profiles; do
            if exists "$from/$dir"; then
                clean_tree "$from/$dir" || exit 1
                need=$((need+$(size "$from/$dir")))
                found=1
            fi
        done
        [ "$found" = 1 ] && [ "$(free_k)" -gt "$need" ] && mkdir "$new" || exit 1
        for dir in $profiles; do
            if [ -d "$from/$dir" ]; then
                cp -a "$from/$dir" "$new/" || { rm -rf "$new"; exit 1; }
            fi
        done
        touch "$new/.ready" || exit 1
        sync
        if [ "$1" = backup ]; then
            if exists "$backup"; then mv "$backup" "$old" || exit 1; fi
            mv "$new" "$backup" || { if exists "$old"; then mv "$old" "$backup"; fi; exit 1; }
        else
            mkdir "$old" || exit 1
            for dir in $profiles; do
                [ -d "$new/$dir" ] || continue
                if exists "$dir"; then mv "$dir" "$old/$dir" || exit 1; fi
                mv "$new/$dir" "$dir" || { if exists "$old/$dir"; then mv "$old/$dir" "$dir"; fi; exit 1; }
            done
            rm -rf "$new"
        fi
        sync
        rm -rf "$old" || exit 1 ;;
    *) exit 1 ;;
esac
sync
