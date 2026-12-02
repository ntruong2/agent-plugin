"""A new move made of others, baked onto a set's mannequin as one clip - then drawn as any move is ("glb": "<it>#<name>" in "actions",
cut into pieces by "t0" and "t1").
    python compose.py SPEC.json PLAN.json NAME [--preview out.mp4]   -> <set>/mannequin/compose/NAME.glb (the mannequin's rig and the clip)

PLAN.json (paths beside it - a plan in skills/spritecast/motions reaches the bundled CC0 moves; motions/greet-thumbsup.json is one):
    {"clips": {"walk": {"src": "quaternius/UAL1_Standard.glb#Walk_Formal_Loop", "travel": "quaternius/UAL1_Standard_RM.glb#Walk_Formal_Loop"},
               "idle": {"src": "quaternius/UAL1_Standard.glb#Idle_Loop", "stance": 1.5},
               "yes":  {"src": "quaternius/UAL2_Standard.glb#Yes", "stance": 1.5},
               "wave": {"src": "robotexpressive/RobotExpressive.glb#Wave"}},
     "upright": [6, 10],
     "steps": [{"clip": "idle", "secs": 0.6}, {"clip": "walk", "secs": 3.0},
               {"clip": "walk", "secs": 1.3, "turn": [0, 38]}, {"clip": "idle", "secs": 0.8, "turn": [38, 45]},
               {"clip": "yes", "turn": 45}, {"clip": "idle", "secs": 1.2, "turn": 45},
               {"clip": "idle", "secs": 2.0, "arms": "wave", "arms_frames": [20, 31], "turn": 45}]}

- "clips": where each comes from - an FBX, a BVH, or a GLB's clip ("file#clip") - carried onto the mannequin by addclip.py, with its fixes:
  "stance" (the feet so many hip-widths apart, that clip's own) and the plan's "upright" ([spine°, neck and head°] straighter: every clip).
  "travel": the same clip WITH its root motion (Quaternius's *_RM.glb), to carry the body forward as it moves - its feet do not slide.
- "steps": the clips one after another, "blend" s blended between (0.25 by default - the plan's, or a step's own: a combo's cuts that start where
  the cut before ends, 0.05 - blended 0.25 s, half of a 0.43 s cut, the arms were averaged into crossed, twisted poses no body makes); "secs" (a looping clip's length here; a one-shot plays once), "turn":
  degrees toward the viewer (0: the way the walk goes; [a, b]: eased from a to b - a walk turning as it stops), "arms": another clip on the
  arms only (shoulders down), "arms_frames": [from, to] of it, looped - the robot's wave on a woman's standing body.
- "ground" (default true; a step's "ground": false keeps its own height - a leap; the action then "air": true): the body kept on the ground by its posed skin's lowest point, smoothed over ~4 frames (pinned every frame, it
  snapped up 2.4 % of the height as each foot came down - it stamped).
- A set drawn in a side view turned toward the viewer (45° by default) turns 45° to face it: "turn": 45 is facing the viewer there.
How long each step lasts and where it starts is printed - the times "t0" and "t1" of the actions cut from it."""
import base64, json, shutil, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import addclip as AC, browser as BROWSER   # noqa: E402

