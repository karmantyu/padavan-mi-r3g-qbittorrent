# Xiaomi MI-R3G with native qBittorrent 5.3.1

[v1.0.0-rc.4 · Pre-release](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/tag/v1.0.0-rc.4) · [Magyar telepítés](docs/TELEPITES.md) · [Installation](docs/INSTALL.md) · [Build guide](docs/BUILD.md) · [Sources and notices](NOTICES.md)

**Padavan 3.4.4.0-106** · [cb4e2323a](https://github.com/andro0045/padavan-ng/tree/cb4e2323a50cdffd55db78d872bec49142e60dfb) · OpenSSL 3.5.10

For the original **MI-R3G NAND** with a compatible Padavan layout. Excludes v2 and SPI variants. Start with Standard.

| Variant | Firmware | Bytes |
|---|---|---:|
| Standard · bootloader clock | [MI-R3G-qBittorrent-5.3.1-standard-rc4.trx](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/download/v1.0.0-rc.4/MI-R3G-qBittorrent-5.3.1-standard-rc4.trx) | 19,901,208 |
| Experimental · 1100 MHz target | [MI-R3G-qBittorrent-5.3.1-oc1100-rc4.trx](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/download/v1.0.0-rc.4/MI-R3G-qBittorrent-5.3.1-oc1100-rc4.trx) | 19,900,920 |

The OC image targets 1100 MHz. Actual frequency is unverified. Overclocking can cause instability or prevent startup.

The maintainer installed both images and reported normal operation. Individual services have not all been tested. Verify the selected file against [SHA256SUMS](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/download/v1.0.0-rc.4/SHA256SUMS) before flashing. Back up settings, internal storage and user data, and keep a recovery image available.

[Release notes](release/NOTES.md) · [MI-R3G-notices-and-configs.zip](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/download/v1.0.0-rc.4/MI-R3G-notices-and-configs.zip)

## Save a download folder

Stop qBittorrent in **USB Application → Common Setting**. Save the drive, choose **Browse folders**, select a folder and check the full path on **Save**. Choose **Open** to browse deeper or **Current folder** to save the directory being viewed. Start the service again.

## What the integration does

- Starts, stops and restarts the native client. Optional automatic startup waits for internal storage and the selected USB drive.
- Stores the client profile on internal UBIFS and downloads on USB. Choose or create a folder from Padavan.
- Tracks WebUI port changes made in qBittorrent and refreshes the **Open WebUI** link. The initial port is **9081**.
- Supports temporary passwords, access recovery and optional subnet exceptions.
- Can copy an existing Entware profile and torrent state. Uninstalling the old package is a separate action.

## First use

1. Read the [upgrade and backup instructions](docs/INSTALL.md). These instructions assume a compatible Padavan installation.
2. Save the USB drive and folder. If migrating, import **before** starting an empty native profile.
3. Check the WebUI, paths and login policy. Enable automatic startup and verify one reboot before removing anything.

## RC4 on 256 MiB routers

- New profiles use a 4 MiB disk queue, two simultaneous downloads and up to 100 peer connections. Existing native profiles retain their memory settings. Stop qBittorrent in **USB Application → Common Setting** to apply a preset. Entware import offers a separate checkbox.
- The watchdog checks every 30 seconds. After an unexpected exit it waits for memory and writable storage and retries after 60, 180 and 600 seconds, with at most three attempts in 30 minutes. Use the Padavan **Stop** button to suspend recovery.
- Diagnostics show memory, restarts and the last unexpected exit. The native log viewer filters common secrets. Review logs before sharing. Previous session output is volatile. Old Entware logs stay with the original profile.

The maintainer reports successful initial operation. Long-term stability under memory pressure is still being evaluated.
