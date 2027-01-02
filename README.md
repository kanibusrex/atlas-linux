# Atlas for Linux

**A fast, keyboard-friendly file manager for Arch and Omarchy.** Tabs, two panes, folder columns, previews, archives, network shares and the Trash — in a window that follows your Omarchy theme and font.

![Atlas, with two panes: a folder's files on the left, photo thumbnails and a preview on the right](docs/screenshots/main.png)

Atlas began as a Windows file explorer (PowerShell + WebView2). This is its Linux version: the same page, hosted by Python in a [pywebview](https://pywebview.flowrl.com/) window (GTK 3 and WebKitGTK on Linux), and shipped as a small AppImage that uses your system's Python and WebKit.

## Features

### Finding your way
- **Tabs and two panes** side by side (Ctrl+\\), with each tab's history. Ctrl+Shift+T opens a closed tab again; drag tabs to reorder them, right-click one for more.
- **More windows**: Ctrl+N, "Open in a new window", or drag a tab out of the window.
- **Folder columns** above the list, so you can see and jump anywhere along the path.
- **Details or tiles view**, sorting by name, type, age, date or size, and quick filters by kind, age and size.
- **Search** below the current folder (Enter in the filter box), with wildcards — by name, or **inside files**: text, code, PDFs, Word, Excel, PowerPoint, OpenDocument and EPUB (fast with `ripgrep`; PDFs need `poppler`). Each match shows the words around it.
- **Recent**: the files you opened lately, in Atlas or any other app, newest first.
- **Go to (Ctrl+K)**: a command palette for every folder, drive, tab and action. **F1** lists the keyboard shortcuts.
- **Favourites and groups** in the side bar, and your recent folders. Its sections fold, and its edge drags to make it wider.
- **What's taking up space**: folder sizes, largest first.
- **Find duplicate files**: the same contents in more than one place, compared byte for byte, with the copies to let go of ticked for you.

### Files
- **A command bar** with what you can do to the selected items: new folder, cut, copy, paste, rename, delete, and copy or move across to the other pane.
- Copy and move with a queue you can pause, with progress and speed.
- **Drag and drop with other apps**: drag files out into a browser, a chat or another file manager, or drop them in from anywhere.
- **Duplicate** (Ctrl+Shift+D), **Create a link**, and **Allow running as a program** for a downloaded AppImage or script.
- **Select by pattern** (Ctrl+S, like `*.jpg; *.png`) and **Invert selection** (Ctrl+Shift+I).
- **Phones and cameras** on the cable show up with the drives (Android needs `gvfs-mtp`, iPhones `gvfs-afc`).
- Rename in place (F2), or many at once: find and replace, add text, number, change case or type.
- **Undo (Ctrl+Z)** for moves, copies, renames, new items, deletions and restores.
- **Properties**: owner, group, and read / change / run permissions, for one item or many, with "also change everything inside".
- **What's using it**: which programs have a file, folder or drive open, with a button to end them.
- **As administrator** (Linux): when your account isn't allowed to delete, rename, paste, make or change something, Atlas offers to do it through `pkexec`, after the password.
- File hashes, folder comparison, zip creation, and "Set as wallpaper" for images (Omarchy).
- **Convert videos**: right-click any video and choose **Convert to…** MP4, MKV, MOV, WebM, AVI, GIF or MP3 (sound only), one or many at once (`ffmpeg`). It copies the streams across when they already fit the new format (seconds, nothing lost), and on Linux uses the graphics chip (VAAPI) when it can.

![The Properties dialog: owner, group, and read, change and run permissions](docs/screenshots/properties.png)

### Previews
- Photos, video thumbnails (ffmpegthumbnailer) and the first page of PDFs (poppler), in tiles and the preview pane.
- Video and audio playback, Office documents' text, Markdown rendered, and code in colour.
- The facts that matter for each kind: a photo's size, camera, settings and where it was taken (with a map); a video's or song's length, picture, sound and tags (`ffmpeg`); a PDF's pages, title and author; an Office file's author and page or word count.

| | |
|---|---|
| ![A PDF's first page as its thumbnail, and a Markdown file rendered in the preview](docs/screenshots/documents.png) | ![A Python script shown in colour in the preview](docs/screenshots/code.png) |

### Archives
Browse inside **zip, tar (.gz, .xz, .zst, .bz2), 7z, rar and iso** as if they were folders, and extract all or just what you select (bsdtar).

![Inside a 7z archive, with Extract selected and Extract all](docs/screenshots/archive.png)

### Drives and network
- Drives with free space, **eject** for USB drives, and one click to open drives that are plugged in but not mounted.
- **Connect to a server**: Windows/Samba shares (`//nas/share`, or `//nas` to pick a share), **SFTP**, **FTP** and **WebDAV**, through GVFS — no root, no fstab. Passwords can be kept in the keyring, and remembered shares reconnect when Atlas opens.

![The Connect to a server dialog](docs/screenshots/connect.png)

### The Trash
One Trash view for your home Trash and every mounted drive's own, showing where each item was and when it was deleted, with Restore, Delete permanently and Empty Trash.

![The Trash, with where each item was and when it was deleted](docs/screenshots/trash.png)

### Omarchy
- Follows the **Omarchy theme** (colours and folder icons) and **font**, live as you change them.
- Can be the **default file manager**: folders open in it, and "Show in folder" from browsers and other apps selects the file in Atlas.
- Ctrl+= / Ctrl+- / Ctrl+0 make everything bigger or smaller.

### Picking files for other apps
- Can be the **file picker** other apps use: "Open" and "Save as" in browsers, Flatpaks and other portal-aware apps bring up an Atlas window, with the app's file types to choose from.
- Double-click or Enter picks a file (a folder is gone into); when saving, clicking a file takes its name, and replacing one asks first. Escape or Cancel backs out.
- Each picker is its own window (class `dev.atlas.Atlas.Picker`), so your open Atlas is left alone. It starts in the folder the app gave, or the one you last picked from.

## Install

Download `Atlas-x86_64.AppImage` from the [latest release](https://github.com/kanibusrex/atlas-linux/releases/latest), then from a clone of this repo:

```sh
./install.sh ~/Downloads/Atlas-x86_64.AppImage            # app launcher entry
./install.sh ~/Downloads/Atlas-x86_64.AppImage --default  # ...and make it the default file manager
./install.sh ~/Downloads/Atlas-x86_64.AppImage --picker   # ...and the file picker other apps use
```

`--picker` registers Atlas with xdg-desktop-portal as its FileChooser (in `~/.local/share/xdg-desktop-portal/portals/atlas.portal`, and `org.freedesktop.impl.portal.FileChooser=atlas;gtk` in `~/.config/xdg-desktop-portal/<desktop>-portals.conf`). Chromium, Electron apps and Flatpaks use the portal already; GTK 3 apps need `GTK_USE_PORTAL=1` in their environment, GTK 4 apps `GDK_DEBUG=portals`, and Firefox `widget.use-xdg-desktop-portal.file-picker` = `1` in `about:config`. To undo it, delete that line from the portals.conf and restart `xdg-desktop-portal`.

Or just run the AppImage: `chmod +x Atlas-x86_64.AppImage && ./Atlas-x86_64.AppImage`.

### Requirements

```sh
sudo pacman -S python-gobject webkit2gtk-4.1
```

Optional, for the features that use them:

| Package | For |
|---|---|
| `libarchive` (bsdtar) | tar, 7z, rar and iso archives |
| `ffmpegthumbnailer` | video thumbnails |
| `ffmpeg` | video facts, and converting videos |
| `poppler` | PDF previews |
| `gvfs-smb`, `smbclient` | Windows/Samba shares, and listing a server's shares |
| `gvfs-dnssd` | WebDAV |
| `gnome-keyring` | remembering network passwords |

### On Omarchy

A key to open (or focus) Atlas, in `~/.config/hypr/bindings.lua`:

```lua
o.bind("SUPER + A", "Atlas", "omarchy-launch-or-focus dev.atlas.Atlas \"uwsm-app -- " .. os.getenv("HOME") .. "/Applications/Atlas-x86_64.AppImage\"")
```

To try the picker without installing it: `python3 atlas.py --pick '{"mode": "open", "multiple": true}'` prints what you chose as JSON (`mode` is `open`, `save` or `savefiles`).

## Windows and macOS (preview)

The same Atlas also builds for Windows 10 and 11: every push builds an installer on GitHub Actions (`.github/workflows/build.yml`), under the run's **atlas-windows** artifact, and a `v*` tag attaches it to that release. It installs for you alone, with no administrator rights. Windows' own requests (who has access to a folder, a group's members, mapping drives, a server's shares, what's using a file) are answered by `AtlasCore.ps1`, the original Windows Atlas's file work. It needs the WebView2 runtime, which Windows 11 has, and Windows 10 gets with Microsoft Edge.

For macOS (Apple silicon), the same workflow builds `Atlas.app` in a disk image (`Atlas-<version>-mac-arm64.dmg` on each release, or the **atlas-mac** artifact of a run). To install it:

1. Open the disk image and drag **Atlas** onto **Applications**.
2. Atlas isn't signed by Apple, so macOS blocks it until you clear the quarantine flag it put on the download. In Terminal:

   ```sh
   xattr -cr /Applications/Atlas.app
   ```

   (Or right-click Atlas, choose **Open**, then **Open** again; or **System Settings → Privacy & Security → Open Anyway**.) Do this again after installing a new version.

The Trash isn't shown as a folder there (Finder keeps where things came from to itself), but deleting goes to it, and Undo brings things back.

## Updates

Once a day, when it opens, Atlas asks GitHub for the newest release (`api.github.com`, nothing about you is sent). If there's a newer version it says so, with **Update now**, **Later** and **Skip this version**; **Check for updates…** in the **⋯** menu looks right away. Turn the daily look off with the tick box in that window.

**Update now** downloads the new version and puts it in place, then Atlas closes and opens again: the AppImage is replaced (Linux), the installer runs silently (Windows), or the new Atlas.app is swapped in (macOS; no `xattr` needed for an update). Run from the source, Atlas only points you to the release.

## Build

```sh
APPIMAGETOOL=/path/to/appimagetool ./build-appimage.sh   # writes dist/Atlas-x86_64.AppImage
```

The first build fetches pywebview (pinned in `requirements.txt`) into `lib/`. After that you can run Atlas straight from the source: `python3 atlas.py [folder]` (`ATLAS_DEBUG=1` prints the page's console).

To release, bump `VERSION` in `atlas.py`, commit, and run `./release.sh notes.md`. It waits for main's build, makes the release as a draft with the AppImage, and the tag's build attaches the Windows and Mac files and then publishes it, so no Atlas is offered an update before its file is there.

| File | What it is |
|---|---|
| `atlas.py` | The window (pywebview), the bridge the page talks to, the copy queue, and the local server for previews, icons and thumbnails |
| `atlas_start.py`, `atlas_warm.py` | What the AppImage runs: on Linux, WebKit starts up beside Python's own imports, for a quicker start |
| `atlas_linux.py` | What Atlas asks of the Linux desktop: drives and shares through GVFS, the clipboard, icons, Open with, D-Bus, the Omarchy theme |
| `atlas_core.py` | File operations that work the same everywhere: listing, search, copy, rename, archives, hashes, permissions |
| `atlas_core_linux.py` | File work that is Linux's own: drives, GVFS network places, the Trash, what's using a file, the wallpaper |
| `atlas_core_mac.py`, `atlas_mac.py` | The same for macOS: /Volumes, the Trash, the pasteboard, Finder's icons, Quick Look thumbnails |
| `atlas_worker.py` | The thread the Windows and macOS desktops work through (GTK's own thread does it on Linux) |
| `atlas_core_windows.py`, `atlas_windows.py` | The same for Windows: drive letters, the Recycle Bin, the clipboard, icons; `AtlasCore.ps1` for the service-desk requests |
| `atlas_update.py` | Looking for a new version on GitHub, and putting it in place |
| `tests/smoke_core.py` | A quick check of the file work on the system it runs on |
| `tests/update_check.py` | Tries an update from the newest release, somewhere it can't hurt |
| `release.sh` | Releases the version in `atlas.py` (see above) |
| `atlas.html` | The whole interface |

Settings and saved choices (favourites, tabs, theme) are kept in `~/.local/share/atlas`; thumbnails in `~/.cache/atlas/thumbs`.