PAGE = r"""<!doctype html><html><head><meta charset="utf-8">
<script type="importmap">{"imports": {"three": "./vendor/three/three.module.js", "three/addons/": "./vendor/three/addons/"}}</script></head><body style="margin:0">
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
window.bake = async (url, steps, ground, BLEND = 0.25) => {
  const g = await new GLTFLoader().loadAsync(url), root = g.scene, clip = (n) => g.animations.find((a) => a.name === n);
  const bones = []; g.scene.traverse((o) => { if (o.isBone) bones.push(o); });
  let hips = null; const meshes = []; root.traverse((o) => { if (o.isBone && /(^|:)Hips$/.test(o.name) && !hips) hips = o; if (o.isSkinnedMesh) meshes.push(o); });
  const low = () => { let m = Infinity; for (const o of meshes) { o.skeleton.update(); o.computeBoundingBox(); m = Math.min(m, o.boundingBox.clone().applyMatrix4(o.matrixWorld).min.y); } return m; };
  root.updateMatrixWorld(true); for (const o of meshes) o.skeleton.pose(); root.updateMatrixWorld(true); const LOW0 = low();
  const ARM = /(Shoulder|Arm|ForeArm|Hand)/;
  // each travel clip's way forward, 30 a second, the body unturned at the origin
  const curve = (n) => { const c = clip(n), m = new THREE.AnimationMixer(root), a = m.clipAction(c); a.play(); const out = [];
    for (let i = 0; i <= Math.round(c.duration * 30); i++) { m.setTime(i / 30); root.updateMatrixWorld(true); out.push(hips.getWorldPosition(new THREE.Vector3()).z); }
    a.stop(); m.uncacheRoot(root); return out.map((v) => v - out[0]); };
  const segs = []; let T = 0;
  for (const s of steps) {
    let c = clip(s.clip); if (!c) throw new Error('no clip ' + s.clip);
    if (s.arms) { const A = s.arms_frames ? THREE.AnimationUtils.subclip(clip(s.arms), s.arms + '_part', s.arms_frames[0], s.arms_frames[1], 30) : clip(s.arms);
      const B = c.clone(); B.tracks = B.tracks.filter((t) => !ARM.test(t.name.split('.')[0])).concat(A.tracks.filter((t) => ARM.test(t.name.split('.')[0])).map((t) => t.clone()));
      B.name = s.clip + '+' + s.arms; B.duration = A.duration; c = B; }
    const loop = !!(s.loop ?? s.secs), d = s.secs ?? c.duration, cv = s.travel ? curve(s.travel) : null;
    segs.push({ ...s, c, loop, d, t0: T, cv, speed: cv && s.travel_loop ? cv[cv.length - 1] / clip(s.travel).duration : null }); T += d;
  }
  const N = Math.round(T * 30) + 1;
  const run = (gy, collect) => {
    const mx = new THREE.AnimationMixer(root); let cur = null, from = null, last = null, pt0 = 0, bl = 0, si = -1, base = 0, x = 0, lastX = 0, px = 0, pz = 0; const lows = [], frames = [];
    for (let i = 0; i < N; i++) {
      const t = i / 30; let k = segs.findIndex((s) => t >= s.t0 && t < s.t0 + s.d); if (k < 0) k = segs.length - 1; const s = segs[k];
      if (k !== si) { const a = mx.clipAction(s.c);          // (the same clip going on - a walk that turns: kept going, not started again)
        if (a !== cur) { if (cur) { cur.stop(); from = last; } pt0 = t; bl = s.blend ?? BLEND; a.reset(); a.setLoop(s.loop ? THREE.LoopRepeat : THREE.LoopOnce); a.clampWhenFinished = true; a.play(); cur = a; }
        if (si >= 0) base = x; si = k; }
      const lt = Math.min(t - s.t0, s.d);
      if (s.cv && s.speed === null) x = base + s.cv[Math.min(s.cv.length - 1, Math.round(lt * 30))]; else if (s.speed !== null) x = base + s.speed * lt;
      const tn = Array.isArray(s.turn) ? s.turn : [s.turn ?? (k ? (Array.isArray(segs[k - 1].turn) ? segs[k - 1].turn[1] : segs[k - 1].turn ?? 0) : 0)];
      const y0 = tn[0], y1 = tn.length > 1 ? tn[1] : y0, e = Math.min(1, lt / s.d), w = e * e * (3 - 2 * e), yaw = -(y0 + (y1 - y0) * w) * Math.PI / 180;
      const dx = x - lastX; lastX = x; px += dx * Math.sin(yaw); pz += dx * Math.cos(yaw);
      mx.update(i === 0 ? 0 : 1 / 30);
      // BLENDED BY HAND: each bone from the last pose of the clip before toward the new one (slerp) over "blend" s - one clip playing at a time.
      // (three's crossFadeTo, from a one-shot already finished, let the two weights sum to less than 1: the rest pose came in - she stood up
      //  straight between two cuts; blended 0.25 s, half of a 0.43 s cut, the arms were averaged into crossed, twisted poses)
      if (from) { const w = bl > 0 ? Math.min(1, (t - pt0) / bl) : 1; if (w >= 1) from = null;
        else { const e = w * w * (3 - 2 * w); for (const [n, q] of from.q) n.quaternion.slerp(q, 1 - e); hips.position.lerp(from.h, 1 - e); } }
      last = { q: bones.map((n) => [n, n.quaternion.clone()]), h: hips.position.clone() };
      root.rotation.y = yaw; root.position.set(px, 0, pz); root.updateMatrixWorld(true);
      if (gy) { root.position.y = gy[i]; root.updateMatrixWorld(true); } else if (ground) lows.push(s.ground === false ? 0 : LOW0 - low());          // ("ground": false - a leap: its own height)
      if (collect) {               // the pose for the clip: every bone's own turn, the body's turn and place folded into the hips
        const bones = {}; root.traverse((o) => { if (o.isBone) bones[o.name] = o.quaternion.toArray(); });
        const A = root.matrixWorld.clone().invert().multiply(hips.parent.matrixWorld), L = A.invert().multiply(hips.matrixWorld);
        const p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3(); L.decompose(p, q, sc); bones[hips.name] = q.toArray(); frames.push({ bones, hips: p.toArray() });
      }
    }
    mx.stopAllAction(); mx.uncacheRoot(root); return { lows, frames };
  };
  let gy = null;
  if (ground) { const raw = run(null, false).lows, K = 12, k = []; let s_ = 0; for (let j = -K; j <= K; j++) { const v = Math.exp(-0.5 * (j / 4) ** 2); k.push(v); s_ += v; }
    gy = raw.map((_, i) => { let v = 0; for (let j = -K; j <= K; j++) v += raw[Math.min(N - 1, Math.max(0, i + j))] * k[j + K] / s_; return v; }); }
  const { frames } = run(gy, true);
  return { frames, steps: segs.map((s) => ({ clip: s.clip, t0: +s.t0.toFixed(3), t1: +(s.t0 + s.d).toFixed(3) })), lift: gy ? Math.max(...gy.map(Math.abs)) : 0 };
};
window.ready = true;
</script></body></html>"""

