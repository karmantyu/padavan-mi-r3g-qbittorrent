# MI-R3G Dual v1.0.0 · Build / Fordítás

[Stable source](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/tree/dual-v1.0.0) · [Release](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/tag/dual-v1.0.0)

1. [Padavan 107 base](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/actions/runs/52838410969) · [workflow](../.github/workflows/mi-rc8-base.yml) · [rc8.sh](../rc8.sh). Build Standard and OC1100 with the pinned UPSTREAM commit and uClibc-ng 1.0.61 toolchain. These intermediate images are incomplete. Do not flash them.
2. [rqbit MIPS CLI](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/actions/runs/52800162582) · [workflow](../.github/workflows/mi-rc7-client.yml). Apply the port, uTP and LAN patches and build the embedded WebUI.
3. [Stable integration](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/actions/runs/52950561912) · [workflow](../.github/workflows/mi-dual-stable.yml). Update both input run IDs after rebuilding expired artifacts. Check the branch and path filters before pushing a dedicated build branch. Browser tests use simulated CGI responses. QEMU tests exercise MIPS userspace. Verify CRC, filesystem inventory and the 20 MiB limit. Only flash the final Dual artifacts after checking SHA-256.

A forrás a dual-v1.0.0 címkén található. Az első két munkafolyamat a két alapfirmware-t és az rqbit klienst állítja elő. Ha a korábbi fájlok lejártak, futtasd újra ezeket, majd írd át a két run-id értéket a harmadik munkafolyamatban. Ellenőrizd az ágnév- és útvonalszűrőket. Csak a harmadik lépés ellenőrzött Dual TRX fájljai telepíthetők. A tesztek mellett fizikai routeres ellenőrzés is szükséges.
