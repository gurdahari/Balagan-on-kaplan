// The program around the game: one window, files through an own address (app://game), no Node and no network inside the page.
// The game lies either in the folder `game` next to this file (full version) or comes from the open site at the first start and is renewed later (load.cjs). Only this main process may ask, and only that one address.
const { app, BrowserWindow, protocol, session, shell, Menu } = require('electron'); const { existsSync, writeFileSync, promises:{ readFile } } = require('fs'), { join, normalize, extname, sep } = require('path'), { Store, nap } = require('./load.cjs');
const ORIGIN = 'app://game', SITE = (process.env.GTA_SITE || 'https://gurdahari.github.io/gta-tel-aviv/').replace(/\/*$/, '/'), ROOT = join(__dirname, 'game'), FULL = existsSync(join(ROOT, 'index.html')), TEST = !!(process.env.GTA_TEST || process.env.GTA_SITE), say = (...a) => { if (TEST) console.log('[gta]', ...a); };
const TYPES = { '.html':'text/html; charset=utf-8', '.js':'text/javascript; charset=utf-8', '.mjs':'text/javascript; charset=utf-8', '.css':'text/css; charset=utf-8', '.json':'application/json; charset=utf-8', '.wasm':'application/wasm', '.webp':'image/webp', '.png':'image/png', '.jpg':'image/jpeg', '.svg':'image/svg+xml', '.mp3':'audio/mpeg', '.ogg':'audio/ogg', '.opus':'audio/ogg', '.wav':'audio/wav', '.woff2':'font/woff2', '.ttf':'font/ttf', '.txt':'text/plain; charset=utf-8' };
app.setName('GTA TEL AVIV'); const FIRST = app.requestSingleInstanceLock(); if (!FIRST) app.quit();
protocol.registerSchemesAsPrivileged([{ scheme:'app', privileges:{ standard:true, secure:true, supportFetchAPI:true, stream:true, codeCache:true } }]);
app.commandLine.appendSwitch('ignore-gpu-blocklist'); // old graphics chips are allowed to try
app.commandLine.appendSwitch('force_high_performance_gpu'); // laptops with two graphics chips take the fast one
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
for (const s of ['disable-background-networking', 'disable-component-update', 'disable-domain-reliability', 'no-pings']) app.commandLine.appendSwitch(s); // Chromium itself never talks to the network
let win = null, splash = null, store = null, again = null; const show = { s:'ask', done:0, all:0 }; // show = what the loading page says
/** a file of the full version */
const here = p => { const f = normalize(join(ROOT, p)); return f.startsWith(ROOT+sep) ? readFile(f).catch(() => null) : null; };
/** app://load = the loading page, its question "how far?" and its button; app://game = one file of the game, Range requests for sound */
async function serve(req) {
  let u, p; try { u = new URL(req.url); p = decodeURIComponent(u.pathname).slice(1); } catch { return new Response('', { status:400 }); } if (!p || p.endsWith('/')) p += 'index.html'; let b = null;
  if (u.host === 'load') { if (p === 'state') return Response.json(show); if (p === 'again') { again?.(); return new Response('ok'); } if (/^[\w-]+\.(html|woff2)$/.test(p)) b = await readFile(join(__dirname, 'load', p)).catch(() => null); }
  else if (u.host === 'game') b = await (FULL ? here(p) : store?.now ? store.read(p) : null);
  if (!b) return new Response('', { status:404 }); const n = b.length, h = { 'content-type':TYPES[extname(p).toLowerCase()] || 'application/octet-stream', 'accept-ranges':'bytes', 'cache-control':'no-cache' }, r = /^bytes=(\d*)-(\d*)$/.exec(req.headers.get('range') || '');
  if (r && (r[1] || r[2])) { const a = r[1] ? +r[1] : Math.max(0, n-+r[2]), z = r[1] && r[2] ? Math.min(+r[2], n-1) : n-1; if (a > z) return new Response('', { status:416, headers:{ 'content-range':`bytes */${n}` } }); return new Response(b.subarray(a, z+1), { status:206, headers:{ ...h, 'content-length':String(z-a+1), 'content-range':`bytes ${a}-${z}/${n}` } }); }
  return new Response(b, { headers:{ ...h, 'content-length':String(n) } });
}
/** a window without Node; links go to the browser of the computer */
function view(o, origin) {
  const w = new BrowserWindow({ show:false, backgroundColor:'#101418', title:'GTA TEL AVIV', autoHideMenuBar:true, icon:process.platform === 'linux' ? join(__dirname, 'icon.png') : undefined, webPreferences:{ contextIsolation:true, nodeIntegration:false, sandbox:true, backgroundThrottling:true, spellcheck:false }, ...o }); w.on('page-title-updated', e => e.preventDefault());
  w.webContents.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action:'deny' }; }); w.webContents.on('will-navigate', (e, url) => { if (!url.startsWith(origin+'/')) e.preventDefault(); }); return w;
}
function open() {
  win = view({ width:1280, height:720, minWidth:800, minHeight:450 }, ORIGIN); win.once('ready-to-show', () => { win.maximize(); win.show(); win.focus(); splash?.destroy(); }); win.on('closed', () => { win = null; });
  win.webContents.on('before-input-event', (e, k) => { if (k.type !== 'keyDown') return; const full = k.key === 'F11' || k.key === 'Enter' && k.alt || process.platform === 'darwin' && k.key.toLowerCase() === 'f' && k.meta && k.control; if (full) { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); } else if (process.env.GTA_DEV && k.key === 'F12') win.webContents.toggleDevTools(); else if ((k.control || k.meta) && /^[rw+=-]$/i.test(k.key) || k.key === 'F5') e.preventDefault(); }); // Ctrl is a key of the game: no reload, no closing, no zoom by accident
  if (process.env.GTA_TEST) test(win); win.loadURL(ORIGIN+'/index.html'+(process.env.GTA_QUERY ? '?'+process.env.GTA_QUERY : ''));
}
/** first start, or files are missing: a small window shows how the game is loaded; after a break it goes on by itself or with the button */
async function install() {
  const w = splash = view({ width:640, height:380, useContentSize:true, resizable:false, maximizable:false, fullscreenable:false }, 'app://load'), t0 = Date.now(); let t = 0; w.once('ready-to-show', () => w.show()); w.on('closed', () => { splash = null; }); w.loadURL('app://load/');
  for (;;) try {
    const p = await store.look(); show.all = p.bytes; show.s = 'load'; await store.load(p, 12, n => { show.done = n; if (Date.now()-t > 200 && splash) { t = Date.now(); w.setProgressBar(n/p.bytes); } }); await store.use(p, true); show.s = 'go'; say('loaded', p.version, p.files.size, 'files', p.bytes, 'bytes', Date.now()-t0, 'ms'); break;
  } catch (e) { Object.assign(show, { s:e.why || 'disk', mb:e.mb, note:e.message }); say('stopped', show.s, e.message, show.done, 'bytes', Date.now()-t0, 'ms'); await Promise.race([nap(10000), new Promise(r => { again = () => { show.s = 'ask'; r(); }; })]); again = null; if (!splash) return; }
  if (splash) open();
}
/** every start with internet: what is new is loaded beside the running version and used from the next start */
async function renew() { for (let k = 0; k < 3; k++) { try { say('renewed', await store.renew(2)); return; } catch (e) { say('not renewed', e.why, e.message); if (e.why === 'old') return win?.setTitle('GTA TEL AVIV · יש תוכנה חדשה להורדה · a new program is ready: github.com/gurdahari/gta-tel-aviv'); } await nap(300000); } }
/** GTA_TEST=file.png: waits until the game is ready, takes a picture and ends (for the build script) */
function test(w) { const errs = []; w.webContents.on('console-message', e => { const m = e.message ?? ''; if ((e.level === 'error' || e.level === 3) && errs.length < 9) errs.push(String(m).slice(0, 200)); }); const t0 = Date.now(), look = async () => { const s = await w.webContents.executeJavaScript('window.game ? [game.state, !!game.ready, location.origin] : null').catch(() => null); if (s?.[1] || Date.now()-t0 > 240000) { if (s?.[1]) { await nap(4000); await w.webContents.executeJavaScript('game.begin()').catch(e => errs.push(String(e))); await nap(9000); s.push(await w.webContents.executeJavaScript('[game.state, Math.round(game.time), game.people.list.length]').catch(() => 0)); } const i = await w.webContents.capturePage(); writeFileSync(process.env.GTA_TEST, i.toPNG()); console.log(JSON.stringify({ s, ms:Date.now()-t0, errs })); app.exit(s?.[1] ? 0 : 1); } else setTimeout(look, 500); }; w.webContents.once('did-finish-load', () => setTimeout(look, 500)); }
app.on('second-instance', () => { const w = win || splash; if (w) { if (w.isMinimized()) w.restore(); w.focus(); } });
app.on('window-all-closed', () => app.quit()); app.on('activate', () => { if (!win && !splash && (FULL || store?.now)) open(); });
if (FIRST) app.whenReady().then(() => {
  protocol.handle('app', serve); const S = session.defaultSession; S.setSpellCheckerEnabled(false); S.setSpellCheckerLanguages?.([]); S.webRequest.onBeforeRequest((d, done) => done({ cancel:!/^(app|data|blob|devtools|chrome):/.test(d.url) })); S.setPermissionRequestHandler((wc, what, done) => done(/^(pointerLock|fullscreen|keyboardLock)$/.test(what)));
  Menu.setApplicationMenu(process.platform === 'darwin' ? Menu.buildFromTemplate([{ role:'appMenu' }, { label:'Window', submenu:[{ role:'togglefullscreen' }, { role:'minimize' }] }]) : null); if (FULL) return open();
  const net = session.fromPartition('site', { cache:false }); net.webRequest.onBeforeRequest((d, done) => done({ cancel:!d.url.startsWith(SITE) })); net.setUserAgent('GTA-TEL-AVIV/'+app.getVersion(), 'he'); app.configureHostResolver({ secureDnsMode:'off' }); // a second lock: whatever goes wrong, nothing but the game's own site is asked, and it learns nothing about the computer
  store = new Store(join(app.getPath('userData'), 'game'), SITE, (u, o) => net.fetch(u, o), app.getVersion()); if (store.open()) { say('installed', store.now.version); open(); setTimeout(renew, process.env.GTA_SITE ? 1000 : 10000); } else install();
});
