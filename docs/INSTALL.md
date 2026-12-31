# MI-R3G Dual v1.0.0 · Installation and configuration

[Project overview](../README.md) · [Magyarul](TELEPITES.md) · [Build checks](BUILD.md)

## Using both clients

Stop both before flashing. Back up `/mnt/opt/qbittorrent-native` (qBittorrent 5.3.1) and `/mnt/opt/rqbit-native` (rqbit 9.1.0 settings). Back up the USB drive's hidden `.padavan-rqbit` sessions and logs separately. Keep this directory private.

Under **Administration → Settings → Internal storage**, Refresh updates sizes and the time of the last successful query. UBIFS compression can make directory usage differ from filesystem usage. Stop both services before **Backup native profiles**. It replaces a single local copy at `/mnt/opt/.dual-backup`. It may contain credentials. Copy it privately off device via SFTP. Restore overwrites the included profiles. Remove Entware deletes all listed directories including personal files. No deletion is required for an upgrade.

Hard-refresh after upgrading. Under **USB Application → Common Setting** stop the client you want to edit. For rqbit use Save drive, then Browse folders and save a folder. Each folder has a separate session. Save other edits with Apply. After starting, use Show temporary password when applicable. Limit optional authentication bypass to trusted LAN subnets.

Example concurrent setup: qBittorrent WebUI 9080, peer 59567, folder `/down/qbittorrent`. rqbit WebUI 3030, peer 4240, DHT UDP 23378, folder `/down/rqbit`. Port conflicts produce a warning but can be saved. Fast Resume may still require rechecking. Manual Stop disarms watchdog restarts.

## 1. Check the router and back up

This guide covers an upgrade from compatible Padavan on an original Xiaomi **MI-R3G** with NAND. Stop if the model, partition layout or recovery method is uncertain. Installing from Xiaomi stock firmware, changing the bootloader and converting other models are outside this guide.

1. Keep a known-working firmware image and a tested recovery method available offline. Use wired LAN and stable power.
2. Under **Administration → Settings**, save both **Router Settings (NVRAM)** and **Router Internal Storage (/etc/storage)** to your computer.
3. If migrating, record the old torrent count, save paths, mount names, port and access policy. Stop the old client before copying its entire profile. For the supported layout the router shell command is `/opt/etc/init.d/S89qbittorrent stop`.
4. Back up the USB data and the profiles below separately. Verify you can read the copies. The two Padavan downloads alone do not back up RWFS.

| Data | Location |
| --- | --- |
| Old Entware profile | `/opt/etc/qBittorrent_entware/` |
| Native client profile | `/mnt/opt/qbittorrent-native/qBittorrent/` |
| Manager settings | `/mnt/opt/qbittorrent-native/manager/` |
| Downloaded files | Selected USB drive and existing torrent paths |

For an existing native installation, stop the client and back up the entire `/mnt/opt/qbittorrent-native/` directory. Protect the copies as private data.

## 2. Upgrade Padavan

Download the matching TRX from [dual-v1.0.0](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/tag/dual-v1.0.0) and check its filename and SHA-256 against [SHA256SUMS](https://github.com/karmantyu/padavan-mi-r3g-qbittorrent/releases/download/dual-v1.0.0/SHA256SUMS). If the hash differs, stop. In **Administration → Firmware Upgrade**, select the verified `.trx` file. Leave power and Ethernet connected through the reboot. If Padavan rejects the image, stop and check compatibility.

Reconnect at the router's LAN address. Refresh the browser with Ctrl+F5. Open **USB Application → Common Setting → qBittorrent (built into firmware)**. The direct page is `/Advanced_AiDisk_others.asp`.

## 3. Prepare storage

- **Waiting for RWFS** means the internal profile volume is unavailable. Try **Retry mount**. Use **Create volume on empty RWFS** only on a confirmed empty partition. If you expect an existing profile, stop and inspect the mounts.
- **Erase and format RWFS...** destroys the contents of the internal RWFS partition, potentially including Entware and other services. Never use it to troubleshoot a missing USB disk or an import error.
- **Waiting for download drive** means the manager still needs the selected writable USB mount. With the client stopped, attach the disk, choose **Refresh drives**, select the correct **Download drive** and click **Save drive**.
- The default folder is `down` on the saved drive. In **Browse folders**, select a directory and verify the full path on **Save**. You can save the selection directly. Use **Open** and **Up** for navigation and **Current folder** for the directory being viewed. To create a directory, enter one name and click **Create and use folder**.

The selection follows the mount path. Check it after replacing a drive. Changing the default folder does not move existing torrent data. The native firmware handles startup. Do not add a second boot command or an Entware installer for a fresh native installation.

## 4. Choose one setup path

### New installation

Leave **Require a password** selected. Set a free **WebUI port** if needed, click **Save port**, then **Start**. Once **Running** appears, click **Open WebUI**. For a new profile, use **Show temporary password** and the displayed username, normally `admin`. Set a unique permanent password in qBittorrent's WebUI settings. A temporary password can change on restart.

### Migration from Entware

1. Keep the old profile accessible under `/opt`. Disable custom commands that start the old qBittorrent client. Preserve any mount commands still needed by other Entware applications. Keep the old client stopped.
2. Confirm **Entware migration** shows the expected profile and torrent count. Keep the old disk at its original path. Ensure free RWFS space exceeds the profile size by more than 1 MiB. Leave additional working space.
3. Prefer **Require a password after import** and **Generate a new password on import**. **Keep Entware subnet settings** preserves old exceptions. **Use the subnets entered above** applies your list. Every device in an exempt subnet can control the client without a WebUI password.
4. Choose **Import settings and torrents**. The manager copies the config and data directories and attempts to start the native client. If a native profile exists, confirming moves it aside on RWFS. This is a replacement, not a merge.
5. Check **Last action**, then verify torrent count, save paths, completion and errors in the native WebUI. If files appear missing, stop the client and correct mount paths before resuming.
6. Verify a reboot first. **Remove Entware qBittorrent** is optional and targets the old package. Keep your backups. Do not run both clients against the same downloads.

### Existing native profile

Do not import again. Verify the saved drive, folder and port. Start the native service if necessary, then check the existing torrent list.

## 5. Verify operation

Use **Start automatically** after the first successful start. Reboot with the disk connected. Confirm **Running**, check **Open WebUI**, and compare saved paths. If you change the port in qBittorrent, return to Padavan and refresh the page if the field is still being edited. Use a free port and check again after **Restart**.

Keep management access on a trusted network. **Apply access settings** may restart the client. If locked out, select **Also disable subnet bypass during recovery**, then **Recover WebUI access**. This resets the native WebUI password and starts the client. Use **Show temporary password** and set a new password.

## Troubleshooting

In the router shell, these checks only read state.

```sh
grep ubifs /proc/mounts
grep ' /media/' /proc/mounts
df -k /mnt/opt
/usr/bin/qbt-manager.sh status
netstat -lnt
```

Look for writable USB mounts under `/media/`. If a port is busy, check for an older or test client. If an import fails, check free space, the old profile and special files such as a live IPC socket. Stop the old client cleanly. An import can copy successfully even if startup fails, so check the native profile before retrying. Do not delete the profile or format RWFS.

To return to Entware, stop the native service, disable its automatic startup and verify the original profile and package are intact before starting the old service. Changes made after migration do not sync back.
