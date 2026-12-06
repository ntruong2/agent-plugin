"""bodyedit: a drawn character's proportions set by hand, frame by frame - a box over a part made shorter or taller, narrower or wider, or
leaned (a parallelogram); a polygon made smaller or bigger about its middle; red boxes protecting what must be left alone (a hand by the
head); and, apart from the shape, white left over erased - a magic click on it, or a polygon. The rest is left as it is and joined to it: a box made shorter brings everything over it down with it, the feet staying where they
stood; a box narrowed eases back to the rest's width at its edges; a polygon's change fades out round it.

    python bodyedit.py MON.json [--port 8798] [--no-open]      a page on 127.0.0.1: each action's frames (creature.py's out/<name>.png;
                                                                 seen from above each facing's walk and its standing picture, idle-<facing>),
                                                                 every change shown at once; beside the frame, any move's frame on the same
                                                                 ground; the two moves played one into the other, close up; every move as
                                                                 they join; how far each carries the character across (out/moves.json)

A change of shape made on a facing's walk for every frame is laid on that facing's standing picture too (creature.py's export, which a save
runs; "idle": false on the change keeps it off). Nothing drawn is lost: the cut strip is kept (out/<name>-cut.png) and the changes are a list (out/<name>-edits.json), laid on it again each time -
`creature.py cut` lays them on its new cut too. Undo takes the last one off.

The page is on THIS machine (127.0.0.1): from another computer, forward the port (ssh -L 8798:127.0.0.1:8798 ...)."""
import argparse, base64, io, json, shutil, sys, webbrowser, http.server
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def protect_mask(op, H, W):
    """the boxes the user put round what a change must leave alone ("protect": [[x0, y0, x1, y1], ...]) -> a mask, or None"""
    bs = op.get('protect') or []
    if not bs: return None
    m = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in bs: m[max(0, int(min(y0, y1))):max(0, int(max(y0, y1))) + 1, max(0, int(min(x0, x1))):max(0, int(max(x0, x1))) + 1] = True
    return m


def apply_poly(fr, op, arms=None):
    """A POLYGON made smaller or bigger (`kx` across, `ky` up and down) about its middle; outside it the change fades out over `feather` px (a
    third of its size by default) - the rest is left as it is and joined to it, nothing cut. Each pixel of the result is read from where the
    change takes it from, smoothly"""
    from PIL import ImageDraw
    from scipy import ndimage
    A = np.asarray(fr).astype(float); H, W = A.shape[:2]; pts = [(float(x), float(y)) for x, y in op['poly']]
    if len(pts) < 3: return fr
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255); m = np.asarray(m) > 0
    if not m.any(): return fr
    ys, xs = np.nonzero(m); cx, cy = xs.mean(), ys.mean(); size = np.sqrt(m.sum())
    fe = float(op.get('feather') or max(3.0, float(op.get('feather_k', 0.35)) * size)); dist = ndimage.distance_transform_edt(~m)
    w = np.clip(1 - dist / fe, 0, 1); w = w * w * (3 - 2 * w)
    am = protect_mask(op, H, W)          # (the user's boxes - a hand waved by the head - left as they are, and not read into what is changed)
    if am is not None: w = np.where(am, 0, w); w = np.minimum(w, ndimage.gaussian_filter(w, 2))
    kx, ky = float(op.get('kx', 1)), float(op.get('ky', 1)); gy, gx = np.mgrid[0:H, 0:W].astype(float)
    sx = gx + w * ((cx + (gx - cx) / kx) - gx); sy = gy + w * ((cy + (gy - cy) / ky) - gy)
    out = np.stack([ndimage.map_coordinates(A[..., c], [sy, sx], order=1, mode='constant', cval=0) for c in range(4)], -1)
    if am is not None:          # (a pixel that would be read from the arm - a bit of the hand pulled in - stays as it was; emptied, it left holes)
        iy, ix = np.clip(np.round(sy).astype(int), 0, H - 1), np.clip(np.round(sx).astype(int), 0, W - 1)
        keep = (am[iy, ix] & ~am) | am; out = np.where(keep[..., None], A, out)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def apply_erase(fr, op):
    """WHITE LEFT OVER, TAKEN OUT - not a change of shape: "brush" - a round eraser `r` px along a stroke; "magic" - the patch of colours like the one clicked (within `tol`, out of 255 a
    channel) that touches the point clicked, or every such pixel of the frame (`whole`), made see-through, and a pixel's rim of near-white
    round it with it; "poly" - all inside the polygon made see-through"""
    from PIL import ImageDraw
    from scipy import ndimage
    A = np.array(fr); H, W = A.shape[:2]; al = A[..., 3] > 0
    if op['erase'] == 'brush':          # (a plain eraser: round, `r` px, along the stroke)
        m = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(m); r = max(1, float(op.get('r', 6))); pts = [tuple(q) for q in op.get('pts') or []]
        if len(pts) > 1: dr.line(pts, fill=255, width=max(1, round(2 * r)), joint='curve')
        for x_, y_ in pts: dr.ellipse((x_ - r, y_ - r, x_ + r, y_ + r), fill=255)
        A[np.asarray(m) > 0] = 0; return Image.fromarray(A)
    if op['erase'] == 'poly':
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([tuple(q) for q in op['poly']], fill=255); A[np.asarray(m) > 0] = 0; return Image.fromarray(A)
    x, y = int(round(op['x'])), int(round(op['y']))
    if not (0 <= x < W and 0 <= y < H) or not al[y, x]: return fr
    tol = float(op.get('tol', 24)); c = A[y, x, :3].astype(int); near = al & (np.abs(A[..., :3].astype(int) - c).max(2) <= tol)
    if op.get('whole'): m = near
    else: lab, _ = ndimage.label(near); m = lab == lab[y, x]
    rim = ndimage.binary_dilation(m) & al & ~m & (A[..., :3].min(2) > 200)          # (the drawn edge's light rim round the patch)
    A[m | rim] = 0; return Image.fromarray(A)


