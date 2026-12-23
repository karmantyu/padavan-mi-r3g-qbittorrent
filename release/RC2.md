# Xiaomi MI-R3G • Padavan with qBittorrent 5.3.1 • v1.0.0-rc.2

Release candidate for the original NAND MI-R3G with a compatible Padavan layout. Excludes v2 and SPI models. Neither image has been boot-tested on hardware. Back up settings, RWFS and USB data and keep a recovery image before testing.

## Folder selection

Stop the service and choose **Browse folders**. Select a directory and verify the full path on **Save**. **Open** navigates into a directory. **Current folder** selects the directory being viewed. Refresh the browser cache after upgrading.

## Images and verification

- Standard uses the bootloader clock (19,875,564 bytes).
- Experimental OC targets 1100 MHz (19,875,608 bytes). Actual clock is unverified. Overclocking can cause instability or prevent boot.

These are repacks of the corresponding [RC1 images](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/tag/v1.0.0-rc.1) with the two web files from [f37fe94](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/commit/f37fe943bb878f745a2ccf22dc3f70d3753578b3). The Padavan revision remains 8c547f9. Later upstream changes are excluded. Both original image hashes were verified. The kernel and executables are unchanged. Offline checks covered header and payload CRCs, partition size, SquashFS inventory, permissions and links. Four simulated folder selections passed with the packaged JavaScript and jQuery.

[Installation](../docs/INSTALL.md) · [Magyar telepítés](../docs/TELEPITES.md) · [Base component notices](../NOTICES.md)

## SHA-256

```text
047be7b78ef74e180e00684d1e12a66dc1a004df8696cee9ffb1dac35c7bc12b  MI-R3G-qBittorrent-5.3.1-oc1100-rc2.trx
0eaecdb3fcbe00c9813f0244ff45d733e60162cdc341c144d3a31bf8b2d39cf1  MI-R3G-qBittorrent-5.3.1-standard-rc2.trx
```
