# MI-R3G · Padavan cb4e232 + qBittorrent 5.3.1 · v1.0.0-rc.4

Padavan 3.4.4.0-106 from [cb4e2323a](https://github.com/andro0045/padavan-ng/tree/cb4e2323a50cdffd55db78d872bec49142e60dfb). The maintainer installed both images and reported normal operation. Individual services have not all been tested.

For the original **Xiaomi MI-R3G NAND** with a matching Padavan layout. Excludes v2 and SPI variants.
- **Standard** uses the bootloader clock. Size 19,901,208 bytes.
- **Experimental OC** targets 1100 MHz. Size 19,900,920 bytes. Actual clock unverified. Overclocking can cause instability or prevent boot.
- Both include native qBittorrent 5.3.1. Stop the service and select a folder under USB Application → Common Setting → Browse folders. Save displays the full destination. Open navigates into a subfolder.
- Both kernels and firmware images were rebuilt from source. The static client matches the verified RC1 executable.

Upgrade only a matching Padavan installation. Back up settings, internal storage and user data, keep a recovery image available and use wired LAN. Verify the selected TRX before flashing.

[Magyar telepítés](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/blob/v1.0.0-rc.4/docs/TELEPITES.md) · [Sources and notices](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/blob/v1.0.0-rc.4/NOTICES.md) · [Build guide](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/blob/v1.0.0-rc.4/docs/BUILD.md)

## RC4 on 256 MiB routers

- New profiles use a 4 MiB disk queue, two simultaneous downloads and up to 100 peer connections. Existing native profiles retain their memory settings. Stop qBittorrent in **USB Application → Common Setting** to apply a preset. Entware import offers a separate checkbox.
- The watchdog checks every 30 seconds. After an unexpected exit it waits for memory and writable storage and retries after 60, 180 and 600 seconds, with at most three attempts in 30 minutes. Use the Padavan **Stop** button to suspend recovery.
- Diagnostics show memory, restarts and the last unexpected exit. The native log viewer filters common secrets. Review logs before sharing. Previous session output is volatile. Old Entware logs stay with the original profile.

The maintainer reports successful initial operation. Long-term stability under memory pressure is still being evaluated.

[Verified build and configurations](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/actions/runs/51958593207)

## SHA-256

```text
d9b4eefbd3fa248b0da4ae408c217a0234539db3dd5b9d6d1fc353f47768a4b4  MI-R3G-qBittorrent-5.3.1-oc1100-rc4.trx
38cbbb1c693fcb1b503ee947051ac1fe3e948a00d040e4023602ef873603661f  MI-R3G-qBittorrent-5.3.1-standard-rc4.trx
```
