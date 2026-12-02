"""A held thing's own points, set by hand: where a gun's bullet leaves it (its "muzzle"), clicked on its model seen from the side and nudged
a pixel at a time, a shot's flash shown there as it will be drawn. Saved beside the model as <name>.json - read when the thing is held.
    python propedit.py [props/pistol.glb] [--port 8800] [--no-open]
In bodyedit.py too: its "Prop points" button, for a set whose moves hold a 3D model ("hold": {"model": ...}).
A local page (a server on 127.0.0.1): click to put the muzzle, the arrow keys move it 1 px (Shift: 10), the wheel zooms, Save writes it.
The model's axes: "forward" (where it points, "+z" - Tripo's) and "down" (toward its grip's end, "-y"), kept in the same file."""
import argparse, json, sys, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
HERE = Path(__file__).resolve().parent; PROPS = HERE.parent / 'props'; FX = HERE.parent / 'effects/smooth'

PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Prop points</title>
<style>
:root { --bg: #f4f4f1; --fg: #1e2228; --muted: #6a7280; --line: #d8dce2; --accent: #2457d6; --card: #ffffff; }
@media (prefers-color-scheme: dark) { :root { --bg: #17191d; --fg: #e8eaee; --muted: #9aa3ae; --line: #2c3138; --accent: #7aa2ff; --card: #20242a; } }
body { margin: 0; background: var(--bg); color: var(--fg); font: 14px system-ui, sans-serif; }
header { display: flex; gap: 12px; align-items: center; padding: 10px 16px; border-bottom: 1px solid var(--line); flex-wrap: wrap; }
h1 { font-size: 16px; margin: 0; } .hint { color: var(--muted); font-size: 13px; }
main { display: flex; gap: 16px; padding: 16px; align-items: flex-start; }
#stage { position: relative; background: var(--card); border: 1px solid var(--line); border-radius: 8px; overflow: auto; max-width: min(900px, calc(100vw - 340px)); max-height: calc(100vh - 110px); cursor: crosshair; }
#stage > div { position: relative; }
#stage canvas { display: block; } #ov { position: absolute; left: 0; top: 0; pointer-events: none; }
aside { min-width: 260px; max-width: 340px; display: flex; flex-direction: column; gap: 10px; }
button, select { font: inherit; padding: 6px 12px; border-radius: 6px; border: 1px solid var(--line); background: var(--card); color: var(--fg); cursor: pointer; }
button.main { background: var(--accent); border-color: var(--accent); color: #fff; }
code { background: var(--card); padding: 2px 6px; border-radius: 4px; border: 1px solid var(--line); }
label { display: flex; gap: 8px; align-items: center; }
</style></head><body>
<header><h1 data-i="title"></h1><span class="hint" data-i="help"></span>
<select id="lang" style="margin-left:auto" aria-label="language"><option value="en">English</option><option value="ko">한국어</option><option value="ja">日本語</option><option value="es">Español</option><option value="pt">Português</option><option value="zh">中文</option></select></header>
<main><div id="stage"><div><canvas id="cv"></canvas><canvas id="ov"></canvas></div></div>
<aside>
  <div><b data-i="file"></b> <code id="file"></code></div>
  <div><b data-i="muzzle"></b> <code id="pt">-</code></div>
  <div class="hint" data-i="keys"></div>
  <label><input type="checkbox" id="flash" checked> <span data-i="showflash"></span></label>
  <label><span data-i="flashsize"></span> <input type="range" id="fsize" min="20" max="400" value="140"></label>
  <label><span data-i="zoom"></span> <select id="zoom"><option selected>1</option><option>1.5</option><option>2</option><option>3</option><option>4</option></select></label>
  <div style="display:flex;gap:8px"><button class="main" id="save" data-i="save"></button><button id="reset" data-i="reset"></button></div>
  <div class="hint" id="msg"></div>
</aside></main>
<script type="importmap">{"imports": {"three": "./vendor/three/three.module.js", "three/addons/": "./vendor/three/addons/"}}</script>
<script type="module">
import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const I18N = %I18N%; let LANG = (() => { try { return localStorage.getItem('propedit-lang'); } catch (e) { return null; } })() || ((navigator.language || 'en').slice(0, 2) in I18N ? (navigator.language || 'en').slice(0, 2) : 'en');
const t = (k) => (I18N[LANG] || I18N.en)[k] ?? I18N.en[k] ?? k; const $ = (id) => document.getElementById(id);
function words() { document.documentElement.lang = LANG; document.title = t('title'); for (const el of document.querySelectorAll('[data-i]')) el.textContent = t(el.dataset.i); }
$('lang').value = LANG; words(); $('lang').onchange = () => { LANG = $('lang').value; try { localStorage.setItem('propedit-lang', LANG); } catch (e) {} words(); };
const info = await (await fetch('%BASE%api/prop')).json(); $('file').textContent = info.name;
const axis = (s) => { const v = new THREE.Vector3(); v[s[1]] = s[0] === '-' ? -1 : 1; return v; };
let own = info.json || {}; const F = axis(own.forward || '+z'), D = axis(own.down || '-y');
const g = await new GLTFLoader().loadAsync('%BASE%asset/model.glb'), model = g.scene; model.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(model);
const flashImg = await new Promise((ok) => { const im = new Image(); im.onload = () => ok(im); im.src = '%BASE%asset/muzzle.png'; });
const W = 900, H = 600, PAD = 40; let Z = 1; const r = new THREE.WebGLRenderer({ canvas: $('cv'), antialias: true, preserveDrawingBuffer: true }); r.outputColorSpace = THREE.SRGBColorSpace;
const sc = new THREE.Scene(); sc.background = new THREE.Color(0xffffff); sc.add(new THREE.HemisphereLight(0xffffff, 0x777777, 2.6)); const dl = new THREE.DirectionalLight(0xffffff, 1.4); dl.position.set(3, 2, 1); sc.add(dl); sc.add(model);
// seen from the side: the camera on the axis that is neither forward nor down (X = D x F), looking back; the picture's right and up in model axes
const X = new THREE.Vector3().crossVectors(D, F), up = D.clone().negate(), rightv = new THREE.Vector3().crossVectors(up, X).negate();
const c = box.getCenter(new THREE.Vector3()), size = box.getSize(new THREE.Vector3());
const ext = (v) => Math.abs(size.dot(new THREE.Vector3(Math.abs(v.x), Math.abs(v.y), Math.abs(v.z))));
let s = 1, cam = null;
function layout() {
  const w = W * Z, h = H * Z; r.setSize(w, h); r.setPixelRatio(1); $('ov').width = w; $('ov').height = h; $('ov').style.width = w + 'px'; $('ov').style.height = h + 'px';
  s = Math.min((w - 2 * PAD * Z) / ext(rightv), (h - 2 * PAD * Z) / ext(up)); const hw = w / 2 / s, hh = h / 2 / s;
  cam = new THREE.OrthographicCamera(-hw, hw, hh, -hh, 0.001, 100); cam.position.copy(c).addScaledVector(X, Math.max(size.x, size.y, size.z) * 3); cam.up.copy(up); cam.lookAt(c); cam.updateMatrixWorld(true);
  r.render(sc, cam); draw();
}
const toPx = (p) => { const q = p.clone().project(cam); return [(q.x + 1) / 2 * W * Z, (1 - q.y) / 2 * H * Z]; };
const fromPx = (x, y) => { const v = new THREE.Vector3(x / (W * Z) * 2 - 1, 1 - y / (H * Z) * 2, 0).unproject(cam); const d = v.sub(c).dot(X); return v.addScaledVector(X, -d); };   // (on the model's middle plane)
const saved = own.muzzle ? new THREE.Vector3(...own.muzzle) : null; let M = saved ? saved.clone() : null;
function draw() {
  const o = $('ov').getContext('2d'); o.clearRect(0, 0, o.canvas.width, o.canvas.height);
  if (!M) { $('pt').textContent = '-'; return; }
  const [x, y] = toPx(M);
  if ($('flash').checked) {          // the flash as it will be drawn: its picture pointing up from its bottom middle, turned along "forward"
    const tip = toPx(M.clone().add(F)), ang = Math.atan2(tip[1] - y, tip[0] - x) + Math.PI / 2, sz = +$('fsize').value * Z;
    o.save(); o.translate(x, y); o.rotate(ang); o.globalAlpha = 0.85; o.drawImage(flashImg, 0, 0, flashImg.width / 5, flashImg.height, -sz / 2, -sz, sz, sz); o.restore();
  }
  o.strokeStyle = '#e0245e'; o.lineWidth = 2; o.beginPath(); o.arc(x, y, 7, 0, 6.283); o.stroke(); o.beginPath(); o.moveTo(x - 14, y); o.lineTo(x + 14, y); o.moveTo(x, y - 14); o.lineTo(x, y + 14); o.stroke();
  $('pt').textContent = M.toArray().map((v) => v.toFixed(4)).join(', ');
}
$('cv').addEventListener('click', (e) => { const b = $('cv').getBoundingClientRect(); M = fromPx(e.clientX - b.left, e.clientY - b.top); draw(); });
window.addEventListener('keydown', (e) => {
  if (!M || !['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(e.key)) return; e.preventDefault();
  const step = (e.shiftKey ? 10 : 1) / s, d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key];
  M.addScaledVector(rightv, d[0] * step).addScaledVector(up, d[1] * step); draw();
});
$('stage').addEventListener('wheel', (e) => { e.preventDefault(); const zs = [1, 1.5, 2, 3, 4]; let i = zs.indexOf(Z) + (e.deltaY < 0 ? 1 : -1); i = Math.max(0, Math.min(zs.length - 1, i)); Z = zs[i]; $('zoom').value = String(Z); layout(); }, { passive: false });
$('zoom').onchange = () => { Z = +$('zoom').value; layout(); }; $('flash').onchange = draw; $('fsize').oninput = draw;
$('reset').onclick = () => { M = saved ? saved.clone() : null; draw(); };
$('save').onclick = async () => { if (!M) return; const res = await (await fetch('%BASE%api/save', { method: 'POST', body: JSON.stringify({ muzzle: M.toArray().map((v) => +v.toFixed(4)) }) })).json(); $('msg').textContent = t('saved') + res.saved; };
layout();
</script></body></html>"""

I18N = {
    'en': {'title': 'Prop points', 'help': 'Click where the bullet leaves the gun; arrow keys nudge it, Save keeps it.', 'file': 'Model', 'muzzle': 'Muzzle (model axes)',
           'keys': 'Arrow keys: 1 px · Shift + arrow: 10 px · wheel: zoom', 'showflash': 'Show the flash', 'flashsize': 'Flash size', 'zoom': 'Zoom', 'save': 'Save',
           'reset': 'Back to saved', 'saved': 'Saved: '},
    'ko': {'title': '소품 위치 편집', 'help': '총알이 나오는 곳을 클릭하세요. 방향키로 조금씩 옮기고, 저장하면 기록돼요.', 'file': '모델', 'muzzle': '총구 (모델 좌표)',
           'keys': '방향키: 1px · Shift + 방향키: 10px · 휠: 확대', 'showflash': '총구 화염 보기', 'flashsize': '화염 크기', 'zoom': '확대', 'save': '저장',
           'reset': '저장된 값으로', 'saved': '저장됨: '},
    'ja': {'title': '小道具の位置', 'help': '弾が出る所をクリック。矢印キーで少しずつ動かし、保存で記録します。', 'file': 'モデル', 'muzzle': '銃口(モデル座標)',
           'keys': '矢印キー: 1px · Shift + 矢印: 10px · ホイール: 拡大', 'showflash': '発射炎を表示', 'flashsize': '炎の大きさ', 'zoom': '拡大', 'save': '保存',
           'reset': '保存した値に戻す', 'saved': '保存しました: '},
    'es': {'title': 'Puntos del objeto', 'help': 'Haz clic donde sale la bala; las flechas lo mueven, Guardar lo conserva.', 'file': 'Modelo', 'muzzle': 'Boca (ejes del modelo)',
           'keys': 'Flechas: 1 px · Mayús + flecha: 10 px · rueda: zoom', 'showflash': 'Ver el fogonazo', 'flashsize': 'Tamaño del fogonazo', 'zoom': 'Zoom', 'save': 'Guardar',
           'reset': 'Volver a lo guardado', 'saved': 'Guardado: '},
    'pt': {'title': 'Pontos do objeto', 'help': 'Clique onde a bala sai; as setas movem, Salvar guarda.', 'file': 'Modelo', 'muzzle': 'Boca (eixos do modelo)',
           'keys': 'Setas: 1 px · Shift + seta: 10 px · roda: zoom', 'showflash': 'Mostrar o clarão', 'flashsize': 'Tamanho do clarão', 'zoom': 'Zoom', 'save': 'Salvar',
           'reset': 'Voltar ao salvo', 'saved': 'Salvo: '},
    'zh': {'title': '道具位置', 'help': '点击子弹射出的位置;方向键微调,保存后记录。', 'file': '模型', 'muzzle': '枪口(模型坐标)',
           'keys': '方向键: 1px · Shift + 方向键: 10px · 滚轮: 缩放', 'showflash': '显示枪口火焰', 'flashsize': '火焰大小', 'zoom': '缩放', 'save': '保存',
           'reset': '回到已保存', 'saved': '已保存: '},
}


def page(base='/'):
    """the page, its requests under `base` (the body editor serves it at /prop/)"""
    return PAGE.replace('%I18N%', json.dumps(I18N, ensure_ascii=False)).replace('%BASE%', base)


def get(path, glb):
    """a GET under the page's base (path without it) -> (bytes, type) or None"""
    side = glb.with_suffix('.json')
    if path == 'api/prop': return json.dumps({'name': glb.name, 'json': json.loads(side.read_text()) if side.exists() else {}}).encode(), 'application/json'
    if path == 'asset/model.glb': return glb.read_bytes(), 'model/gltf-binary'
    if path == 'asset/muzzle.png': return (FX / 'muzzle.png').read_bytes(), 'image/png'
    f = (HERE / path).resolve()
    if HERE in f.parents and f.exists(): return f.read_bytes(), 'text/javascript'
    return None


def save(glb, q):
    """the muzzle as set -> <model>.json beside the model (its axes kept) -> where"""
    side = glb.with_suffix('.json'); j = json.loads(side.read_text()) if side.exists() else {'forward': '+z', 'down': '-y'}
    j['muzzle'] = q['muzzle']; side.write_text(json.dumps(j, indent=1)); return str(side)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('model', nargs='?', default=str(PROPS / 'pistol.glb')); ap.add_argument('--port', type=int, default=8800); ap.add_argument('--no-open', action='store_true')
    a = ap.parse_args(); glb = Path(a.model).resolve()
    if not glb.exists(): sys.exit(f'propedit: {glb} is not there')
    side = glb.with_suffix('.json')
    class H(BaseHTTPRequestHandler):
        def log_message(self, *x): pass
        def send(self, body, ct='application/json', code=200):
            b = body if isinstance(body, bytes) else body.encode(); self.send_response(code); self.send_header('Content-Type', ct); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            p = self.path.split('?')[0]
            if p == '/': return self.send(page('/'), 'text/html; charset=utf-8')
            r = get(p.lstrip('/'), glb)
            if r: return self.send(*r)
            self.send('', code=404)
        def do_POST(self):
            q = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))) or b'{}')
            if self.path == '/api/save': return self.send(json.dumps({'saved': save(glb, q)}))
            self.send('{}', code=404)
    srv = ThreadingHTTPServer(('127.0.0.1', a.port), H); url = f'http://127.0.0.1:{a.port}/'
    print(f'propedit: {url}  ({glb.name}; saved to {side.name}) - Ctrl+C to stop')
    if not a.no_open: webbrowser.open(url)
    try: srv.serve_forever()
    except KeyboardInterrupt: pass


if __name__ == '__main__':
    main()
