# Padavan with native qBittorrent for Xiaomi Mi Router 3G

[Magyar telepítési útmutató](docs/TELEPITES.md) · [Installation and migration](docs/INSTALL.md) · [Build and verification](docs/BUILD.md)

Run qBittorrent-nox 5.3.1 directly from the firmware. Manage it in **USB Application → Common Setting** and open the full qBittorrent WebUI to manage torrents. New installations can run without Entware.

> **Hardware:** Original Xiaomi **MI-R3G** with NAND and the matching Padavan partition layout only. Excludes MI-R3G v2, SPI variants and other routers. Release candidates for review. This community project is independent of Xiaomi, Padavan and qBittorrent.

## [v1.0.0-rc.1](release/NOTES.md)

[Component licenses and sources](NOTICES.md) · [SHA-256](release/SHA256SUMS) · [Build profiles](release/)

Both variants include LPRng for print jobs and u2ec for compatible USB clients. These are separate services. Check printer compatibility before enabling either service.

## Choose a build

| Variant | CPU setting | Evidence as of 14 December 2026 |
| --- | --- | --- |
| Standard | Bootloader setting | Image built and passed packaging checks. Router test pending. |
| Experimental OC | Targets 1100 MHz | Built with the Standard service profile. Router test pending. |

Both builds passed the packaging checks. Their SquashFS path lists match. See the [paired checksums](docs/BUILD.md) for individual file hashes.

Start with **Standard**. The earlier 1100 MHz port-sync build worked on a development router with a different service profile. Its results do not validate either image above. Overclocking can cause instability or prevent startup.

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