def apply_scale(fr, op, ax, ay):
    """THE WHOLE FRAME made `scale` times as big about the feet (the anchor: x `ax`, the ground `ay`) - the user: "that one frame was drawn
    small - let me make the whole of it bigger" """
    from scipy import ndimage
    k = float(op.get('scale', 1))
    if abs(k - 1) < 1e-3: return fr
    A = np.asarray(fr).astype(float); H, W = A.shape[:2]; gy, gx = np.mgrid[0:H, 0:W].astype(float)
    pre = A.copy(); pre[..., :3] *= pre[..., 3:4] / 255
    out = np.stack([ndimage.map_coordinates(pre[..., c], [ay + (gy - ay) / k, ax + (gx - ax) / k], order=1, mode='constant', cval=0) for c in range(4)], -1)
    al = out[..., 3:4]; out[..., :3] = np.where(al > 0, out[..., :3] * 255 / np.maximum(al, 1e-6), 0)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def apply_head(fr, op):
    """THE HEAD made `head` times as big about its neck line `neck_y` (a row of the frame), tapering to 1 over `band` x 0.06 of the figure's
    height under it - charlib.rescale_head, as charpipe.py's head_fit; written by headedit.py for a character drawn on the mannequin"""
    import charlib as CL
    c = float(op.get('head', 1))
    if abs(c - 1) < 1e-3: return fr
    return CL.rescale_head(fr, c, 0.16, band=0.06 * float(op.get('band', 1)), neck_y=float(op['neck_y']) if op.get('neck_y') is not None else None)


def apply_op(fr, op, ay, arms=None, ax=None):
    if op.get('head'): return apply_head(fr, op)
    if op.get('scale'): return apply_scale(fr, op, fr.width / 2 if ax is None else ax, ay)
    if op.get('erase'): return apply_erase(fr, op)
    if op.get('poly'): return apply_poly(fr, op)
    pm = protect_mask(op, fr.height, fr.width)
    if pm is None: return apply_box(fr, op, ay)
    # (the user's boxes: taken out before the change - so nothing of them is carried elsewhere - and put back as they were after it)
    A = np.asarray(fr); B = A.copy(); B[pm] = 0; O = np.array(apply_box(Image.fromarray(B), op, ay)); O[pm] = A[pm]; return Image.fromarray(O)


