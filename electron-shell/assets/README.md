# Icons

Drop a Windows icon here as `icon.ico` (multi-size: 16/32/48/256 recommended) and rebuild.

Used by:
- `BrowserWindow` (taskbar/title-bar icon) — see [`main.js`](../main.js) `resolveIcon()`
- `electron-builder` (installed app + NSIS installer) — see [`package.json`](../package.json) `build.win.icon`

If `icon.ico` is missing, Electron and PyInstaller fall back to their defaults — no errors.
