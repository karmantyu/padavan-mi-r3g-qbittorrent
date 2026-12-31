# MI-R3G Dual v1.0.0 · Telepítés és beállítás

[Projekt](../README.md) · [English](INSTALL.md) · [Fordítási adatok](BUILD.md)

A qBittorrent 5.3.1 a firmware része. Új telepítéshez elég a router belső, írható tárhelye a profilnak és egy USB-meghajtó a letöltéseknek. Az angol kezelőfelület gombjait az eredeti nevükön találod meg az útmutatóban.

## A két kliens használata

Frissítés előtt állítsd le mindkettőt. A qBittorrent 5.3.1 profilja a `/mnt/opt/qbittorrent-native`, az rqbit 9.1.0 beállításai a `/mnt/opt/rqbit-native` mappában vannak. Az rqbit munkameneteit és naplóit a meghajtó rejtett `.padavan-rqbit` mappája tárolja. Ezt külön mentsd, a megosztásokból zárd ki.

**Administration → Settings → Internal storage** alatt a Refresh frissíti a méreteket és a lekérés idejét. A tömörítés miatt a könyvtárméretek összege eltérhet a foglalt helytől. Mindkét kliens leállítása után a Backup native profiles felülírja az egyetlen helyi mentést. A `/mnt/opt/.dual-backup` bejelentkezési adatokat tartalmazhat. Másold SFTP-vel biztonságos helyre. A Restore felülírja a mentésben szereplő profilokat. A Remove Entware a felsorolt teljes könyvtárakat törli, a személyes fájlokkal együtt. Normál frissítéshez egyik törlési művelet sem szükséges.

Frissítés után Ctrl+F5. Az **USB Application → Common Setting** oldalon állítsd le a szerkesztendő klienst. Az rqbitnél a Save drive után a Browse folders gombbal válassz és ments mappát. A kijelölt mappához saját munkamenet tartozik. A további módosításokat az Apply gomb menti. Indítás után a Show temporary password mutatja az ideiglenes jelszót. A jelszó nélküli hozzáférést csak megbízható helyi alhálózatra engedélyezd.

Példa párhuzamos használatra: qBittorrent WebUI 9080, peer 59567, mappa `/down/qbittorrent`. rqbit WebUI 3030, peer 4240, DHT UDP 23378, mappa `/down/rqbit`. Az ütközésre figyelmeztető jelzés mellett is menthetők az értékek. A Fast Resume időnként újraellenőrizhet. A kézi Stop leállítja a watchdog újraindításait is.

## 1. Ellenőrzés és mentés

Az útmutató az eredeti, NAND flashmemóriás **Xiaomi MI-R3G** már működő, kompatibilis Padavan rendszerének frissítését írja le. Az MI-R3G v2, az SPI-s változatok és más routerek nem támogatottak. Gyári Xiaomi firmware-ről közvetlenül ne töltsd fel ezt a TRX-et. Ha bizonytalan a hardverváltozat, a partíciókiosztás vagy a helyreállítás módja, állj meg.

1. Legyen kéznél egy bevált firmware és a hozzá tartozó helyreállítási eljárás internet nélkül is. Használj vezetékes LAN-kapcsolatot és stabil tápellátást.
2. Az **Administration → Settings** oldalon két külön mentést tölts le. A **Router Settings (NVRAM)** résznél a **Save Setting to a File**, a **Router Internal Storage (/etc/storage)** résznél a **Storage Backup** sorban kattints a **Save** gombra.
3. Ha már használsz qBittorrentet, jegyezd fel a torrentek számát, a mentési útvonalakat, a meghajtó csatolási helyét, a portot és a belépési szabályokat. Mentés előtt állítsd le a klienst. A támogatott Entware-telepítésnél a router parancssorában erre szolgál a `/opt/etc/init.d/S89qbittorrent stop` parancs.
4. Külön mentsd el az alábbiak közül a meglévő könyvtárakat és az USB-meghajtón tárolt fontos adatokat. Ellenőrizd, hogy a másolatok olvashatók. A két Padavan-mentés önmagában nem tartalmazza a teljes RWFS-t.