def apply_box(fr, op, ay):
    """one change on one frame (RGBA): rows y0..y1 of the frame - the box - leaned `skew` degrees (a parallelogram: its bottom stays, its top
    goes right for +, left for -, everything over it with its top), made `ky` times as tall (the feet - row `ay`, the ground - stay put:
    a box above them moves everything over it, a box reaching them moves what is over it by the whole change) and `kx` times as wide about
    the box's middle (x0..x1), the widening coming in from nothing at the box's top and bottom edges over `ease` of its height"""
    A = np.asarray(fr).astype(float); H, W = A.shape[:2]
    y0, y1 = max(0, int(op['y0'])), min(H - 1, int(op['y1'])); x0, x1 = max(0, int(op.get('x0', 0))), min(W - 1, int(op.get('x1', W - 1)))
    if y1 - y0 < 2: return fr
    ky, kx = float(op.get('ky', 1)), float(op.get('kx', 1)); out = A.copy()
    if abs(kx - 1) > 1e-3:          # across first, in the box: each row drawn from wider or narrower about the middle, eased in at the top and bottom
        cx = (x0 + x1) / 2; e = max(1, op.get('ease', 0.2) * (y1 - y0)); xs = np.arange(W, dtype=float)
        for y in range(y0, y1 + 1):
            w = min(1.0, (y - y0) / e, (y1 - y) / e); w = w * w * (3 - 2 * w); k = 1 + (kx - 1) * w
            inside = (xs >= x0) & (xs <= x1); src = np.where(inside, cx + (xs - cx) / k, xs)
            lo = np.clip(np.floor(src).astype(int), 0, W - 1); hi = np.minimum(lo + 1, W - 1); f = (src - np.floor(src))[:, None]
            row = A[y, lo] * (1 - f) + A[y, hi] * f
            # (narrowed: what falls outside the narrowed box but inside the old one is the row's own beyond the box, moved in)
            out[y] = np.where(inside[:, None], row, A[y])
        A = out.copy()
    sk = float(op.get('skew', 0))
    if abs(sk) > 1e-3:          # LEANED (a parallelogram): the box's bottom row stays, each row over it moved across by its height over that row
        tn = np.tan(np.radians(sk)); xs = np.arange(W, dtype=float); src_all = A.copy()          # times the slant; over the box, all as the box's top
        for y in range(0, y1 + 1):
            sh = (y1 - max(y, y0)) * tn
            if abs(sh) < 1e-3: continue
            src = xs - sh; lo = np.clip(np.floor(src).astype(int), 0, W - 1); hi = np.minimum(lo + 1, W - 1); f = (src - np.floor(src))[:, None]
            row = src_all[y, lo] * (1 - f) + src_all[y, hi] * f; row[(src < 0) | (src > W - 1)] = 0; out[y] = row
        A = out.copy()
    if abs(ky - 1) > 1e-3:          # then up and down: the box's rows resampled; over it, all moved by the change; under it, untouched
        h0 = y1 - y0 + 1; h1 = max(1, round(h0 * ky)); d = h1 - h0          # (d > 0: taller, everything over the box goes up by d)
        band = A[y0:y1 + 1]; src = np.linspace(0, h0 - 1, h1); lo = np.floor(src).astype(int); hi = np.minimum(lo + 1, h0 - 1); f = (src - lo)[:, None, None]
        nb = band[lo] * (1 - f) + band[hi] * f
        out = np.zeros_like(A); out[y1 + 1:] = A[y1 + 1:]
        top = y1 + 1 - h1                      # the new box ends where the old one ended (the feet stay)
        for i in range(h1):
            yy = top + i
            if 0 <= yy < H: out[yy] = nb[i]
        for y in range(y0):                    # over the box: moved by d
            yy = y - d
            if 0 <= yy < H: out[yy] = A[y]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def apply_edits(d, name):
    """after a new cut (creature.py's `cut`): out/<name>.png kept as out/<name>-cut.png and made again from it with out/<name>-edits.json.
    → whether there were changes to lay on it"""
    o = d / 'out'; ed = o / f'{name}-edits.json'
    if not ed.exists(): return False
    shutil.copy(o / f'{name}.png', o / f'{name}-cut.png'); strip_of(d, name, load_ops(d, name)).save(o / f'{name}.png', optimize=True); return True


KINDS = ('3d', 'after', 'glow', 'bolt', 'flash', 'ring', 'strike', 'sparks')          # an effect's layers, as creature.py's cut lays them (out/<move>-trail-layers/<kind>.png)


def fx_off(d, name):
    """the frames an effect is off on, by kind: {"*": [frame, ...] (all of it), "<kind>": [frame, ...]} - out/fx-off.json (a bare list: "*")"""
    fo = d / 'out' / 'fx-off.json'; v = (json.loads(fo.read_text()).get(name) if fo.exists() else None) or {}
    return {'*': v} if isinstance(v, list) else v


