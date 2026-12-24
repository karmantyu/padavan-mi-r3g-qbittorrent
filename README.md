# MI-R3G · Padavan cb4e232 + qBittorrent 5.3.1 · v1.0.0-rc.3

Padavan 3.4.4.0-106 from [cb4e2323a](https://github.com/andro0045/padavan-ng/tree/cb4e2323a50cdffd55db78d872bec49142e60dfb). The maintainer installed both images and reported normal operation. Individual services have not all been tested.

For the original **Xiaomi MI-R3G NAND** with a matching Padavan layout. Excludes v2 and SPI variants.
- **Standard** uses the bootloader clock. Size 19,897,648 bytes.
- **Experimental OC** targets 1100 MHz. Size 19,897,748 bytes. Actual clock unverified. Overclocking can cause instability or prevent boot.
- Both include native qBittorrent 5.3.1. Stop the service and select a folder under USB Application → Common Setting → Browse folders. Save displays the full destination. Open navigates into a subfolder.
- Both kernels and firmware images were rebuilt from source. The static client matches the verified RC1 executable.

Upgrade only a matching Padavan installation. Back up settings, internal storage and user data, keep a recovery image available and use wired LAN. Verify the selected TRX before flashing.

[Magyar telepítés](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/blob/v1.0.0-rc.3/docs/TELEPITES.md) · [Sources and notices](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/blob/v1.0.0-rc.3/NOTICES.md) · [Build guide](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/blob/v1.0.0-rc.3/docs/BUILD.md)

## SHA-256

```text
db6cdcc0aa61994084fbe751542fe2d8ef7c656f69621c9a9d74612c272eb1a3  MI-R3G-qBittorrent-5.3.1-oc1100-rc3.trx
e62f955fb296d8867840633db3c90146e412d286e76df474f0ef79cf6cb9d935  MI-R3G-qBittorrent-5.3.1-standard-rc3.trx
```

[Release assets](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/tag/v1.0.0-rc.3)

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

## Project status

The [build notes](docs/BUILD.md) describe the pinned upstream tree, [qBittorrent build recipe](BUILD-MIPS.md) and remaining release checks. Keep backups, logs, credentials and torrent metadata out of public issues. Report the exact image hash, hardware revision, filesystem, steps to reproduce and redacted error message.
