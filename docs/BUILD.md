# RC3 build

Use Ubuntu 24.04 with the packages listed in [.github/workflows/rc3.yml](../.github/workflows/rc3.yml). Run `bash rc3.sh standard` or `bash rc3.sh oc1100` from the project root without root privileges. The script checks out the pinned Padavan revision, verifies the toolchain and RC1 input, checks the extracted executable against binary.sha256 and builds a new firmware. See [application build](../BUILD-MIPS.md), [configurations](../release/) and [verified hashes](../release/SHA256SUMS). Build timestamps can change output hashes.