PREVIEW = r"""<!doctype html><html><head><meta charset="utf-8">
<script type="importmap">{"imports": {"three": "./vendor/three/three.module.js", "three/addons/": "./vendor/three/addons/"}}</script></head><body style="margin:0">
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const W = 1280, H = 720, r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H); r.setPixelRatio(1); document.body.appendChild(r.domElement); r.outputColorSpace = THREE.SRGBColorSpace;
const sc = new THREE.Scene(); sc.background = new THREE.Color(0xf4f6f0); sc.add(new THREE.HemisphereLight(0xffffff, 0x8a8a80, 2.2)); const dl = new THREE.DirectionalLight(0xffffff, 1.6); dl.position.set(2, 4, 3); sc.add(dl);
const g = await new GLTFLoader().loadAsync('/asset/out.glb'), root = g.scene; root.rotation.y = Math.PI / 2; sc.add(root); root.traverse((o) => { if (o.isMesh) o.frustumCulled = false; });
const box = new THREE.Box3().setFromObject(root), hgt = box.max.y - box.min.y;
const fl = new THREE.Mesh(new THREE.PlaneGeometry(400, 40), new THREE.MeshLambertMaterial({ color: 0xdfe6d3 })); fl.rotation.x = -Math.PI / 2; fl.position.y = box.min.y; sc.add(fl);
for (let i = -100; i < 200; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.01 * hgt, 0.002, 0.6 * hgt), new THREE.MeshLambertMaterial({ color: 0xc2ccb2 })); m.position.set(i * hgt * 0.5, box.min.y + 0.001, 0); sc.add(m); }
let hips = null; root.traverse((o) => { if (o.isBone && /(^|:)Hips$/.test(o.name) && !hips) hips = o; });
const c = g.animations.find((a) => a.name === '%NAME%'), mx = new THREE.AnimationMixer(root), a = mx.clipAction(c); a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; a.play();
const cam = new THREE.PerspectiveCamera(30, W / H, 0.01, 1000); let camX = null; window.N = Math.round(c.duration * 30);
window.shot = (i) => { mx.setTime(i / 30); root.updateMatrixWorld(true); const hp = hips.getWorldPosition(new THREE.Vector3()); camX = camX === null ? hp.x : camX + (hp.x - camX) * 0.12;
  cam.position.set(camX, box.min.y + hgt * 0.75, hgt * 3.4); cam.lookAt(camX, box.min.y + hgt * 0.62, 0); r.render(sc, cam); return r.domElement.toDataURL('image/png'); };
window.ready = true;
</script></body></html>"""


