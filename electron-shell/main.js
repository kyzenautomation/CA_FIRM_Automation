const { app, BrowserWindow, dialog, shell } = require('electron');
const { spawn } = require('child_process');
const http = require('http');
const path = require('path');
const fs = require('fs');

const HOST = '127.0.0.1';
const PORT = 8000;
const APP_URL = `http://${HOST}:${PORT}/app/`;
const HEALTH_URL = `http://${HOST}:${PORT}/health`;

let backendProcess = null;
let mainWindow = null;

function resolveBackendExe() {
  // In production (packaged), backend lives in resources/backend/ via extraResources.
  // In dev (npm start), use the sibling dist/KyzenAutomation/ folder.
  const candidates = app.isPackaged
    ? [path.join(process.resourcesPath, 'backend', 'KyzenAutomation.exe')]
    : [
        path.join(__dirname, '..', 'dist', 'KyzenAutomation', 'KyzenAutomation.exe'),
      ];

  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) return candidate;
  }
  return null;
}

function startBackend() {
  const exePath = resolveBackendExe();
  if (!exePath) {
    dialog.showErrorBox(
      'Backend not found',
      'Could not locate KyzenAutomation.exe. Build the PyInstaller bundle first (run the .spec build), then retry.'
    );
    app.quit();
    return;
  }

  backendProcess = spawn(exePath, [], {
    cwd: path.dirname(exePath),
    windowsHide: true,
    env: { ...process.env, KYZEN_ELECTRON: '1' },
  });

  backendProcess.stdout?.on('data', (data) => {
    process.stdout.write(`[backend] ${data}`);
  });
  backendProcess.stderr?.on('data', (data) => {
    process.stderr.write(`[backend] ${data}`);
  });
  backendProcess.on('exit', (code) => {
    console.log(`[backend] exited with code ${code}`);
    backendProcess = null;
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.close();
    }
  });
}

function waitForHealth(timeoutMs = 30000, intervalMs = 500) {
  return new Promise((resolve, reject) => {
    const deadline = Date.now() + timeoutMs;

    const tick = () => {
      const req = http.get(HEALTH_URL, (res) => {
        if (res.statusCode === 200) {
          res.resume();
          resolve();
        } else {
          res.resume();
          retry();
        }
      });
      req.on('error', retry);
      req.setTimeout(1000, () => {
        req.destroy();
        retry();
      });
    };

    const retry = () => {
      if (Date.now() > deadline) {
        reject(new Error('Backend did not become healthy within timeout.'));
        return;
      }
      setTimeout(tick, intervalMs);
    };

    tick();
  });
}

function resolveIcon() {
  const iconPath = path.join(__dirname, 'assets', 'icon.ico');
  return fs.existsSync(iconPath) ? iconPath : undefined;
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1440,
    height: 900,
    title: 'Kyzen Automation',
    icon: resolveIcon(),
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  mainWindow.setMenuBarVisibility(false);
  mainWindow.loadURL(APP_URL);

  // Open external links (http/https not pointing at our backend) in the default browser.
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    if (!url.startsWith(`http://${HOST}:${PORT}`)) {
      shell.openExternal(url);
      return { action: 'deny' };
    }
    return { action: 'allow' };
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

app.whenReady().then(async () => {
  startBackend();

  try {
    await waitForHealth();
  } catch (err) {
    dialog.showErrorBox('Backend startup failed', String(err));
    app.quit();
    return;
  }

  createWindow();
});

app.on('window-all-closed', () => {
  app.quit();
});

app.on('before-quit', () => {
  if (backendProcess && !backendProcess.killed) {
    backendProcess.kill();
  }
});
