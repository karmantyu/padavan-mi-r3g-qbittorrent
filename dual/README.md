# MI-R3G Dual RC1 – experimental build

Use only the two Dual RC1 artifacts of the packaging workflow. The first stage emits intermediate qBittorrent-only images with a partial HTTP handler. Never flash those intermediates.

1. The kernel workflow builds both clock variants with the original RC4 configuration, changing the SquashFS fragment count to three. It extends the existing local administrator POST handler and builds the rqbit CLI with embedded WebUI in parallel.
2. The packaging workflow consumes the pinned run's artifacts, verifies checksums, runs QEMU service tests with the MI-R3G BusyBox shell and isolated mounts and exercises the panel with the firmware's jQuery and simulated HTTP responses. The XZ encoder adapter runs only on the build host. The rebuilt kernel is retained. The final image uses 1 MiB SquashFS blocks. The build compares all unpacked entries and enforces the 20 MiB limit, uImage CRCs and original qBittorrent binary.
3. To repeat from new inputs, run stage one first and update the run ID for stage two. Both workflows use dedicated test branches. No release is published.

This is a hardware test candidate for the original MI-R3G. Back up your settings and RWFS profile. Keep a known good recovery image. Prefer Standard for the first boot. No on-device boot or concurrent load test is implied.

Use USB Application → Common Setting. Keep qBittorrent stopped for the first rqbit test. Use a separate download directory on a trusted private writable USB volume. Never let other users modify the hidden .padavan-rqbit directory via root shares. A folder change selects a different session and log directory. The AC57U USB test database is not imported automatically. Avoid sharing download files between clients.

Save settings while stopped. Autostart defaults off. Watchdog retries after process exit, at most three times in a ten-minute window by default. Manual stop disarms it. Use Refresh to update status. Fast Resume is experimental and may still recheck data. Preallocation and UPnP forwarding default off. LAN web access uses HTTP Basic authentication on 3030, user admin with a fresh temporary password per start. A custom password is reversible in the local RWFS settings file. Use a trusted LAN only. Never expose the WebUI to the Internet. Default peer TCP 4240, DHT UDP 23378. The UI shows the last 32 KiB of the current service log.
