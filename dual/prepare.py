"""Run in the pinned Padavan tree after the RC4 patch."""
from pathlib import Path
def edit(path, old, new):
    p=Path('trunk')/path
    s=p.read_bytes()
    assert s.count(old.encode())==1,path
    p.write_bytes(s.replace(old.encode(),new.encode()))
line='cp -fL "$kernel_cf" "$kernel_tf"'
edit('build_firmware.sh',line,line+'''
sed -i '/^CONFIG_SQUASHFS_FRAGMENT_CACHE_SIZE=/d' "$kernel_tf"
echo 'CONFIG_SQUASHFS_FRAGMENT_CACHE_SIZE=3' >> "$kernel_tf"''')
# Same local-admin POST, size and custom header checks as qBittorrent.
needle='if (!strcmp(action, "list")) {'
edit('user/httpd/web_ex.c',needle,'''if (!strncmp(action, "rq_", 3)) {
        const char *which = action + 3;
        char rqcmd[720];
        if (strlen(value) > 633 || strspn(value, "0123456789abcdef:") != strlen(value))
            return;
        if (!strcmp(which,"status") || !strcmp(which,"secret") ||
            !strcmp(which,"log") || !strcmp(which,"list")) {
            snprintf(rqcmd, sizeof(rqcmd), "/usr/bin/rq-manager.sh %s %s", which, value);
            fp = popen(rqcmd, "r");
            if (fp) {
                while (fgets(line, sizeof(line), fp))
                    fputs(line, stream);
                pclose(fp);
            }
            return;
        }
        if (!strcmp(which,"save") || !strcmp(which,"folder") ||
            !strcmp(which,"start") || !strcmp(which,"stop") || !strcmp(which,"restart"))
            fputs(eval("/usr/bin/rq-manager.sh", which, value) == 0 ? "accepted" : "failed", stream);
        return;
    }
    '''+needle)
