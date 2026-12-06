"""headedit: a character's head size set by hand, facing by facing - and the neck line it is scaled about, frame by frame.

    python headedit.py CHAR.json [--ref OTHER/out] [--port 8797] [--no-open]

A page on 127.0.0.1 (charpipe.py characters): each facing's standing view and its walk frames in a row, as `finish` left them before
"head_fit" (frames/prefit/), each with its neck line dashed - under the chin found in it (MediaPipe's landmark 152), or where no face shows
at its facing's soles-to-chin height (frames/prefit/necks.json). Per facing: the walk's head, the standing view's head, the neck line moved
for every walk frame, and the taper under it; per frame: drag its neck line. The walk plays beside, the head scaled as the game will have it
(the same arithmetic as charlib.rescale_head), and --ref another character's finished set (its out/ folder) at the same height, the feet
on one line.

Save writes "head_fit" ({facing: {"walk": c, "idle": c}}) and "neck_offsets" ({facing: {"all": px, "walk": [px a frame], "idle": px,
"band": k}}, px at the frames' own size) into the spec and runs `charpipe.py headfit` (free): the prefit frames with them laid on, packed
into out/. A facing flipped or mixed from its pair (`mirror`, `mix`) takes the whole `finish` instead.

A character drawn on the mannequin (creature.py, seen from above) is read too: its walks as they are now, the heads saved as changes of
bodyedit.py's (out/walk-<facing>-edits.json - creature.py's `cut` lays them on again), the strip and the export made again; its standing picture is
one of the walk's frames and takes that frame's head (the standing slider has nothing to set there).
The page is on THIS machine (127.0.0.1): from another computer, forward the port (ssh -L 8797:127.0.0.1:8797 ...)."""
import argparse, base64, io, json, subprocess, sys, webbrowser, http.server
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import charlib as CL   # noqa: E402

PAGE = HERE / 'headedit.html'
DIRS = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']
VIEW = 520          # the page's frames: the facing's box made this many px tall


def png64(im):
    b = io.BytesIO(); im.save(b, 'PNG'); return base64.b64encode(b.getvalue()).decode()


def figure(im):
    """charlib.rescale_head's own measure of the figure: (top, height), the thin (a blade, a strand) taken off first"""
    a = np.asarray(im).astype(float); m_ = a.copy(); w_ = max(3, round(0.035 * a.shape[0]))
    m_[~ndimage.binary_opening(a[..., 3] > 128, structure=np.ones((w_, w_))), 3] = 0
    return CL._figure(m_)


def head_cols(im, t, H, yn):
    """the head's columns as rescale_head finds them for a neck at row yn: (first, last, middle)"""
    a = np.asarray(im); hb = a[int(t):int(yn), :, 3] > 100
    op = ndimage.binary_opening(hb, structure=np.ones((1, max(3, int(0.04 * H)))))
    lab, nl = ndimage.label(op.any(0)); cols = np.nonzero(hb.any(0))[0]
    if nl: big = max(range(1, nl + 1), key=lambda k: op[:, lab == k].sum()); cols = np.nonzero(lab == big)[0]
    if not len(cols): return 0.0, float(a.shape[1] - 1), a.shape[1] / 2
    return float(cols[0]), float(cols[-1]), float(cols.mean())


