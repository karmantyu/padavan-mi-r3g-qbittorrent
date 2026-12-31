# MI-R3G Dual v1.0.0

Use only the two Dual v1.0.0 artifacts of the packaging workflow. The first stage emits intermediate qBittorrent-only images with a partial HTTP handler. Never flash those intermediates.

1. The kernel workflow builds both clock variants with the original RC4 configuration, changing the SquashFS fragment count to three. It extends the existing local administrator POST handler and reuses the verified RC7 rqbit CLI with embedded WebUI in stage two.
2. The packaging workflow consumes the pinned run's artifacts, verifies checksums, runs QEMU service tests with the MI-R3G BusyBox shell and isolated mounts and exercises the panel with the firmware's jQuery and simulated HTTP responses. The XZ encoder adapter runs only on the build host. The rebuilt kernel is retained. The final image uses 1 MiB SquashFS blocks. The build compares all unpacked entries and enforces the 20 MiB limit, uImage CRCs and original qBittorrent binary.
3. To repeat from new inputs, run stage one first and update the run ID for stage two. Both workflows use dedicated test branches. Release publication is separate.

Only for the original NAND MI-R3G. Back up your settings and RWFS profile. Keep a known good recovery image. Prefer Standard for the first boot. No on-device boot or concurrent load test is implied.

Use USB Application → Common Setting. Keep qBittorrent stopped for the first rqbit test. Use a separate download directory on a trusted private writable USB volume. Never let other users modify the hidden .padavan-rqbit directory via root shares. A folder change selects a different session and log directory. The AC57U USB test database is not imported automatically. Avoid sharing download files between clients.

Save settings while stopped. Autostart defaults off. Watchdog retries after process exit, at most three times in a ten-minute window by default. Manual stop disarms it. Use Refresh to update status. Fast Resume is experimental and may still recheck data. Preallocation and UPnP forwarding default off. LAN web access uses HTTP Basic authentication on 3030, user admin with a fresh temporary password per start. A custom password is reversible in the local RWFS settings file. Use a trusted LAN only. Never expose the WebUI to the Internet. Default peer TCP 4240, DHT UDP 23378. The UI shows the last 32 KiB of the current service log.

## RC2 updates

The client workflow builds the patched CLI. Packaging uses the exact same Standard and OC kernels and base images as Dual RC1 (run 52616492836). The Apply handler waits for rqbit save confirmation before allowing Padavan to submit. Stopped clients can save settings to RWFS without USB. This keeps the previous volume binding, including when a drive is offline. The original 24-field settings load with TCP on, experimental uTP off, and 256 KiB RX and maximum TX per stream (initial TX 32 KiB). Choose 64, 128, 256, 512 or 1024 KiB per direction. The shared uTP socket requests at most 1 MiB from the OS. Use distinct UDP ports for peer traffic and DHT whenever both are enabled. Stop before changing settings, then start again. The new manager reads RC1 settings. Back up the entire RC1 settings file before upgrading as older launchers cannot parse the extended format.

## RC3 shared drive and folder selection

The two panels share storage3.js, the original qBittorrent drive enumeration and resolution in drive-lib.sh, and qbt-folder for directory operations. Profiles and mount selections stay separate. Save drive, then Browse folders. Save a highlighted folder directly, or use Open for deeper navigation. A new drive needs explicit folder selection to start rqbit. The bottom Apply button saves general rqbit settings. Changing drives and refreshing the folder browser preserve unsaved form edits. The regression test exercises BusyBox awk with literal /media/Transcend and /media/RQTEST paths before simulating writable test directories. Kernels and both client executables match Dual RC2.

## Dual RC4 interface

Both clients have highlighted headers. Apply saves rqbit options. The receive and send buffer selectors appear only while stopped with uTP selected. Hiding them preserves both values. Errors remain visible under Diagnostics.

## Dual RC5 status and warnings

Refresh in the rqbit Service row updates current process RSS and peak RSS, live TCP and uTP peer connections, IPv4 DHT routing-table nodes and outstanding requests. DHT uses datagrams. Node counts are not connection counts. A dash means no sample. The router queries the verified local listener on demand, passing authentication on stdin. Restart attempts that launched another process and the most recent service error are kept in RAM until router reboot. Manual starts and stops do not increment the count.

Conflicts between the clients use the known saved WebUI and peer ports. qBittorrent's configured peer port is checked conservatively for both protocols. Random ports or changes inside the separate client UI may require refreshing the page. Confirm to save anyway, or cancel to edit. Concurrent use of the same socket may prevent startup. If running qBittorrent is asked to use an active rqbit listener, the requested WebUI port is deferred until next start. Unrelated listeners and invalid internal rqbit combinations remain protected. Entware migration is collapsed by default.

## Dual RC6

The client workflow adds a local IPv4 subnet exception to rqbit 9.1.0 and adds anonymous torrent events. Basic authentication remains active by default. When stopped, choose Bypass login for LAN subnet, check the proposed subnet or narrow it to a trusted device (/32), confirm and save. This grants full API access to matching clients. Use the exact numeric LAN URL from Open WebUI. Do not expose it through port forwarding or a reverse proxy. The controller checks that the subnet belongs to the current private LAN at save and startup, and falls back to authentication if it is no longer valid. The API checks the actual socket peer, numeric Host and browser origin. Disable the exception and save before downgrading, or restore a matching backup.

Show temporary password is enabled only during a running temporary session. Start offers to save pending settings. When both clients run, use different ports. Service events and anonymous torrent IDs are recorded independently of the general log level. Refresh the viewer with View log. Existing USB sessions stay in their original directories.

## Dual RC7

Both panels validate comma-separated IPv4 CIDR entries. rqbit accepts up to eight networks within the router's private LAN or loopback. The listener remains LAN-only. Use the numeric router address. Save before starting. Basic authentication remains the default. Disable the exception before downgrade.

Manual stop waits for a final Fast Resume bitmap checkpoint with fsync for each loaded disk-backed bitmap. A shutdown timeout, failed write or device removal can still require rechecking. The UI waits for the stop result. New rqbit log lines use router time. Clear logs while stopped deletes only the selected session's current and rotated service logs.

Active page refresh is every ten seconds. The current log follows new entries, while the previous log stays static. Active includes live seeds. Completed includes finished paused entries. Seeding counts completed live torrents even when idle. qBittorrent uptime uses process start time. Its supplemental metrics need a reachable HTTP WebUI with loopback explicitly whitelisted and a torrent list within 512 KiB. No credentials are sent. rqbit uses authenticated session counters.

## RC8
Padavan 107. Administration > Settings reports RWFS and profile usage. Stop both clients before changes. Local backup replaces one copy in /mnt/opt/.dual-backup, including credentials. Copy it privately off device before formatting. USB session files and downloads are excluded. Restore replaces only profiles present in the copy. Never delete .dual-stage or .dual-previous without inspecting interrupted operations. Entware removal deletes the listed directories including any personal files. Disable Optware and unmount /opt first. Shutdown attempts a normal RWFS unmount when idle.

## RC8.1
Use native Padavan section headers. Show sub-MiB profiles in KiB and separate available and reserved space. Same RC8 base images and client binaries.

## Stable v1.0.0
Stop the relevant service before editing its settings. Status, logs and service controls remain available while running. Administration → Settings → Internal storage shows the time of the last successful refresh. The OC1100 image is optional and may be unstable. The standard image is recommended.
