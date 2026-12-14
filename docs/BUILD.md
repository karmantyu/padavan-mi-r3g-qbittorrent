# Build and verification notes

[Overview](../README.md) · [Installation](INSTALL.md) · [Magyar telepítés](TELEPITES.md)

## Release candidate checksums

The MI-R3G partition limit is 20,971,520 bytes. The table covers these exact builds. Rebuilding can change timestamps and image hashes.

| Variant | Bytes | Free bytes | Clock |
| --- | ---: | ---: | --- |
| Standard | 19,875,352 | 1,096,168 | Bootloader setting |
| Experimental | 19,875,396 | 1,096,124 | 1100 MHz target, actual clock unverified |

```text
0aca9806c7c7b3bf2bd7b54dd85e0f9d3d6ea00dde3f3aa0cb7b5f77d6719fdf  MI-R3G-qBittorrent-5.3.1-oc1100-rc1.trx
cacc266c07887dbf1e91bf0144a3d377e5b03e84637e8bcd6de45a898044d672  MI-R3G-qBittorrent-5.3.1-standard-rc1.trx
caa3ada3b1fe57ca5ecd360660b3acda0c572d7d87bd2edddfbbb22cc0578cbf  oc1100-kernel.config
a912f30d470d3d54db1ccb864f46d54f65ea53eb89a668dcb057fcda2dd5381e  oc1100.config
c26bf43fed51186e82840ccca350e25a810215cdf0899aaa8de8568b7868f55e  standard-kernel.config
5e7afdde7b92dfbad9a6ad726d6e89958311196cf7cdccd76605ab34a6186c49  standard.config
```

With both TRX files and SHA256SUMS in one directory run `sha256sum -c SHA256SUMS`. For the four configuration files run `sha256sum -c CONFIG-SHA256SUMS` in release/. Compare the hashes with a trusted copy of these notes. The application executable matched across four builds on one VM. Full firmware reproducibility has not been established.

## Paired build results

The firmware profiles matched after normalizing the CPU switch. Both images contained the same qBittorrent executable and the same SquashFS path list. This does not imply byte-identical files. Keep each kernel.config with its own image.

The inventory includes OpenVPN, AmneziaWG, wg, charon, nfqws2, ss-local, ss-redir, redsocks2, Stubby, dnscrypt-proxy, Samba, Dropbear, iPerf3, NTFS-3G and UBIFS tools. Service operation and menu availability still need testing on each image.

## Build inputs

Use the source project containing both patches.

- [Padavan-NG source](https://github.com/andro0045/padavan-ng/tree/8c547f908e68a2c9cd82f705966b0abc06b86136) at commit `8c547f908e68a2c9cd82f705966b0abc06b86136`. Prepare its Padavan toolchain in `toolchain/out` and install upstream build prerequisites on Linux.
- The project root needs `UPSTREAM`, `MI-R3G.config`, `binary.sha256`, `build.sh`, `tests/check.sh` and `patches/native.patch`. The OC build also needs `patches/mi-r3g-1100.patch`.
- Use Bash, Git, GCC, GNU core utilities, Python 3, binutils, fakeroot and squashfs-tools. Install Node.js for the JavaScript syntax check.
- Supply a trusted static little-endian MIPS [qBittorrent](https://github.com/qbittorrent/qBittorrent) 5.3.1 executable. Recorded input size is 21,144,764 bytes. Its SHA-256 is `4d97e23473eb6e178623cc8733a3a86b26ce6ba1d1d7afea8db8f0cb946ff671`.

The application build used commit `f3cfbccd42dc07e7aa174b525f6d6dfd2d0595a0`, Bootlin mips32el musl stable 2025.08-1 with GCC 14.3.0, Qt 6.6.3 with static TLS and SQLite plugins, OpenSSL 3.5.10, libtorrent 2.1.3, Boost 1.86.0 and zlib 1.3.1. WebUI was enabled. GUI, Lua plugins and stacktrace were disabled. Static linking required libatomic after libcrypto. See [Build qBittorrent](../BUILD-MIPS.md) for the application recipe.

## Run from the project root

Replace both example paths. Use a separate, unprivileged build account.

```bash
repo=/path/to/padavan-ng
bin=/path/to/qbittorrent-nox-5.3.1-mips
bash tests/check.sh "$repo"
bash build.sh "$repo" "$bin"
```

The optional experimental command for the paired wrapper is `bash build.sh "$repo" "$bin" oc1100`. Verify that the wrapper handles the third argument before using it. The OC patch repurposes PLL900 for this board. Never enable PLL900 alone to reproduce this variant.

Each build uses a separate clone. Find the review directory in the output. The wrapper checks the image size, header and payload CRCs, appended SquashFS, selected files and kernel settings. Check the service inventory separately. A configured option or a packaged executable does not prove a working menu or service.

## Preparing the RC images

The review TRX from build.sh is an intermediate artifact. Use a trusted MI-R3G input from this recipe. Work as an unprivileged user in a private directory on Linux. Install Python 3.11+, binutils and XZ-enabled squashfs-tools. The RC packaging used [squashfs-tools](https://github.com/plougher/squashfs-tools/tree/3bd46f82c9163459bd78cbe6917e595ac2459a7d) with 256 KiB blocks. Substitute the actual input path.

```bash
python3 tools/clean-image.py /path/to/standard-review.trx MI-R3G-qBittorrent-5.3.1-standard-rc1.trx
python3 tools/clean-image.py /path/to/oc-review.trx MI-R3G-qBittorrent-5.3.1-oc1100-rc1.trx
```

The postprocessor masks build prefixes in metadata, clears four build-host RPATHs and repacks the filesystem. The kernel bytes are preserved. It recomputes both header checksums and compares a fresh extraction against the intended file contents, modes, paths, ownership and links. Normal router home paths are retained. The two distributions include lpd and u2ec. See [component and source notices](../NOTICES.md).

## Release checklist

- [x] Rebuild the static executable on the reference VM.
- [ ] Review component licenses, source distribution, notices and logo permissions before redistribution.
- [ ] Verify image identity, UBI tools, USB support and actual CPU clock on each target. Review file-list differences between variants.
- [ ] Test clean setup, a missing disk, delayed USB attachment, save path persistence and a controlled reboot.
- [ ] Test a copied Entware profile. Compare torrent count, file paths and resume state. Confirm only one client runs.
- [ ] Test port changes in both directions, a conflicting port, restart, password recovery and subnet exceptions on an isolated LAN.
- [ ] Review authentication and destructive storage operations. Check logs for unexpected recovery after clean shutdown.
- [x] Record separate hashes and offline checks. The OC variant remains experimental.
