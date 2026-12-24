import { fileURLToPath } from 'node:url';

import { app, BrowserWindow } from 'electron';

app.on('window-all-closed', () => app.quit());

app.whenReady().then(() => {
  const window = new BrowserWindow({
    width: 480,
    height: 360,
    // Electron's safe defaults, written out because the e2e test checks them.
    webPreferences: { nodeIntegration: false, contextIsolation: true, sandbox: true },
  });
  return window.loadFile(fileURLToPath(new URL('index.html', import.meta.url)));
});
