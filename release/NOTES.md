# Padavan for Xiaomi MI-R3G · Native qBittorrent 5.3.1 · v1.0.0-rc.1

**Pre-release for the original NAND Xiaomi Mi Router 3G running compatible Padavan.** Excludes MI-R3G v2, SPI models and stock Xiaomi firmware upgrades. Both images passed offline checks. Neither exact release candidate has a confirmed hardware boot test.

[Installation and migration](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/blob/main/docs/INSTALL.md) · [Magyar telepítés](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/blob/main/docs/TELEPITES.md) · [Checksums and build instructions](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/blob/main/docs/BUILD.md)

## Choose one image

| Image | CPU setting | Size in bytes |
| --- | --- | ---: |
| Standard | Bootloader setting, recommended for first use | 19,875,352 |
| Experimental | Targets 1100 MHz, actual frequency unverified | 19,875,396 |

Overclocking may cause instability or prevent boot. Keep a working firmware image and a recovery method available offline. Back up NVRAM, internal storage, RWFS profiles and USB data separately. Verify the SHA-256 of your selected image before upgrading over wired LAN.

## What is included

- Run qBittorrent without Entware. Manage startup, the download drive, folder and WebUI port under **USB Application → Common Setting**.
- Store the client profile on UBIFS and downloads on USB. Automatic startup waits for both.
- Import an existing Entware profile before starting a new one. Check paths, torrent count and access settings before removing the old package.
- Keep password protection enabled on shared networks. Subnet exceptions allow every matching client to use the WebUI without signing in.

## Packaging and sources

LPRng and USB-over-Ethernet printing are both included. These images remove personal build paths and four host-only library search paths. Kernel and application bytes were preserved during repacking. Hardware testing of the repacked images is pending.

[Component notices and source links](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/blob/main/NOTICES.md) · [Build configurations](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/tree/main/release)

## SHA-256

```text
cacc266c07887dbf1e91bf0144a3d377e5b03e84637e8bcd6de45a898044d672  MI-R3G-qBittorrent-5.3.1-standard-rc1.trx
0aca9806c7c7b3bf2bd7b54dd85e0f9d3d6ea00dde3f3aa0cb7b5f77d6719fdf  MI-R3G-qBittorrent-5.3.1-oc1100-rc1.trx
```

These hashes apply only to the two images listed here. Both contain the same qBittorrent executable. The full firmware images are not claimed to be reproducible.
