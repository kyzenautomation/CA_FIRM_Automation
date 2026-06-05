# -*- mode: python ; coding: utf-8 -*-

import os

# Shared icon with the Electron shell — drop icon.ico into electron-shell/assets/
# and both the .exe and the desktop app pick it up. Falls back to defaults if absent.
_icon_candidate = os.path.join('electron-shell', 'assets', 'icon.ico')
_icon = _icon_candidate if os.path.exists(_icon_candidate) else None

a = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[],
    datas=[('frontend', 'frontend'), ('.env', '.'), ('data', 'data')],
    hiddenimports=[
        'modules.tenants.module',
        'modules.client_manager.module',
        'modules.deadline_engine.module',
        'modules.whatsapp_engine.module',
        'modules.local_vault.module',
        'passlib.handlers.bcrypt',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='KyzenAutomation',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=_icon,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='KyzenAutomation',
)
