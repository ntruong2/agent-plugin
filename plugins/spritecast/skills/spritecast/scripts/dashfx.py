"""A lightning dash: a drawn move (a lunge, a dashing cut) crossing the screen in an instant, a jagged bolt left along its path, light
afterimages where it passed, a flash where it left and where it landed, sparks - for drawn (not pixel) sprites, free.
    python dashfx.py SPEC.json ACTION --distance 600 [--cross 2,3] [--land 4] [--preview out.gif|out.mp4 [--bg picture.png]]
        -> out/<ACTION>-dash.png (the effect's frames, in the world: the game lays them at the place the dash STARTED, not on the body)
           out/<ACTION>-dash.json (their size, offset from the start's anchor, fps, and where the body is in each)

The move is cut as any other (creature.py: no "trail"), drawn in place; the game carries the body across. Here:
  --distance  game px the body travels (to the right; flip for the left)
  --cross     the body's frames shown while it crosses (default: the frames of the middle third) - a lunge held, its strides hidden by the speed
  --land      the body's frame it lands on (default: the one after the last of --cross)
  --cross-time  seconds the crossing takes (0.13: four frames at 30 a second - an instant; the body's other frames keep the action's fps)
  --hold      seconds the landing frame is held (0.2: the lunge seen standing still before it rises)
  --height    the bolt's height on the body, a fraction of its height above its feet (0.38: a low lunge's blade); --color the bolt's glow
  --forks / --ghosts  how many branches off the bolt, how many afterimages
The data (-dash.json), for the engine: "frame" [w, h] and "frames" n of the sheet (a grid, "columns" to a row), "fps" (30), "offset" [x, y] of the strip's top-left from the
  start's anchor (the body's foot point where the dash began), "distance", "timeline": per effect frame {"body": the action's frame, "x": the body's
  px from the start} - play the body by it and the effect beside it, in the world. "strike": the effect frame the body lands (shake the camera
  there, deal the hit). The bolt fades out over the frames after; the body is free to move on.
--preview: a GIF of the body and the effect over a picture (--bg; a plain sky and ground without), the scene darkened while the bolt is out -
  a bolt reads only on a darker scene (on a bright meadow it was lost); the darkening is the preview's, a game does it its own way.
Pictures: the flash and the sparks are Kenney's Particle Pack (effects/smooth, CC0), tinted; the bolt is drawn here."""
import argparse, json, random, shutil, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent; SMOOTH = HERE.parent / 'effects' / 'smooth'


def tint(path, col, size):
    im = Image.open(path).convert('RGBA').resize((size, size), Image.LANCZOS); out = Image.new('RGBA', im.size, col + (0,)); out.putalpha(im.getchannel('A'))
    return out


def fade(im, a):
    if a >= 1: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: round(v * max(0.0, a)))); return im


def bolt(rnd, p0, p1, rough, depth=6):
    """a jagged line: each piece split at its middle, the middle pushed across by `rough` of its length, `depth` times"""
    pts = [p0, p1]
    for _ in range(depth):
        nxt = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            L = abs(b[0] - a[0]) + abs(b[1] - a[1])
            nxt += [((a[0] + b[0]) / 2 + rnd.uniform(-0.045, 0.045) * L, (a[1] + b[1]) / 2 + rnd.uniform(-1, 1) * L * rough), b]
        pts = nxt
    return pts


