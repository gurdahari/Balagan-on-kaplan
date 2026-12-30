// The desktop shell: one window with the game, files from the program folder through an own address (app://game), no network, no Node inside the page.
const { app, BrowserWindow, protocol, session, shell, Menu } = require('electron');
const { createReadStream, statSync } = require('fs'); const { join, normalize, extname, sep } = require('path'); const { Readable } = require('stream');
const ROOT = join(__dirname, 'game'), ORIGIN = 'app://game';
const TYPES = { '.html':'text/html; charset=utf-8', '.js':'text/javascript; charset=utf-8', '.mjs':'text/javascript; charset=utf-8', '.css':'text/css; charset=utf-8', '.json':'application/json; charset=utf-8', '.wasm':'application/wasm', '.webp':'image/webp', '.png':'image/png', '.jpg':'image/jpeg', '.svg':'image/svg+xml', '.mp3':'audio/mpeg', '.ogg':'audio/ogg', '.opus':'audio/ogg', '.wav':'audio/wav', '.woff2':'font/woff2', '.ttf':'font/ttf', '.txt':'text/plain; charset=utf-8' };
app.setName('GTA TEL AVIV');
if (!app.requestSingleInstanceLock()) app.quit();
protocol.registerSchemesAsPrivileged([{ scheme:'app', privileges:{ standard:true, secure:true, supportFetchAPI:true, stream:true, codeCache:true } }]);
app.commandLine.appendSwitch('ignore-gpu-blocklist'); // old graphics chips are allowed to try
app.commandLine.appendSwitch('force_high_performance_gpu'); // laptops with two graphics chips take the fast one
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
for (const s of ['disable-background-networking', 'disable-component-update', 'disable-domain-reliability', 'no-pings']) app.commandLine.appendSwitch(s); // the game never talks to the network
/** one file of the game; Range requests for sound */
function serve(req) {
  let p; try { p = decodeURIComponent(new URL(req.url).pathname); } catch { return new Response('', { status:400 }); } if (p.endsWith('/')) p += 'index.html'; const f = normalize(join(ROOT, p)); if (!f.startsWith(ROOT+sep)) return new Response('', { status:403 });
  let s; try { s = statSync(f); } catch { return new Response('', { status:404 }); } if (!s.isFile()) return new Response('', { status:404 });
  const h = { 'content-type':TYPES[extname(f).toLowerCase()] || 'application/octet-stream', 'accept-ranges':'bytes', 'cache-control':'no-cache' }, r = /^bytes=(\d*)-(\d*)$/.exec(req.headers.get('range') || '');
  if (r && (r[1] || r[2])) { const a = r[1] ? +r[1] : Math.max(0, s.size-+r[2]), b = r[1] && r[2] ? Math.min(+r[2], s.size-1) : s.size-1; if (a > b) return new Response('', { status:416, headers:{ 'content-range':`bytes */${s.size}` } }); return new Response(Readable.toWeb(createReadStream(f, { start:a, end:b })), { status:206, headers:{ ...h, 'content-length':String(b-a+1), 'content-range':`bytes ${a}-${b}/${s.size}` } }); }
  return new Response(Readable.toWeb(createReadStream(f)), { headers:{ ...h, 'content-length':String(s.size) } });
}
let win = null;
function open() {
  win = new BrowserWindow({ width:1280, height:720, minWidth:800, minHeight:450, show:false, backgroundColor:'#101418', title:'GTA TEL AVIV', autoHideMenuBar:true, icon:process.platform === 'linux' ? join(__dirname, 'icon.png') : undefined, webPreferences:{ contextIsolation:true, nodeIntegration:false, sandbox:true, backgroundThrottling:true, spellcheck:false } });
  win.once('ready-to-show', () => { win.maximize(); win.show(); win.focus(); }); win.on('closed', () => { win = null; }); win.on('page-title-updated', e => e.preventDefault());
  win.webContents.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action:'deny' }; }); win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith(ORIGIN+'/')) e.preventDefault(); });
  win.webContents.on('before-input-event', (e, k) => { if (k.type !== 'keyDown') return; const full = k.key === 'F11' || k.key === 'Enter' && k.alt || process.platform === 'darwin' && k.key.toLowerCase() === 'f' && k.meta && k.control; if (full) { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); } else if (process.env.GTA_DEV && k.key === 'F12') win.webContents.toggleDevTools(); else if ((k.control || k.meta) && /^[rw+=-]$/i.test(k.key) || k.key === 'F5') e.preventDefault(); }); // Ctrl is a key of the game: no reload, no closing, no zoom by accident
  if (process.env.GTA_TEST) test(win); win.loadURL(ORIGIN+'/index.html'+(process.env.GTA_QUERY ? '?'+process.env.GTA_QUERY : ''));
}
/** GTA_TEST=file.png: waits until the game is ready, takes a picture and ends (for the build script) */
function test(w) { const errs = []; w.webContents.on('console-message', e => { const m = e.message ?? ''; if ((e.level === 'error' || e.level === 3) && errs.length < 9) errs.push(String(m).slice(0, 200)); }); const t0 = Date.now(), look = async () => { const s = await w.webContents.executeJavaScript('window.game ? [game.state, !!game.ready, location.origin] : null').catch(() => null); if (s?.[1] || Date.now()-t0 > 90000) { if (s?.[1]) { await new Promise(r => setTimeout(r, 4000)); await w.webContents.executeJavaScript('game.begin()').catch(e => errs.push(String(e))); await new Promise(r => setTimeout(r, 9000)); s.push(await w.webContents.executeJavaScript('[game.state, Math.round(game.time), game.people.list.length]').catch(() => 0)); } const i = await w.webContents.capturePage(); require('fs').writeFileSync(process.env.GTA_TEST, i.toPNG()); console.log(JSON.stringify({ s, ms:Date.now()-t0, errs })); app.exit(s?.[1] ? 0 : 1); } else setTimeout(look, 500); }; w.webContents.once('did-finish-load', () => setTimeout(look, 500)); }
app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
app.on('window-all-closed', () => app.quit()); app.on('activate', () => { if (!win && app.isReady()) open(); });
app.whenReady().then(() => {
  protocol.handle('app', serve); const S = session.defaultSession; S.setSpellCheckerEnabled(false); S.setSpellCheckerLanguages?.([]); S.webRequest.onBeforeRequest((d, done) => done({ cancel:!/^(app|data|blob|devtools|chrome):/.test(d.url) })); S.setPermissionRequestHandler((wc, what, done) => done(/^(pointerLock|fullscreen|keyboardLock)$/.test(what)));
  Menu.setApplicationMenu(process.platform === 'darwin' ? Menu.buildFromTemplate([{ role:'appMenu' }, { label:'Window', submenu:[{ role:'togglefullscreen' }, { role:'minimize' }] }]) : null); open();
});
