# Xiaomi MI-R3G Dual v1.0.0

**Padavan 3.4.4.0-107** · [e4f4800a1](https://github.com/andro0045/padavan-ng/tree/e4f4800a12eb670a75d42ff778671da9f91f885e) · qBittorrent 5.3.1 + rqbit 9.1.0

[Magyar telepítés](docs/TELEPITES.md) · [English installation](docs/INSTALL.md) · [Build / Fordítás](docs/BUILD.md) · [Sources](NOTICES.md) · [Stable release](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/tag/dual-v1.0.0) · [SHA256SUMS](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/download/dual-v1.0.0/SHA256SUMS)

| Firmware | Bytes |
| --- | ---: |
| [MI-R3G-Dual-v1.0.0-standard.trx](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/download/dual-v1.0.0/MI-R3G-Dual-v1.0.0-standard.trx) | 20,871,560 |
| [MI-R3G-Dual-v1.0.0-oc1100.trx](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/download/dual-v1.0.0/MI-R3G-Dual-v1.0.0-oc1100.trx) | 20,871,896 |

## Magyarul

Csak eredeti NAND-os MI-R3G routerhez, kompatibilis Padavan rendszerről. MI-R3G v2-re ne telepítsd. A Standard az ajánlott változat. Az OC1100 túlhajtás instabilitást okozhat. Frissítés előtt állítsd le mindkét klienst és külön mentsd az RWFS-profilokat, az USB-munkameneteket és a router beállításait. Ne formázd az RWFS-t. Frissítés után Ctrl+F5.

Az **USB Application → Common Setting** oldalon külön indíthatod a két klienst. Párhuzamos működéshez válassz külön portokat és letöltési mappákat. Csak az érintett szolgáltatást kell leállítani a szerkesztéshez. A kezelőfelületek maradjanak a megbízható belső hálózaton.

## English

Upgrade only an original NAND MI-R3G already on compatible Padavan. Excludes MI-R3G v2. Prefer Standard. OC1100 overclocks the CPU and can be unstable. Stop both clients, back up router settings, RWFS profiles and USB sessions separately. Preserve RWFS and hard-refresh your browser after upgrading.

Manage both services under **USB Application → Common Setting**. Assign separate ports and folders for concurrent use. Stop the relevant client before editing. Keep both WebUIs on a trusted LAN.

The maintainer ran both clients together on RC8.1. The final UI changes passed [automated tests](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/actions/runs/52950561912). See [feature history](dual/README.md). Historical files in release/ belong to earlier builds. Use the linked release for current images and configs.