class Character:
    def __init__(self, spec):
        self.spec = spec; self.s = json.loads(spec.read_text()); self.d = spec.parent / self.s['name']; self.pd = self.d / 'frames/prefit'
        if not (self.pd / 'necks.json').exists():
            sys.exit(f'headedit: {self.pd / "necks.json"} is not there - run `charpipe.py finish {spec}` once (it keeps the frames before "head_fit" there)')
        self.n = int(self.s.get('frames', 8)); self.cache = {}

    def facings(self):
        return [x for x in DIRS if (self.pd / f'walk-{x}-0.png').exists() or (self.pd / f'idle-{x}.png').exists()]

    def facing(self, x):
        """the facing's pictures cut to one box (the same for all, so the feet stay on one line), made VIEW px tall, with what the page needs
        to scale each head as rescale_head does: the figure's top and height, the neck found, the head's columns - in the box's px"""
        if x in self.cache: return self.cache[x]
        nk = json.loads((self.pd / 'necks.json').read_text())
        keys = ([f'idle-{x}'] if (self.pd / f'idle-{x}.png').exists() else []) + [f'walk-{x}-{k}' for k in range(self.n) if (self.pd / f'walk-{x}-{k}.png').exists()]
        ims = {k: Image.open(self.pd / f'{k}.png').convert('RGBA') for k in keys}
        boxes = [im.getbbox() for im in ims.values() if im.getbbox()]
        x0, y0, x1, y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
        Hf = y1 - y0; pad = int(0.22 * Hf); side = int(0.12 * Hf); W0, H0 = next(iter(ims.values())).size
        box = (max(0, x0 - side), max(0, y0 - pad), min(W0, x1 + side), min(H0, y1 + int(0.03 * Hf)))
        q = VIEW / (box[3] - box[1]); out = []
        for k, im in ims.items():
            t, H = figure(im); yn = nk.get(k)
            if yn is None: yn = CL.neck_row(im, self.s.get('neck', 0.16), (nk.get('share') or {}).get(x))
            c0, c1, xc = head_cols(im, t, H, yn)
            c = im.crop(box); c = c.resize((max(1, round(c.width * q)), VIEW), Image.LANCZOS)
            bx, by = box[0], box[1]
            out.append({'key': k, 'kind': 'idle' if k.startswith('idle') else 'walk', 'frame': -1 if k.startswith('idle') else int(k.rsplit('-', 1)[1]),
                        'img': png64(c), 'w': c.width, 'h': c.height, 't': (t - by) * q, 'H': H * q, 'yn': (float(yn) - by) * q,
                        'c0': (c0 - bx) * q, 'c1': (c1 - bx) * q, 'xc': (xc - bx) * q,
                        'sole': ((im.getbbox() or box)[3] - by) * q})
        r = {'facing': x, 'q': q, 'frames': out}; self.cache[x] = r; return r

    def save(self, fit, offsets):
        s = json.loads(self.spec.read_text())
        s['head_fit'] = {x: {k: round(float(v), 3) for k, v in f.items()} for x, f in fit.items() if any(abs(float(v) - 1) > 0.004 for v in f.values())}
        no = {}
        for x, o in offsets.items():
            e = {}
            if abs(float(o.get('all', 0))) >= 0.5: e['all'] = round(float(o['all']), 1)
            w = [round(float(v), 1) for v in (o.get('walk') or [])]
            if any(abs(v) >= 0.5 for v in w): e['walk'] = w
            if abs(float(o.get('idle', 0))) >= 0.5: e['idle'] = round(float(o['idle']), 1)
            if abs(float(o.get('band', 1)) - 1) > 0.01: e['band'] = round(float(o['band']), 2)
            if e: no[x] = e
        s['neck_offsets'] = no
        if not s['head_fit']: s.pop('head_fit')
        if not s['neck_offsets']: s.pop('neck_offsets')
        self.spec.write_text(json.dumps(s, indent=1, ensure_ascii=False) + '\n'); self.s = s
        r = subprocess.run([sys.executable, str(HERE / 'charpipe.py'), 'headfit', str(self.spec)], capture_output=True, text=True)
        log = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith(('headfit', 'finish', 'pack', 'Traceback', 'Error')) or 'Error' in l]
        return {'ok': r.returncode == 0, 'log': log[-12:], 'head_fit': s.get('head_fit', {}), 'neck_offsets': s.get('neck_offsets', {})}


