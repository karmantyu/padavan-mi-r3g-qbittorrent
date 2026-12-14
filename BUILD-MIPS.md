# Build qBittorrent 5.3.1 for Padavan MI-R3G

This experimental build produces a stripped static MIPS32 little-endian executable with the English WebUI. It does not create a TRX or update a router. The patch embedded in [build-qbt-mi.sh](build-qbt-mi.sh) removes translation generation. GUI, Lua plugins, systemd and stack traces are disabled.

## Reference and scope

Two V4.2 builds under different paths on the same VM produced identical bytes. Both reused the host Qt tools and SDK. The standalone script recreates the host tools and relocates a fresh copy of the prebuilt SDK. Two clean builds from local source inputs on the same VM matched the reference. The standalone executable started on MI-R3G and listened on the test WebUI port. Cross-host reproducibility remains unverified.

Expected SHA-256 for the executable

```text
4d97e23473eb6e178623cc8733a3a86b26ce6ba1d1d7afea8db8f0cb946ff671
```

## Build

Target host is Ubuntu 24.04 x86-64. Use a user-owned directory with a simple path. Allow at least 6 GiB free as a starting estimate. The script runs two build jobs at a time. Review the script before running it. Qt is configured with the open-source option and automatic license confirmation.

```bash
sudo apt-get update
sudo apt-get install build-essential cmake ninja-build git python3 perl pkg-config ca-certificates curl file patch xz-utils bzip2 gzip tar binutils
bash build-qbt-mi.sh
```

To reuse local inputs, run `bash build-qbt-mi.sh --seed /path/to/qbt-native`. This mode reads matching tarballs and Git objects from the source directory. Missing inputs are downloaded over HTTPS. Both modes require network access unless every input is present. Compiled Qt libraries and the installed SDK from the seed directory are ignored.

The script checks hashes for Bootlin mips32el musl stable 2025.08-1, Boost 1.86.0, Qt Base 6.6.3, OpenSSL 3.5.10 and [zlib 1.3.1](https://zlib.net/fossils/). The [Git project’s zlib manifest](https://code.googlesource.com/git/+/HEAD/subprojects/zlib.wrap) records the zlib archive checksum. Git revisions pin libtorrent 2.1.3, try_signal and qBittorrent. The other archive hashes are from the reference VM.

## Check the result

Each invocation creates a separate qbt-clean-* directory. Inspect sources.sha256, commits.txt and private-build.log there. Keep logs private until local paths have been reviewed. On MATCH_V42, run `sha256sum -c SHA256SUMS` inside the verified directory. On mismatch, preserve the target directory for analysis. Never substitute the new hash into an existing firmware project until the new binary has passed router tests.

This reference covers the executable only. Firmware reproducibility, portability to other build hosts and router runtime behavior require separate tests.
