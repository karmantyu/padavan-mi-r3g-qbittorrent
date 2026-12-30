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
    return text