class CreatureCharacter(Character):
    """A CHARACTER DRAWN ON THE MANNEQUIN (creature.py, seen from above): each facing's walk as it is now (out/walk-<facing>.png with what
    bodyedit.py changed laid on, this page's own heads left off), the neck line under the chin found in each frame (else at its facing's
    soles-to-chin share, CL.chin_shares). Save writes the heads as changes of bodyedit.py's ("head": c, "neck_y": the row), a frame each, into
    out/walk-<facing>-edits.json - so creature.py's next `cut` lays them on again as it lays the rest - and makes the strip and the export again.
    The standing picture is one of the walk's frames (out/pause-<facing>.png, `from_frame`): it takes that frame's head"""
    NECK = 0.16

    def __init__(self, spec):
        import bodyedit as BE
        self.BE = BE; self.spec = spec; self.s = json.loads(spec.read_text()); self.d = spec.parent / self.s['name']; self.o = self.d / 'out'
        self.meta = json.loads((self.o / 'creature.json').read_text()); self.cache = {}; self.raw = {}
        self.n = int(next((v['n'] for k, v in self.meta.items() if k.startswith('walk-') and isinstance(v, dict) and 'n' in v), 8)); self._share = None

    def facings(self):
        return [x for x in DIRS if isinstance(self.meta.get(f'walk-{x}'), dict) and (self.o / f'walk-{x}.png').exists()]

    def ops(self, x):
        return self.BE.load_ops(self.d, f'walk-{x}')

    def frames(self, x):
        """the facing's walk frames, every change but this page's heads laid on"""
        m = self.meta[f'walk-{x}']; w, h = m['cell']; st = self.BE.strip_of(self.d, f'walk-{x}', [op for op in self.ops(x) if not op.get('head')])
        return [st.crop((k * w, 0, (k + 1) * w, h)) for k in range(m['n'])]

    def share(self):
        if self._share is None: self._share = CL.chin_shares({x: self.frames(x) for x in self.facings()})
        return self._share

    def facing(self, x):
        if x in self.cache: return self.cache[x]
        ims = {f'walk-{x}-{k}': f for k, f in enumerate(self.frames(x))}
        boxes = [im.getbbox() for im in ims.values() if im.getbbox()]
        x0, y0, x1, y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
        Hf = y1 - y0; pad = int(0.22 * Hf); side = int(0.12 * Hf); W0, H0 = next(iter(ims.values())).size
        box = (max(0, x0 - side), max(0, y0 - pad), min(W0, x1 + side), min(H0, y1 + int(0.03 * Hf)))
        q = VIEW / (box[3] - box[1]); out = []; found = []
        for k, im in ims.items():
            t, H = figure(im); yn = float(CL.neck_row(im, self.NECK, self.share().get(x))); found.append(yn)
            c0, c1, xc = head_cols(im, t, H, yn)
            c = im.crop(box); c = c.resize((max(1, round(c.width * q)), VIEW), Image.LANCZOS); bx, by = box[0], box[1]
            out.append({'key': k, 'kind': 'walk', 'frame': int(k.rsplit('-', 1)[1]), 'img': png64(c), 'w': c.width, 'h': c.height, 't': (t - by) * q, 'H': H * q,
                        'yn': (yn - by) * q, 'c0': (c0 - bx) * q, 'c1': (c1 - bx) * q, 'xc': (xc - bx) * q, 'sole': ((im.getbbox() or box)[3] - by) * q})
        self.raw[x] = found; r = {'facing': x, 'q': q, 'frames': out}; self.cache[x] = r; return r

    def saved(self):
        """what this page saved before, read back from the changes: ({facing: {"walk": c, "idle": c}}, {facing: neck offsets})"""
        fit, no = {}, {}
        for x in self.facings():
            hs = [op for op in self.ops(x) if op.get('head')]
            if not hs: continue
            fit[x] = {'walk': float(hs[0]['head']), 'idle': float(hs[0]['head'])}; w = [0.0] * self.n
            for op in hs:
                if isinstance(op.get('frame'), int) and op['frame'] < self.n: w[op['frame']] = float(op.get('dy', 0))
            no[x] = {'all': float(hs[0].get('all', 0)), 'walk': w, 'idle': 0, 'band': float(hs[0].get('band', 1))}
        return fit, no

    def save(self, fit, offsets):
        import shutil
        log = []
        for x in self.facings():
            f = fit.get(x) or {}; c = float(f.get('walk', 1) if isinstance(f, dict) else f); o = offsets.get(x) or {}
            ops = [op for op in self.ops(x) if not op.get('head')]
            if abs(c - 1) >= 0.004:
                if x not in self.raw: self.facing(x)
                a = float(o.get('all', 0)); band = float(o.get('band', 1)); wl = list(o.get('walk') or [])
                for k, yn in enumerate(self.raw[x]):
                    dy = float(wl[k]) if k < len(wl) and wl[k] is not None else 0.0
                    ops.append({'frame': k, 'head': round(c, 3), 'neck_y': round(yn + a + dy, 1), 'found': round(yn, 1), 'all': a, 'dy': dy, 'band': band})
            name = f'walk-{x}'
            if ops == self.ops(x): continue
            cut = self.o / f'{name}-cut.png'
            if not cut.exists(): shutil.copy(self.o / f'{name}.png', cut)          # (the cut kept, once, before anything is laid on it - as bodyedit.py's save)
            if ops or (self.o / f'{name}-edits.json').exists(): self.BE.save_ops(self.d, name, ops)
            self.BE.strip_of(self.d, name, ops).save(self.o / f'{name}.png', optimize=True); log.append(f'headfit: {name} ' + (f'head x{c:.2f}' if abs(c - 1) >= 0.004 else 'head as drawn'))
        try:          # (the export made again: the standing pictures from their walk frames, character.json, the shadows)
            import contextlib, io as io_, creature as CR
            with contextlib.redirect_stdout(io_.StringIO()):
                S, D, _ = CR.load(str(self.spec)); CR.game_json(S, D)
            log.append(f'headfit: {self.o} - the export (character.json) made again')
        except BaseException as e:
            return {'ok': False, 'log': log + [f'Error: the export NOT made again ({e}) - run creature.py cut'], **dict(zip(('head_fit', 'neck_offsets'), self.saved()))}
        self.cache.clear(); self._share = None
        hf, no = self.saved(); return {'ok': True, 'log': log or ['headfit: nothing changed'], 'head_fit': hf, 'neck_offsets': no}