def hexcol(s): s = s.lstrip('#'); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec'); ap.add_argument('action'); ap.add_argument('--distance', type=float, required=True)
    ap.add_argument('--cross'); ap.add_argument('--land', type=int); ap.add_argument('--cross-time', type=float, default=0.13); ap.add_argument('--hold', type=float, default=0.2)
    ap.add_argument('--height', type=float, default=0.38); ap.add_argument('--color', default='#ffaa14')
    ap.add_argument('--forks', type=int, default=5); ap.add_argument('--ghosts', type=int, default=3); ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--preview'); ap.add_argument('--bg')
    a = ap.parse_args()
    spec = Path(a.spec).resolve(); s = json.loads(spec.read_text()); out = spec.parent / s['name'] / 'out'
    meta = json.loads((out / 'creature.json').read_text())
    if a.action not in meta: sys.exit(f'dashfx: no "{a.action}" in {out / "creature.json"} - draw and cut it first (creature.py action, cut)')
    m = meta[a.action]; n, fps = m['n'], m.get('fps', 12); (cw, ch), (ax, ay) = m['cell'], m['anchor']
    strip = Image.open(out / f'{a.action}.png').convert('RGBA'); cell = lambda i: strip.crop((i * cw, 0, (i + 1) * cw, ch))
    cross = [int(v) for v in a.cross.split(',')] if a.cross else list(range(n // 3, max(n // 3 + 1, 2 * n // 3)))
    land = a.land if a.land is not None else min(n - 1, cross[-1] + 1)
    D, FPS = a.distance, 30; body_h = ay - (m.get('top') or 0)
    # the timeline, 30 a second: the frames before the crossing at the action's fps, the crossing in --cross-time, the rest at fps
    T = []
    for i in range(cross[0]): T += [(i, 0.0)] * max(1, round(FPS / fps))
    k_cross = max(2, round(a.cross_time * FPS)); t_go = len(T)
    for k in range(k_cross): T.append((cross[min(len(cross) - 1, k * len(cross) // k_cross)], D * (k + 1) / k_cross))
    t_hit = len(T)
    for i in range(land, n): T += [(i, D)] * max(1, round((a.hold if i == land else 1 / fps) * FPS))
    tail = 22                                                  # the bolt's own frames after the strike, to flicker out
    while len(T) < t_hit + tail: T.append((n - 1, D))
    # the effect, in the world: from a body's width behind the start to a body's width past the end
    mx, my = round(cw * 0.6), round(body_h * 0.7); W, H = round(D + 2 * mx), round(body_h + 2 * my)
    ox, oy = -mx, -round(body_h + my)                               # the strip's top-left from the start's anchor
    at = lambda x, y: (x - ox, y - oy)                          # world (from the start's anchor) -> strip px
    rnd = random.Random(a.seed); by = -a.height * body_h; col = hexcol(a.color)
    w = max(3.0, body_h * 0.03)                                 # the bolt's core width
    main_ = bolt(rnd, at(-cw * 0.05, by + body_h * 0.1), at(D + cw * 0.1, by), 0.09)
    main2 = bolt(rnd, at(cw * 0.07, by + body_h * 0.14), at(D, by + body_h * 0.03), 0.12)
    forks = []
    for _ in range(a.forks):
        j = rnd.randrange(8, len(main_) - 8); p = main_[j]
        forks.append(bolt(rnd, p, (p[0] + rnd.uniform(0.1, 0.3) * body_h, p[1] + rnd.choice([-1, 1]) * rnd.uniform(0.08, 0.2) * body_h), 0.15, 4))
    FL = {sz: tint(SMOOTH / 'flare.png', (255, 236, 140), sz) for sz in (round(body_h * 0.55), round(body_h * 0.85))}
    SP = tint(SMOOTH / 'arc.png', (255, 240, 160), max(12, round(body_h * 0.16)))
    def glow(lines):
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for pts, k in lines: d.line(pts, fill=col + (255,), width=max(1, round(w * 4 * k)), joint='curve')
        L = L.filter(ImageFilter.GaussianBlur(w * 2)); C = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
        for pts, k in lines: d.line(pts, fill=(255, 244, 170, 255), width=max(1, round(w * k)), joint='curve'); d.line(pts, fill=(255, 255, 245, 255), width=max(1, round(w * 0.45 * k)))
        L.alpha_composite(C); return L
    frames = []
    for f, (bi, x) in enumerate(T):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); age = f - t_hit
        if t_go - 8 <= f < t_go:                               # charging: sparks round the crouch
            for _ in range(2): im.alpha_composite(SP.rotate(rnd.uniform(0, 360), expand=True), tuple(round(v) for v in at(x + rnd.uniform(-0.25, 0.15) * body_h, -rnd.uniform(0.15, 0.7) * body_h)))
        if t_go <= f < t_hit + 8:                              # afterimages: light silhouettes where it passed
            for g in range(1, a.ghosts + 1):
                gk = round(g * k_cross / (a.ghosts + 1))
                if t_go + gk > f: continue
                c = cell(cross[min(len(cross) - 1, gk * len(cross) // k_cross)]); gh = Image.new('RGBA', c.size, (255, 236, 150, 0)); gh.putalpha(c.getchannel('A'))
                gx = D * gk / k_cross; im.alpha_composite(fade(gh, 0.6 * (1 - (f - t_go - gk) / 9)), tuple(round(v) for v in at(gx - ax, -ay)))
        if f >= t_go and age < tail:                           # the bolt, drawn as it crosses, then flickering out
            up = 1.0 if f >= t_hit else (f - t_go + 1) / k_cross; cut = lambda p: p[:max(2, round(len(p) * up))]
            fl = 1.0 if age < 4 else (0.15 if age % 3 == 1 else 1.0) * (1 - age / tail)
            lines = [(cut(main_), 1.0), (cut(main2), 0.55)] + ([(fk, 0.45) for fk in forks if fk[0][0] <= at(x, 0)[0]] if age < 10 else [])
            if age > 6: main_ = [(p[0], p[1] + rnd.uniform(-1.5, 1.5)) for p in main_]
            im.alpha_composite(fade(glow(lines), fl))
        if t_go <= f < t_go + 4: s_ = FL[min(FL)]; im.alpha_composite(fade(s_, 1 - (f - t_go) / 4), tuple(round(v) for v in at(-s_.width / 2, by - s_.height / 2)))
        if 0 <= age < 6: s_ = FL[max(FL)]; im.alpha_composite(fade(s_, 1 - age / 6), tuple(round(v) for v in at(D + cw * 0.1 - s_.width / 2, by - s_.height / 2)))
        if 0 <= age < 16:
            for _ in range(3 if age < 6 else 1): im.alpha_composite(fade(SP.rotate(rnd.uniform(0, 360), expand=True), 1 - age / 16), tuple(round(v) for v in at(D + rnd.uniform(-0.2, 0.3) * body_h, by + rnd.uniform(-0.3, 0.2) * body_h)))
        frames.append(im)
    cols = max(1, min(len(frames), 8192 // W)); rows = -(-len(frames) // cols)          # a grid, rows of `cols` (a texture's side kept under 8192)
    sheet = Image.new('RGBA', (W * cols, H * rows), (0, 0, 0, 0))
    for i, im in enumerate(frames): sheet.paste(im, ((i % cols) * W, (i // cols) * H))
    sheet.save(out / f'{a.action}-dash.png')
    info = {'frame': [W, H], 'frames': len(frames), 'columns': cols, 'fps': FPS, 'offset': [ox, oy], 'distance': D, 'strike': t_hit,
            'timeline': [{'body': bi, 'x': round(x, 1)} for bi, x in T]}
    (out / f'{a.action}-dash.json').write_text(json.dumps(info, indent=1))
    print(f'dashfx: {out / (a.action + "-dash.png")}  {len(frames)} frames of {W}x{H} at {FPS}/s, the body landing on frame {t_hit} - and its data {a.action}-dash.json')
    if a.preview:
        PW, PH = round(W + body_h * 0.4), round(H + body_h * 0.15); GY = PH - round(body_h * 0.08); X0 = round(body_h * 0.2 - ox)
        if a.bg:
            bg = Image.open(a.bg).convert('RGB'); bg = bg.resize((PW, round(bg.height * PW / bg.width)), Image.LANCZOS)
            bg = bg.crop((0, max(0, bg.height - PH), PW, max(PH, bg.height))).resize((PW, PH)).convert('RGBA')
        else:
            bg = Image.new('RGBA', (PW, PH), (196, 214, 232, 255)); ImageDraw.Draw(bg).rectangle((0, GY, PW, PH), fill=(118, 150, 96, 255))
        pics = []
        for f, ((bi, x), fx) in enumerate(zip(T, frames)):
            age = f - t_hit; dk = 0.62 * (min(1, (f - t_go + 6) / 6) if f < t_go + 1 else 1 if age < 8 else max(0, 1 - (age - 8) / 12)) if f >= t_go - 6 else 0
            im = Image.blend(bg, Image.new('RGBA', bg.size, (18, 22, 48, 255)), dk) if dk > 0 else bg.copy()
            im.alpha_composite(fx, (X0 + ox, GY + oy)); c = cell(bi); im.alpha_composite(c, (round(X0 + x - ax), round(GY - ay)))
            if 0 <= age < 3: im = Image.blend(im, Image.new('RGBA', im.size, (255, 252, 230, 255)), 0.35 * (1 - age / 3))
            pics.append(im.convert('RGB'))
        pics = [pics[0]] * 12 + pics + [pics[-1]] * 12
        if shutil.which('ffmpeg'):                             # (PIL's own GIF palette greyed the figure; ffmpeg's palette of the whole clip keeps it)
            with tempfile.TemporaryDirectory() as td:
                for i, p in enumerate(pics): p.save(f'{td}/{i:04d}.png')
                vf = 'split[a][b];[a]palettegen=max_colors=256:stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a' if a.preview.endswith('.gif') else 'crop=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p'
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{td}/%04d.png', '-vf', vf] + (['-loop', '0'] if a.preview.endswith('.gif') else ['-c:v', 'libx264', '-crf', '16']) + [a.preview], check=True)
        else:
            pics[0].save(a.preview, save_all=True, append_images=pics[1:], duration=round(1000 / FPS), loop=0)
        print(f'dashfx: preview {a.preview}')


if __name__ == '__main__':
    main()