def apply_fx_off(d, name, fresh=False):
    """THE EFFECT TURNED OFF ON SOME FRAMES, all of it or a kind of it (the user: "turn the effect off and on frame by frame" - "and by kind"):
    out/fx-off.json {move: {"*": [frame, ...], "ring": [frame, ...], ...}} - those drawn frames' effect cells (all "per_frame" of each) left
    out of the game's strip. A lightning's kinds are laid together again from out/<move>-trail-layers/; any other effect is kept whole as
    out/<move>-trail-full.png (`fresh`: taken anew from the strip - after a cut) → whether anything was turned off"""
    o = d / 'out'; cj = o / 'creature.json'
    if not cj.exists(): return False
    tr = (json.loads(cj.read_text()).get(name) or {}).get('trail')
    if not tr: return False
    cur, full, ld = o / tr['file'], o / f'{name}-trail-full.png', o / f'{name}-trail-layers'
    off = fx_off(d, name); (tw, th), pf = tr['frame'], int(tr.get('per_frame', 1))
    def blank(st, frames):
        for i in frames:
            for v in range(pf): st.paste((0, 0, 0, 0), ((int(i) * pf + v) * tw, 0, (int(i) * pf + v + 1) * tw, th))
    if ld.is_dir():
        st = None
        for k in KINDS:
            f = ld / f'{k}.png'
            if not f.exists(): continue
            L = Image.open(f).convert('RGBA'); blank(L, set(off.get('*', [])) | set(off.get(k, [])))
            st = L if st is None else (st.alpha_composite(L) or st)
        if st is not None: st.save(cur, optimize=True)
    else:
        if fresh or not full.exists():
            if not cur.exists(): return False
            shutil.copyfile(cur, full)
        st = Image.open(full).convert('RGBA'); blank(st, off.get('*', [])); st.save(cur, optimize=True)
    return any(off.values())