| Tartalom | Hely |
| --- | --- |
| Régi Entware-profil | `/opt/etc/qBittorrent_entware/` |
| Teljes natív mentéshez szükséges könyvtár | `/mnt/opt/qbittorrent-native/` |
| Natív qBittorrent beállításai | `/mnt/opt/qbittorrent-native/qBittorrent/config/qBittorrent.conf` |
| Padavan-kezelő beállításai | `/mnt/opt/qbittorrent-native/manager/` |

A mentéseket tartsd bizalmasan. A konfiguráció jelszóadatokat és egyéb személyes információkat tartalmazhat.

## 2. A firmware frissítése

A [Dual v1.0.0 stabil kiadás](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/tag/dual-v1.0.0) a Padavan 107-re épül.

Elsőként a **Standard** változatot használd. Ennél a rendszerindító beállítása határozza meg az órajelet. Az 1100 MHz-es kiadás kísérleti, instabil működést vagy indítási hibát okozhat.

A firmware-hez tartozó ellenőrzőösszegek a [SHA256SUMS](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/download/dual-v1.0.0/SHA256SUMS) fájlban találhatók.

Az alábbi PowerShell-parancsok a Standard kiadást ellenőrzik. Abban a mappában futtasd őket, amelyben a TRX van.

```powershell
$f = 'MI-R3G-Dual-v1.0.0-standard.trx'
$expected = '1e5a444a365a72c8035e30191d5778fbe12db2b1731366b7b375d10f124d592f'
(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash -eq $expected
```

Csak `True` eredménynél folytasd ezzel a fájllal. Másik kiadáshoz a saját ellenőrzőösszege tartozik.

Az **Administration → Firmware Upgrade** oldalon válaszd ki az ellenőrzött `.trx` fájlt. Várd meg a frissítést és az újraindulást. Közben ne húzd ki a tápot vagy a hálózati kábelt. Ha a router elutasítja a fájlt, ellenőrizd újra a kompatibilitást.

Nyisd meg a router kezelőfelületét a saját LAN-címén. Frissíts a **Ctrl+F5** billentyűkkel, majd keresd az **USB Application → Common Setting → qBittorrent (built into firmware)** részt. Az oldal útvonala `/Advanced_AiDisk_others.asp`.

## 3. Belső tárhely és letöltési hely

| Állapot | Teendő |
| --- | --- |
| Waiting for RWFS | Próbáld meg a **Retry mount** gombot. Ha korábbi profilnak kellene itt lennie, ellenőrizd a csatolásokat. |
| Waiting for download drive | Csatlakoztasd a letöltési meghajtót, majd válaszd ki és mentsd el. |
| Stopped | A natív kliens áll. Most választhatsz meghajtót és mappát. |
| Running | A kliens fut. Az **Open WebUI** hivatkozással nyithatod meg. |

**Az Erase and format RWFS... törli a belső RWFS tartalmát**, az ott lévő Entware-rel és más alkalmazásokkal együtt. Hiányzó pendrive vagy sikertelen import miatt ne formázz. A **Create volume on empty RWFS** csak igazoltan üres RWFS esetén használható.

1. Álló kliensnél kattints a **Refresh drives** gombra. A **Download drive** listából válaszd ki az írható USB-meghajtót, majd kattints a **Save drive** gombra.
2. Az alapértelmezett mappa a meghajtó gyökerében lévő `down`. Másik mappához válaszd a **Browse folders** gombot. Az **Open** és az **Up** segítségével navigálhatsz. A kijelölt mappát az **Open** megnyomása nélkül is mentheted. Ellenőrizd a **Save** gombon a teljes útvonalat, majd kattints rá. Az éppen megnyitott mappa mentéséhez válaszd a **Current folder** lehetőséget.
3. Új mappához a **New folder name** mezőbe egy mappanevet írj. Kattints a **Create and use folder** gombra.

A kezelő a csatolási útvonal alapján azonosítja a meghajtót. Lemezcsere után ellenőrizd, hogy a megfelelő eszközt választotta-e ki. Az új alapértelmezett mappa beállítása nem költözteti át a meglévő torrentek fájljait.

## 4. Válaszd ki a saját esetedet

### A. Első telepítés

Hagyd meg a **Require a password** beállítást. A WebUI kezdeti portja **9081**. Másik szabad portot a **Save port** gombbal menthetsz. Kattints a **Start** gombra. Amikor a státusz **Running**, válaszd a **Show temporary password**, majd az **Open WebUI** lehetőséget. A felhasználónév új profilnál általában `admin`.