def page(html, files, fn):
    from playwright.sync_api import sync_playwright
    def serve(route):
        p = route.request.url.split('spritecast.local/', 1)[1]
        if p == 'page.html': return route.fulfill(body=html, content_type='text/html')
        if p.startswith('asset/'): return route.fulfill(path=str(files[p[6:]]), content_type='model/gltf-binary')
        f = (HERE / p).resolve()
        if not f.exists(): return route.abort()
        route.fulfill(path=str(f), content_type='text/javascript')
    with sync_playwright() as pw:
        br = BROWSER.launch(pw); pg = br.new_page(viewport={'width': 1280, 'height': 720}); logs = []; pg.on('pageerror', lambda e: logs.append(str(e)))
        pg.route('http://spritecast.local/**', serve); pg.goto('http://spritecast.local/page.html')
        try: pg.wait_for_function('window.ready === true', timeout=60000); return fn(pg)
        except Exception as e: sys.exit(f'compose: {e}\n' + '\n'.join(logs[-6:]))
        finally: br.close()


def main():
    spec, plan_f, name = sys.argv[1:4]; plan_f = Path(plan_f).resolve(); P = json.loads(plan_f.read_text()); at = plan_f.parent
    sp = Path(spec).resolve(); s = json.loads(sp.read_text()); d = sp.parent / s['name']
    rig = d / 'mannequin-rig.glb'
    if not rig.exists(): sys.exit(f'compose: {rig} is not there - `creature.py mannequin {sp.name}` makes it')
    out_d = d / 'mannequin/compose'; out_d.mkdir(parents=True, exist_ok=True); work = out_d / f'{name}-clips.glb'; cur = rig
    up = P.get('upright')
    for k, c in P['clips'].items():          # every clip onto the mannequin, its fixes laid on as it is carried
        for nm, src, fx in [(k, c['src'], {'upright': up, 'stance': c.get('stance')}), (k + '_travel', c.get('travel'), {})]:
            if not src: continue
            f, _, cn = src.partition('#'); f = (at / f).resolve()
            r = AC.retarget(cur, f, clip=cn or None, fix={a: b for a, b in fx.items() if b} or None); AC.write(cur, work, nm, r); cur = work
            print(f'  {nm}: {src} carried ({r["duration"]:.2f} s)' + (' - ' + ', '.join(f'{a} {b}' for a, b in fx.items() if b) if any(fx.values()) else ''))
    steps = [dict(st, travel=(st['clip'] + '_travel') if P['clips'][st['clip']].get('travel') else None,
                  travel_loop=bool(st.get('secs'))) for st in P['steps']]
    res = page(PAGE, {'clips.glb': work}, lambda pg: pg.evaluate('([u, s, g, b]) => window.bake(u, s, g, b)', ['http://spritecast.local/asset/clips.glb', steps, P.get('ground', True), P.get('blend', 0.25)]))
    fr = res['frames']; bn = list(fr[0]['bones'])
    r = {'duration': (len(fr) - 1) / 30, 'n': len(fr), 'bones': {b: [v for f in fr for v in f['bones'][b]] for b in bn}, 'hips': [v for f in fr for v in f['hips']]}
    out = out_d / f'{name}.glb'; AC.write(rig, out, name, r)
    print(f'compose: {out}  "{name}" {r["duration"]:.2f} s - in "actions": "glb": "{out}#{name}", cut by "t0"/"t1":')
    for st in res['steps']: print(f'    {st["clip"]:14s} {st["t0"]:6.2f} - {st["t1"]:6.2f} s')
    if '--preview' in sys.argv:
        mp4 = Path(sys.argv[sys.argv.index('--preview') + 1]).resolve(); FR = mp4.with_suffix(''); shutil.rmtree(FR, ignore_errors=True); FR.mkdir(parents=True)
        def shots(pg):
            for i in range(pg.evaluate('window.N')): (FR / f'{i:04d}.png').write_bytes(base64.b64decode(pg.evaluate(f'window.shot({i})').split(',', 1)[1]))
        page(PREVIEW.replace('%NAME%', name), {'out.glb': out}, shots)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', str(FR / '%04d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', str(mp4)], check=True)
        shutil.rmtree(FR); print(f'compose: preview {mp4} (the mannequin from the side)')


if __name__ == '__main__':
    main()
