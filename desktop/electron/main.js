import { app, BrowserWindow, session } from "electron";

function createWindow() {
  const win = new BrowserWindow({
    width: 1120, height: 760, minWidth: 720, minHeight: 560,
    backgroundColor: "#090d16",
    webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true }
  });
  win.loadURL("http://127.0.0.1:5173");
}
app.whenReady().then(() => {
  // Allow microphone access only to the local JARVIS UI.
  session.defaultSession.setPermissionRequestHandler((webContents, permission, callback) => {
    const localJarvis = webContents.getURL().startsWith("http://127.0.0.1:5173");
    callback(localJarvis && permission === "media");
  });
  session.defaultSession.setPermissionCheckHandler((webContents, permission, requestingOrigin) => {
    return permission === "media" && requestingOrigin === "http://127.0.0.1:5173";
  });
  createWindow();
});
app.on("window-all-closed", () => { if (process.platform !== "darwin") app.quit(); });
