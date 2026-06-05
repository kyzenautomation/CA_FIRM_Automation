; Custom NSIS hooks for electron-builder.
; Pre-authorizes the bundled FastAPI backend through Windows Firewall so the
; "allow this app through your firewall" prompt never appears on first launch.
; Requires admin (perMachine: true) — netsh advfirewall is not user-scoped.

!macro customInstall
  ; Drop any stale rule from a previous install before adding a fresh one.
  ExecWait 'netsh advfirewall firewall delete rule name="Kyzen Automation Backend"'
  ExecWait 'netsh advfirewall firewall add rule name="Kyzen Automation Backend" dir=in action=allow program="$INSTDIR\resources\backend\KyzenAutomation.exe" enable=yes profile=any'
!macroend

!macro customUnInstall
  ExecWait 'netsh advfirewall firewall delete rule name="Kyzen Automation Backend"'
!macroend
