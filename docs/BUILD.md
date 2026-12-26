# RC4 build

Use Ubuntu 24.04 with the packages listed in [.github/workflows/rc4.yml](../.github/workflows/rc4.yml). Run `bash rc4.sh standard` or `bash rc4.sh oc1100` from the project root without root privileges. The script checks out the pinned Padavan revision, verifies the toolchain and RC1 input, checks the extracted executable against binary.sha256 and builds a new firmware. See [application build](../BUILD-MIPS.md), [configurations](../release/) and [verified hashes](../release/SHA256SUMS). Build timestamps can change output hashes.

## GitHub Actions

[RC4 build](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/actions/runs/51958593207) used commit `934d28af54310c266075e032934e5455c8c2b59f`. The [Standard job](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/actions/runs/51958593207/job/160646445639) and [OC job](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/actions/runs/51958593207/job/160646445396) produced the released images. Both use a newly compiled kernel and userspace with the same verified qBittorrent 5.3.1 executable. The reference to RC1 in the build script identifies the binary input.

## Local build

Run from the repository root as an unprivileged user with the dependencies listed in the workflow.

```bash
bash rc4.sh standard
bash rc4.sh oc1100
(cd dist && sha256sum -c standard-SHA256SUMS && sha256sum -c oc1100-SHA256SUMS)
```

Start with an empty dist directory. The scripts keep the build trees in your home directory. The OC patch uses the PLL900 configuration switch to select the modified 1100 MHz target. The configured frequency still requires measurement on the device.
