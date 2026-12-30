drives() {
    awk 'index($1, "/dev/sd") == 1 && substr($1, 8) ~ /^[a-z]+[0-9]*$/ &&
         index($2, "/media/") == 1 && length($2) > 7 && !index(substr($2, 8), "/") &&
         index("," $4 ",", ",rw,") {print $2, $3}' /proc/mounts
}
usb() { drives | awk '{if ($1==ENVIRON["QB_MOUNT"]) ok=1} END{exit !ok}'; }
drive_key() { printf '%s' "$1" | md5sum | cut -d' ' -f1; }
resolve_drive() {
    drives | while read -r mp fs; do
        if [ "$(drive_key "$mp")" = "$1" ]; then printf '%s\n' "$mp"; break; fi
    done
}