A qBittorrent WebUI beállításaiban adj meg egyedi, tartós jelszót. Az ideiglenes jelszó újraindításkor megváltozhat. Friss natív telepítéshez nem kell az Entware telepítőjét vagy külön qBittorrent-indítóparancsot hozzáadni az indítószkripthez.

### B. Átvétel Entware-ből

**Az importálást még az üres natív profil elindítása előtt végezd el.**

1. A régi profil maradjon elérhető az `/opt` alatt. Kapcsold ki a régi qBittorrentet indító egyedi parancsokat. Más Entware-alkalmazásokhoz szükséges csatolási parancsokat hagyj meg. A régi kliens legyen leállítva.
2. Az **Entware migration** sorban ellenőrizd a profil méretét és a torrentek számát. Az RWFS szabad helyének több mint 1 MiB-tal kell meghaladnia a régi profil méretét. Hagyj további helyet a működéshez is. A letöltéseket tartalmazó meghajtó maradjon a régi útvonalon.
3. Alapbeállításként a **Require a password after import** és a **Generate a new password on import** ajánlott. A **Keep Entware subnet settings** átveszi a régi kivételeket, a **Use the subnets entered above** a fent megadott hálózatokat használja. A kivételként engedélyezett hálózat összes eszköze jelszó nélkül vezérelheti a klienst.
4. Kattints az **Import settings and torrents** gombra. A kezelő átmásolja a beállításokat és a torrentek állapotát, majd megpróbálja elindítani a natív klienst. Ha már van natív profil, jóváhagyás után azt félreteszi az RWFS-en. A két torrentlista nem egyesül.
5. Ellenőrizd a **Last action** sort, majd a WebUI-ban a torrentek számát, az útvonalakat, a készültséget és a hibákat. Ha fájlok hiányoznak, állítsd le a klienst, és ellenőrizd a csatolási helyeket.
6. A **Remove Entware qBittorrent** külön, opcionális művelet. Csak sikeres újraindítási próba után használd. A mentést őrizd meg. A két klienst ne futtasd egyszerre ugyanazokon az adatokon.

### C. Már natív qBittorrentet használsz

Ne importáld újra a régi profilt. Ellenőrizd a meghajtót, a mappát és a portot. Szükség esetén kattints a **Start** gombra, majd nézd meg a torrentlistát.

## 5. Újraindítás és hibakeresés

Az első sikeres indítás után jelöld be a **Start automatically** lehetőséget. Indítsd újra a routert a csatlakoztatott meghajtóval. Ellenőrizd a **Running** állapotot, az **Open WebUI** hivatkozást és a mentési helyeket.

Ha a qBittorrentben módosítod a WebUI-portot, térj vissza a Padavan lapjára. Ha a portmezőben még szerkesztesz, lépj ki belőle, majd frissítsd az oldalt. A **Restart** után is ellenőrizd az új címet.

Elfelejtett jelszónál jelöld be az **Also disable subnet bypass during recovery** opciót, majd kattints a **Recover WebUI access** gombra. Ez visszaállítja a natív kliens jelszavát és elindítja a szolgáltatást. A **Show temporary password** gombbal kérheted le az ideiglenes jelszót. Állíts be újat, és a kezelőfelületeket csak megbízható hálózatból tedd elérhetővé.

A következő parancsokat a **routeren** futtasd. Csak állapotot olvasnak.

```sh
grep ubifs /proc/mounts
grep ' /media/' /proc/mounts
df -k /mnt/opt
/usr/bin/qbt-manager.sh status
netstat -lnt
```

- **Üres meghajtólista** esetén keress írható, `rw` jelzésű USB-csatolást a `/media/` alatt.
- **Foglalt port** esetén nézd meg, fut-e még a régi kliens vagy egy tesztpéldány.
- **Sikertelen import** esetén ellenőrizd a helyet és a régi profilban lévő speciális fájlokat. A futó kliens `ipc-socket` fájlja szabályos leállításkor eltűnhet. A másolás akkor is sikerülhetett, ha az indítás hibát adott. Újabb import előtt ellenőrizd a natív profilt.
- **Visszatérés Entware-re** előtt kapcsold ki a natív automatikus indulást, állítsd le a natív klienst, és ellenőrizd a régi csomagot és profilt. Az átvétel óta történt változások nem kerülnek vissza automatikusan.