def apply_fx(d, name):
    """THE EFFECT WHERE THE DRAWN GUN HAS ITS MUZZLE (the user: "the drawn gun is not quite where the 3D one is - let me mark it on the drawn
    frames"): out/fx-points.json {move: {frame: [x, y]}} - the muzzle as marked on each drawn frame, the body frame's px. Each effect cell is
    moved by how far that point is from where the 3D muzzle was (the trail's "tips"), its cells grown to hold the move; the effect as cut kept
    as out/<move>-trail-cut.png (and its box as "base"). → whether anything was moved"""
    o = d / 'out'; cj = o / 'creature.json'; m = json.loads(cj.read_text()); tr = (m.get(name) or {}).get('trail')
    if not tr or not tr.get('tips'): return False
    pf = o / 'fx-points.json'; pts = (json.loads(pf.read_text()).get(name) if pf.exists() else None) or {}
    cur, src = o / tr['file'], o / f'{name}-trail-cut.png'
    if 'base' not in tr:          # (a new cut wrote the effect afresh: that is the one to move)
        if not pts: return False
        shutil.copy(cur, src); tr['base'] = {'frame': tr['frame'], 'offset': tr['offset']}
    (fw, fh), (ox, oy), tips, tx = tr['base']['frame'], tr['base']['offset'], tr['tips'], tr.get('per_frame', 1)
    dl = {}
    for i in range(tr['frames']):
        pt, tp = pts.get(str(i // tx)), tips[i] if i < len(tips) else None
        if pt and tp: dl[i] = (pt[0] - tp[0], pt[1] - tp[1])
    M = int(np.ceil(max([abs(v) for xy in dl.values() for v in xy] or [0]))) + (1 if dl else 0)
    im = Image.open(src).convert('RGBA'); W_, H_ = fw + 2 * M, fh + 2 * M; out = Image.new('RGBA', (W_ * tr['frames'], H_), (0, 0, 0, 0))
    for i in range(tr['frames']):
        dx, dy = dl.get(i, (0, 0)); out.alpha_composite(im.crop((i * fw, 0, (i + 1) * fw, fh)), (i * W_ + M + round(dx), M + round(dy)))
    out.save(cur, optimize=True); tr['frame'], tr['offset'] = [W_, H_], [ox - M, oy - M]
    if not dl: tr.pop('base', None); src.unlink(missing_ok=True)
    cj.write_text(json.dumps(m, indent=1)); return bool(dl)


def bullet_at(d, name):
    """a shot's bullet leaves from the muzzle: as marked on the drawn frame (out/fx-points.json), else where the 3D had it (the trail's "tips")
    - creature.json "bullet" "fire" [{frame, at}], the body frame's px → whether there is one"""
    o = d / 'out'; cj = o / 'creature.json'; m = json.loads(cj.read_text()); a = m.get(name) or {}; b = a.get('bullet'); tr = a.get('trail') or {}
    if not b: return False
    pf = o / 'fx-points.json'; pts = (json.loads(pf.read_text()).get(name) if pf.exists() else None) or {}; tips = tr.get('tips') or []; k = int(tr.get('per_frame', 1))
    for f in b['fire']:
        p = pts.get(str(f['frame'])) or (tips[f['frame'] * k] if f['frame'] * k < len(tips) else None)
        f['at'] = [round(p[0], 1), round(p[1], 1)] if p else None
    cj.write_text(json.dumps(m, indent=1)); return True


def load_ops(d, name):
    """the changes saved for a move, in its strip's px as it is cut now: saved with the room over the head the cut had then ("top"), moved down
    or up by however much more or less it has now (a list alone: saved with none)"""
    o = d / 'out'; ed = o / f'{name}-edits.json'
    if not ed.exists(): return []
    j = json.loads(ed.read_text()); ops, top, side = (j, 0, 0) if isinstance(j, list) else (j.get('ops', []), j.get('top', 0), j.get('side', 0))
    m = json.loads((o / 'creature.json').read_text())[name]; dy, dx = m.get('top', 0) - top, m.get('side', 0) - side          # (and the room at the sides)
    return [shift_op(op, dy, dx) for op in ops] if dy or dx else ops


def shift_op(op, dy, dx=0):
    """a change moved down by dy px - every y it has: a box's rows, a polygon's corners, an eraser's stroke, a magic click, protect boxes
    (an erasing change has no rows of its own: reading them stopped the page loading)"""
    o = dict(op)
    for k in ('y0', 'y1', 'y', 'neck_y', 'found'):
        if k in o and o[k] is not None: o[k] = o[k] + dy
    for k in ('x0', 'x1', 'x'):          # (and right by dx: more room at the sides)
        if k in o: o[k] = o[k] + dx
    for k in ('poly', 'pts'):
        if o.get(k): o[k] = [[x + dx, y + dy] for x, y in o[k]]
    if o.get('protect'): o['protect'] = [[x0 + dx, y0 + dy, x1 + dx, y1 + dy] for x0, y0, x1, y1 in o['protect']]
    return o


def save_ops(d, name, ops):
    o = d / 'out'; m = json.loads((o / 'creature.json').read_text())[name]
    (o / f'{name}-edits.json').write_text(json.dumps({'top': m.get('top', 0), 'side': m.get('side', 0), 'ops': ops}, indent=1))


def scaled_op(op, k):
    """an edit's points and lengths, in px of a strip `k` times as big (out/<move>-hi.png)"""
    q = dict(op)
    for key in ('y0', 'y1', 'x0', 'x1', 'x', 'y', 'r', 'feather', 'neck_y', 'found', 'all', 'dy'):
        if q.get(key) is not None and not isinstance(q[key], str): q[key] = q[key] * k
    for key in ('poly', 'pts'):
        if q.get(key): q[key] = [[x_ * k, y_ * k] for x_, y_ in q[key]]
    if q.get('protect'): q['protect'] = [[v * k for v in b_] for b_ in q['protect']]
    return q


def strip_of(d, name, ops):
    o = d / 'out'; cut = o / f'{name}-cut.png'; src = cut if cut.exists() else o / f'{name}.png'
    meta = json.loads((o / 'creature.json').read_text())[name]; w, h = meta['cell']; n = meta['n']; ax, ay = meta['anchor']
    im = Image.open(src).convert('RGBA'); out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    hi = o / f'{name}-hi.png'
    if ops and hi.exists():
        # THE CHANGES LAID ON THE HI-RES COPY (creature.py's cut: 2-4 times the size), each frame made small once at the end - laid on the
        # game-sized strip, a frame made bigger came out soft (the user: "the quality got worse")
        H = Image.open(hi).convert('RGBA'); k = H.width / im.width
        if abs(k - round(k)) < 1e-6 and abs(H.height / im.height - k) < 1e-6:
            k = int(round(k)); W_, H_ = w * k, h * k
            for j in range(n):
                fr = H.crop((j * W_, 0, (j + 1) * W_, H_))
                for op in ops:
                    if op.get('frame', 'all') in ('all', j): fr = apply_op(fr, scaled_op(op, k), ay * k, None, ax * k)
                out.paste(fr.convert('RGBa').resize((w, h), Image.LANCZOS).convert('RGBA'), (j * w, 0))
            return out
    af = d / f'{name}-arms.png'; arms = Image.open(af).convert('L') if af.exists() else None          # (where its arms are: creature.py's cut)
    for k in range(n):
        fr = im.crop((k * w, 0, (k + 1) * w, h)); ar = arms.crop((k * w, 0, (k + 1) * w, h)) if arms is not None and arms.size == im.size else None
        for op in ops:
            if op.get('frame', 'all') in ('all', k): fr = apply_op(fr, op, ay, ar, ax)
        out.paste(fr, (k * w, 0))
    return out


def png64(im):
    b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


PAGE = (HERE / 'bodyedit.html')


def feet_x(p):
    """a mannequin render's feet: the middle, across, of its legs' lowest rows (yellow and green)"""
    a = np.asarray(Image.open(p).convert('RGBA')).astype(int); al = a[..., 3] > 128; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = al & (((r > 180) & (g > 150) & (b < 120)) | ((g > r + 40) & (g > b + 10))); ys, xs = np.nonzero(m)
    if not len(ys): return None
    lo = ys > ys.max() - 6; return float(xs[lo].mean())


def sequence(d, s, meta):
    """the moves one after another as they join - the walk, then each move that starts from the one before ("between" [x, ...], "still"
    {"from": x}), the last one twice - with how far across each stands from the one before (the mannequin's feet, render to render, in the
    strips' px). → [{"name", "dx", "repeat"}]"""
    acts = s.get('actions') or {}; R = d / 'mannequin/render'
    # (a set with no walk - only its actions drawn, a fight's: they start the chain, in the spec's order)
    first = 'walk' if 'walk' in meta else next((n for n in acts if n in meta), None); chain = [first] if first else []; seen = set(chain)
    def start_of(a): return ((a.get('between') or [None])[0] or (a.get('still') or {}).get('from') or '').partition('@')[0].partition(':')[0]
    while True:
        if not chain: break
        cur = chain[-1]; nxt = None
        if cur in acts and acts[cur].get('between'):
            b = acts[cur]['between'][1].partition('@')[0].partition(':')[0]
            if b in acts and b not in seen: nxt = b
        if not nxt: nxt = next((n for n, a in acts.items() if n not in seen and start_of(a) == cur and a.get('between')), None)
        if not nxt: nxt = next((n for n, a in acts.items() if n not in seen and start_of(a) == cur), None)
        if not nxt or nxt not in meta: break
        chain.append(nxt); seen.add(nxt)
    # (or as the spec lists them: "sequence": ["walk", "qturn", "qthumbs"] - moves drawn apart, not one from another, still played in order)
    if s.get('sequence'): chain = [n for n in s['sequence'] if n == 'walk' or n in meta]
    wb = Image.open(R / 'walk-east-0.png').getbbox() if (R / 'walk-east-0.png').exists() else None
    q = meta['walk']['cell'][1] / max(1, wb[3] - wb[1]) if wb and 'walk' in meta else 1.0
    try:
        st = Image.open(d / 'out/walk.png').convert('RGBA').crop((0, 0, *meta['walk']['cell'])).getbbox(); q = (st[3] - st[1]) / max(1, wb[3] - wb[1])          # (no walk: KeyError, kept as 1)
    except Exception: pass
    out = []
    for i, n in enumerate(chain):
        dx = 0.0
        if i:
            pv = chain[i - 1]; a = R / f'{pv}-east-{meta[pv]["n"] - 1}.png'; b = R / f'{n}-east-0.png'
            fa, fb = (feet_x(a) if a.exists() else None), (feet_x(b) if b.exists() else None)
            if fa is not None and fb is not None: dx = (fa - fb) * q
        out.append({'name': n, 'dx_auto': round(dx, 1), 'dx': round(dx, 1), 'dy': 0.0, 'repeat': 2 if i == len(chain) - 1 or n == 'walk' else 1})
    # (set by hand: out/joins.json - {move: {"dx": px across from the move before, "dy": px up}}, the strips' px)
    # (how far each move carries her across over its frames - the walk a step a cycle, the rest standing - set by hand: out/moves.json
    #  {move: px across over all its frames, the strips' px})
    mf = d / 'out/moves.json'; ms = json.loads(mf.read_text()) if mf.exists() else {}
    for st in out: st['move_auto'] = round(float(meta[st['name']].get('step', 0)) if st['name'] == 'walk' else 0.0, 1); st['move'] = float(ms.get(st['name'], st['move_auto']))
    # (the frames played, picked by hand: out/plays.json {move: [frame, ...]}; all of them by default)
    pf = d / 'out/plays.json'; ps = json.loads(pf.read_text()) if pf.exists() else {}
    for st in out: n_ = meta[st['name']]['n']; st['frames'] = [i for i in ps.get(st['name'], []) if 0 <= i < n_] or list(range(n_))
    jf = d / 'out/joins.json'; js = json.loads(jf.read_text()) if jf.exists() else {}
    for st in out:
        if st['name'] in js: st['dx'] = float(js[st['name']].get('dx', st['dx'])); st['dy'] = float(js[st['name']].get('dy', 0))
    return out


def serve(d, port, open_, s=None, spec=None):
    o = d / 'out'; meta = json.loads((o / 'creature.json').read_text())

    def export():          # (the game's strips and character.json made again from what was saved - creature.py's own export)
        if not spec: return ''
        try:
            import contextlib, io as io_, creature as CR
            with contextlib.redirect_stdout(io_.StringIO()):
                S, D, _ = CR.load(str(spec)); CR.game_json(S, D)
            return ' - the export (character.json) made again'
        except BaseException as e: return f' - the export NOT made again ({e}): run creature.py cut'
    names = [k for k, v in meta.items() if isinstance(v, dict) and 'cell' in v and 'anchor' in v and 'n' in v and (o / f'{k}.png').exists()]          # (a sheet of four moments - hurt, down - has no anchor: not a move to set here)
    # (the 3D models the set's moves hold - "hold": {"model": "pistol.glb"} - whose points, a gun's muzzle, are set in the "Prop points" panel)
    import propedit as PE
    props = {}
    for a_ in ((s or {}).get('actions') or {}).values():
        h_ = a_.get('hold') if isinstance(a_, dict) else None
        if isinstance(h_, dict) and h_.get('model'):
            m_ = Path(h_['model']); f_ = next((x for x in ([m_] if m_.is_absolute() else []) + [PE.PROPS / h_['model'], (Path(spec).parent if spec else d.parent) / h_['model']] if x.exists()), None)
            if f_: props[f_.name] = f_

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def send(self, body, ctype='application/json'):
            b = body if isinstance(body, bytes) else body.encode(); self.send_response(200); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            if self.path in ('/', '/index.html'): return self.send(PAGE.read_bytes(), 'text/html; charset=utf-8')
            if self.path == '/api/actions':
                return self.send(json.dumps([{'name': n, 'cell': meta[n]['cell'], 'n': meta[n]['n'], 'anchor': meta[n]['anchor'], 'fps': meta[n].get('fps', 12),
                                              'edits': load_ops(d, n)} for n in names]))
            if self.path == '/api/props': return self.send(json.dumps(sorted(props)))
            if self.path == '/api/trails':          # every move's effect, whole, and the frames it is turned off on (fx-off.json) - shown as they play
                m_ = json.loads((o / 'creature.json').read_text()); fo_ = json.loads((o / 'fx-off.json').read_text()) if (o / 'fx-off.json').exists() else {}; out_ = {}
                for n_ in names:
                    tr_ = (m_.get(n_) or {}).get('trail')
                    if not tr_: continue
                    ld_ = o / f'{n_}-trail-layers'; full_ = o / f'{n_}-trail-full.png'; src_ = full_ if full_.exists() else o / tr_['file']
                    lys_ = [{'kind': k_, 'strip': png64(Image.open(ld_ / f'{k_}.png').convert('RGBA'))} for k_ in KINDS if (ld_ / f'{k_}.png').exists()] if ld_.is_dir() else \
                           ([{'kind': '*', 'strip': png64(Image.open(src_).convert('RGBA'))}] if src_.exists() else [])
                    if not lys_: continue
                    out_[n_] = {'per_frame': tr_.get('per_frame', 1), 'frame': tr_['frame'], 'offset': tr_['offset'], 'off': fx_off(d, n_), 'layers': lys_}
                return self.send(json.dumps(out_))
            if self.path == '/api/fx':          # the moves with an effect: where the 3D muzzle is on each frame, the points marked, the effect as cut
                m_ = json.loads((o / 'creature.json').read_text()); pts_ = json.loads((o / 'fx-points.json').read_text()) if (o / 'fx-points.json').exists() else {}; out_ = {}
                for n_ in names:
                    tr_ = (m_.get(n_) or {}).get('trail')
                    if not tr_ or not tr_.get('tips'): continue
                    src_ = o / f'{n_}-trail-cut.png'; st_ = Image.open(src_ if src_.exists() else o / tr_['file']).convert('RGBA'); b_ = tr_.get('base') or tr_
                    out_[n_] = {'tips': tr_['tips'], 'per_frame': tr_.get('per_frame', 1), 'frame': b_['frame'], 'offset': b_['offset'], 'points': pts_.get(n_, {}), 'strip': png64(st_)}
                return self.send(json.dumps(out_))
            if self.path.startswith('/prop/'):          # the Prop points panel: /prop/<model>/... (propedit.py's page and files)
                nm, _, rest = self.path[6:].partition('/'); rest = rest.split('?')[0]
                if nm in props:
                    if rest in ('', 'index.html'): return self.send(PE.page(f'/prop/{nm}/'), 'text/html; charset=utf-8')
                    r_ = PE.get(rest, props[nm])
                    if r_: return self.send(*r_)
            if self.path == '/api/sequence': return self.send(json.dumps({'steps': sequence(d, s or {}, meta), 'walk_step': (meta.get('walk') or {}).get('step', 0), 'walk_fps': s.get('fps', 10) if s else 10}))
            self.send_response(404); self.end_headers()
        def do_POST(self):
            q = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))) or b'{}'); n = q.get('name')
            if self.path == '/api/fx-off':          # the frames the effect is off on -> out/fx-off.json, the game's strip made so at once
                fo_ = o / 'fx-off.json'; all_ = json.loads(fo_.read_text()) if fo_.exists() else {}
                all_[n] = {k_: sorted(set(int(i) for i in v_)) for k_, v_ in (q.get('off') or {}).items() if v_}
                fo_.write_text(json.dumps(all_, indent=1)); apply_fx_off(d, n); return self.send(json.dumps({'saved': str(fo_)}))
            if self.path == '/api/fx-save':          # the muzzle marked on each drawn frame -> out/fx-points.json, the effect moved there
                pf_ = o / 'fx-points.json'; all_ = json.loads(pf_.read_text()) if pf_.exists() else {}; all_[n] = q.get('points', {})
                if not all_[n]: all_.pop(n)
                pf_.write_text(json.dumps(all_, indent=1)); apply_fx(d, n); bullet_at(d, n); return self.send(json.dumps({'saved': str(pf_) + export()}))
            if self.path.startswith('/prop/') and self.path.endswith('/api/save'):
                nm = self.path[6:].partition('/')[0]
                if nm in props: return self.send(json.dumps({'saved': PE.save(props[nm], q)}))
            if self.path == '/api/plays':          # (the frames played; the export then made again by creature.py's next cut)
                (o / 'plays.json').write_text(json.dumps(q.get('plays', {}), indent=1)); return self.send(json.dumps({'saved': str(o / 'plays.json') + export()}))
            if self.path == '/api/moves':
                (o / 'moves.json').write_text(json.dumps(q.get('moves', {}), indent=1)); return self.send(json.dumps({'saved': str(o / 'moves.json')}))
            if self.path == '/api/joins':          # (where each move stands against the one before, set by hand)
                (o / 'joins.json').write_text(json.dumps(q.get('joins', {}), indent=1)); return self.send(json.dumps({'saved': str(o / 'joins.json')}))
            if n not in names: return self.send(json.dumps({'error': 'no such action'}))
            if self.path == '/api/preview': return self.send(json.dumps({'strip': png64(strip_of(d, n, q.get('ops', [])))}))
            if self.path == '/api/original': return self.send(json.dumps({'strip': png64(strip_of(d, n, []))}))
            if self.path == '/api/save':
                cut = o / f'{n}-cut.png'
                if not cut.exists(): shutil.copy(o / f'{n}.png', cut)          # (the cut kept, once, before anything is laid on it)
                save_ops(d, n, q.get('ops', [])); strip_of(d, n, q.get('ops', [])).save(o / f'{n}.png', optimize=True)
                return self.send(json.dumps({'saved': str(o / f'{n}.png') + export()}))
            self.send_response(404); self.end_headers()

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), H); url = f'http://127.0.0.1:{srv.server_address[1]}/'
    print(f'bodyedit: {url}  ({", ".join(names)})  - Ctrl+C to stop'); sys.stdout.flush()
    if open_: webbrowser.open(url)
    srv.serve_forever()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('--port', type=int, default=8798); ap.add_argument('--no-open', action='store_true')
    a = ap.parse_args(); sp = Path(a.spec).resolve(); s = json.loads(sp.read_text()); d = sp.parent / s['name']
    if not (d / 'out/creature.json').exists(): sys.exit(f'bodyedit: {d / "out/creature.json"} is not there - `creature.py cut` first')
    serve(d, a.port, not a.no_open, s, sp)