def reference(out):
    """another character's finished set: each facing's standing picture and walk frames, cut to their figures (the page sets them at our height)"""
    j = json.loads((out / 'character.json').read_text()); W, H = j['frame']; r = {}
    for x in DIRS:
        e = {}
        idle = (j.get('idle') or {}).get(x) if isinstance(j.get('idle'), dict) else None
        if idle and (out / idle).exists(): e['idle'] = png64(Image.open(out / idle).convert('RGBA'))
        w = (j.get('walk') or {}).get(x); w = w if isinstance(w, str) else (w or {}).get('file') if isinstance(w, dict) else None
        if w and (out / w).exists():
            st = Image.open(out / w).convert('RGBA'); e['walk'] = [png64(st.crop((i * W, 0, (i + 1) * W, H))) for i in range(st.width // W)]
        if e: r[x] = e
    return {'frame': [W, H], 'anchor': j.get('anchor', [0.5, 0.9]), 'facings': r, 'name': out.parent.name}


def serve(ch, ref, port, open_):
    refd = reference(ref) if ref else None

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def send(self, body, ctype='application/json'):
            b = body if isinstance(body, bytes) else body.encode(); self.send_response(200); self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            p = self.path.split('?')[0]
            if p in ('/', '/index.html'): return self.send(PAGE.read_bytes(), 'text/html; charset=utf-8')
            if p == '/api/state':
                if isinstance(ch, CreatureCharacter): hf, no = ch.saved()
                else: s = json.loads(ch.spec.read_text()); hf, no = s.get('head_fit', {}), s.get('neck_offsets', {})
                return self.send(json.dumps({'name': ch.s['name'], 'facings': ch.facings(), 'frames': ch.n, 'head_fit': hf, 'creature': isinstance(ch, CreatureCharacter),
                                             'neck_offsets': no, 'band': 0.06, 'ref': bool(refd), 'fps': 8}))
            if p == '/api/facing':
                x = self.path.split('f=', 1)[-1]
                if x not in DIRS: return self.send(json.dumps({'error': 'no such facing'}))
                return self.send(json.dumps(ch.facing(x)))
            if p == '/api/ref': return self.send(json.dumps(refd or {}))
            self.send_response(404); self.end_headers()
        def do_POST(self):
            q = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))) or b'{}')
            if self.path == '/api/save': return self.send(json.dumps(ch.save(q.get('head_fit', {}), q.get('neck_offsets', {}))))
            self.send_response(404); self.end_headers()

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), H); url = f'http://127.0.0.1:{srv.server_address[1]}/'
    print(f'headedit: {url}  ({ch.s["name"]}: {", ".join(ch.facings())})  - Ctrl+C to stop'); sys.stdout.flush()
    if open_: webbrowser.open(url)
    srv.serve_forever()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('--ref', help="another character's out/ folder, shown beside at the same height")
    ap.add_argument('--port', type=int, default=8797); ap.add_argument('--no-open', action='store_true')
    a = ap.parse_args(); sp = Path(a.spec).resolve()
    if sp.is_dir():          # (an out/ folder or the character's folder given: its spec is beside the character's folder)
        dd = sp.parent if sp.name == 'out' else sp; cands = [f for f in dd.parent.glob('*.json') if json.loads(f.read_text()).get('name') == dd.name]
        if not cands: sys.exit(f'headedit: no spec for {dd} in {dd.parent}')
        sp = cands[0]
    sj = json.loads(sp.read_text()); dd = sp.parent / sj['name']
    if (dd / 'out/creature.json').exists() and not (dd / 'frames/prefit').exists():          # drawn on the mannequin (creature.py)
        if sj.get('view') != 'above':
            sys.exit('headedit: a mannequin character seen from the side - its heads are set in bodyedit.py (a box over the head); this page reads facings seen from above')
        ch = CreatureCharacter(sp)
    elif 'design' in sj or (dd / 'frames/prefit').exists(): ch = Character(sp)
    else: sys.exit('headedit: no frames yet - `charpipe.py finish` (over a 3D model) or `creature.py cut` (on the mannequin) first')
    serve(ch, Path(a.ref).resolve() if a.ref else None, a.port, not a.no_open)
