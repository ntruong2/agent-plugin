"""creature: a monster, an animal or a person drawn straight in 2D - no 3D model of it is made. One design in the look of a picture of yours;
its walk drawn on the poses of a plain MANNEQUIN (a dog given the design's own proportions; a bald man, woman or child, or one of their builds - chosen from "what"
when the spec leaves "mannequin" out); any other animation as a sheet of four moments said in words. A side-scrolling game's frames face
right - a game flips them; "view": "above" draws the walk seen from above in 8 facings (or 4), "pixel": 96 as pixel art.

  a four-legged creature ("mannequin": "dog")                 a person ("mannequin": "man" | "woman" | "child" | "old_man" | "dwarf" ... PEOPLE)
    design → mannequin (LOOK) → walk → sheets                   mannequin → design → walk → sheets

    python creature.py design    MON.json [--yes] [--again]   PAID (OpenAI, ~$0.06): <name>/design.png, in the look of the spec's "style" picture
                                                              (a person: standing as the mannequin stands and of its build - `mannequin` first;
                                                              seen from above: its turnaround - front, side, back - ~$0.09)
    python creature.py mannequin MON.json                     free: the mannequin's walk rendered (<name>/mannequin/render) and laid out as the guide
                                                              <name>/walk-guide.png. An animal: given the design's leg length, body depth and neck - LOOK
    python creature.py walk      MON.json [--yes] [--again]   PAID (~$0.06): the design drawn on the guide's poses -> out/walk.png
                     [--only south-east,east]                 (from above or as pixel art: one picture a facing - a sheet - each ~$0.07; --only for some)
    python creature.py pixeldesign MON.json [--yes] [--again]   PAID (~$0.07), with "pixel": the character drawn once as pixel art on the walk's grid;
                                                              every sheet of `walk` is then drawn as it
    python creature.py sheet     MON.json KIND [--yes] [--again]
                                                              PAID (~$0.06): the spec's "sheets"[KIND] - four moments in words -> out/KIND.png
    python creature.py action    MON.json NAME [--yes] [--again] [--only south-east]
                                                              PAID (~$0.06; from above ~$0.07 a facing): the spec's "actions"[NAME] drawn on the mannequin's
                                                              renders of it -> out/NAME.png (from above: out/NAME-<facing>.png)
    python creature.py sit       MON.json [--yes] [--again]   PAID (~$0.08 a sheet of four facings), with "sit" (a person seen from above): the seated views
                                                              drawn on the mannequin sitting -> frames/sit-<facing>.png for seat.py, out/sit-<facing>.png
    python creature.py cut       MON.json                     free: every drawn sheet cut again -> out/*.png, out/creature.json
    python creature.py preview   MON.json                     free: out/preview.gif - the walk moving at its own step over marked ground, then each sheet

The spec: {"name": "boar", "style": "hero.png", "what": "a stout wild boar ... standing on its four legs.", "height": 82,
           "frames": 8, "mannequin": "dog", "sheets": {"hurt": {"moments": "it is struck and ... FIRST: ... FOURTH: ...", "height": 84}}}
  height     how tall the walk's first frame is in the game, px; a sheet's own "height" is its FIRST frame's (0 or left out: the walk's "height" - give
             it when the sheet's first moment is not standing up as the walk does). Every picture is scaled on its own: the model draws its figures at
             a different size in each. "hang": true - a floating thing's frames hang from their tops instead of standing on their bottoms
  mannequin  "dog" (every animal that stands on straight legs under its body - a wolf, a boar, a stag), "lizard" (legs out to the sides and a long
             tail - a lizard, a newt, a crocodile), a person (PEOPLE below: "man", "woman", "child", "old_man", "curvy_woman", "dwarf", "chibi" ...), a .glb of your own (an animal's), or false for a creature with no walk of
             this kind (a blob, a cloud: sheets only). Each animal's is fitted to the design: its legs' length, its body's depth
  turn       a person: degrees the body is turned toward the viewer as it walks sideways (45; 0 a flat profile)
  view       "side" (default) or "above": a game seen from above ("pitch" 30) - "facings" 8 | 4 | "cardinal", "mirror": true flips the west ones;
             a person's "actions" are drawn in every facing, and "sit": true draws it seated (a main character on the mannequin)
  pixel      the figure's height in sprite pixels (64-192; a lizard's: its length): the walk drawn as pixel art, on the mannequin reduced to those pixels ("colours": 32)
             - we recommend the character's own 3D model for pixel art instead (charpipe.py + pixelart.py); "pixel_ok": true drops the NOTE saying so
  redo_below 0.5: a person's frame overlapping the mannequin less is named by `cut` (clothes and hair are not on the bare mannequin: 0.75 is a
             render's). An animal has none - look at it
  style_words  how the style picture is drawn, in words, if the drawing drifts from it
  front, face  a person seen from above: its own picture standing from the front (its look - and its style unless "style" is given) and its face
             close up; `design` draws its turnaround on the mannequin (front, side, back), and each facing is drawn from the view nearest it
  sun_disc   seen from above: the RADIUS in degrees (half the width) of the sun the mannequin's 3D shadow - the figure's shadow - is rendered from (4.5; 0.27 the real sun's, sharp)

Files go to <the spec's folder>/<name>/. Reference: reference/creature.md."""
import argparse, filecmp, json, math, os, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from PIL.PngImagePlugin import PngInfo
from scipy import ndimage
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import charpipe as CP, charlib as CL          # noqa: E402
STANCE = 0.62                                 # of a step, each paw is on the ground (render_char.html legPose: phase < STANCE)
NEAR = {'fore': 0.75, 'hind': 0.5}            # the near legs' (red: the right ones, RF and RH) place in the step - render_char.html PHASE
PLANS = ('lizard',)                    # other body plans: a Tripo-made mannequin with its own rig, its walk made on it (render_char.html loadPlan), fitted to the design
PEOPLE = ('man', 'woman', 'boy', 'girl', 'child', 'toddler', 'muscular_man', 'muscular_woman', 'heavy_man', 'heavy_woman', 'old_man', 'old_woman',
          'tall_man', 'tall_woman', 'curvy_woman', 'idol_man', 'idol_woman', 'dwarf', 'giant', 'chibi'); PACE = 0.6                # the person mannequins; of a person's step, each foot is on the ground (only a fallback now)
PEOPLE_SAID = ', '.join(f'"{p}"' for p in PEOPLE)
DIRS8 = ['south', 'south-east', 'east', 'north-east', 'north', 'north-west', 'west', 'south-west']
ANGLE = {'east': 0, 'north-east': 45, 'north': 90, 'north-west': 135, 'west': 180, 'south-west': 225, 'south': 270, 'south-east': 315}   # on the ground, degrees
VIEWS = {'south': "walks straight toward the viewer, DOWN the picture - a FRONT view: we see its face and its front",
         'south-east': "walks toward the LOWER RIGHT of the picture - a three-quarter FRONT view: we see its front and its right side",
         'east': "walks to the RIGHT - seen from its right side",
         'north-east': "walks toward the UPPER RIGHT, AWAY from the viewer - a three-quarter BACK view: we see its back and its right side, the back of its head",
         'north': "walks straight AWAY from the viewer, UP the picture - a BACK view: we see its back and the back of its head",
         'north-west': "walks toward the UPPER LEFT, AWAY from the viewer - a three-quarter BACK view: we see its back and its left side, the back of its head",
         'west': "walks to the LEFT - seen from its left side",
         'south-west': "walks toward the LOWER LEFT of the picture - a three-quarter FRONT view: we see its front and its left side"}
GRID = {2: (2, 1), 3: (3, 1), 4: (4, 1), 5: (3, 2), 6: (3, 2), 7: (4, 2), 8: (4, 2)}; SHEET = (1536, 1024)          # (3: an action only - the poses joining two moves)
GMS = {}                                      # each facing's guide masks
OVER = {}                                     # each facing's frames' overlap with the mannequin, as cut ("redo_below" - 0.5 - marks a frame that left the pose)
LIMBS_P = ("RIGHT arm is RED and its RIGHT leg YELLOW, its LEFT arm is BLUE and its LEFT leg GREEN")   # a person mannequin's limbs (render_char.html setPlain:
# a person mannequin's only face: two black dots, its eyes (render_char.html's plainEyes) - which way the face looks, and where neither shows, its back
EYES = ("two small BLACK DOTS on the front of its head are its EYES - they show which way its face looks; where they cannot be seen, its face is turned "
        "away and the back of its head shows")
EYES_A = "a small BLACK DOT on each side of its head is an EYE - it shows which way the head is turned"
MARKS = "grey, red, yellow, blue or green"           # an arm and a leg of one colour ran into each other; an animal's fore legs as its arms - seen from the front they overlap)
LIMBS_A = "RIGHT fore leg is RED and its RIGHT hind leg YELLOW, its LEFT fore leg is BLUE and its LEFT hind leg GREEN"
PLAIN = 'a plain mannequin, every limb its own colour'
# A SWORD IN THE HAND (a person's "sword"): a plain MAGENTA STICK on the mannequin, as long as the sword, held in the fist by one end - like the
# mannequin, it only says WHERE (the user: "a stick, like the mannequin"). What the sword looks like is the DESIGN's: the walk is drawn with the sword
# the character holds in its design, along the stick. Sizes in metres: the whole sword, the handle
# held point forward and down, as a drawn sword is carried walking - the longer, the steeper, its point clear of the ground (grip: degrees about the
# hand's z; +90 trailed it flat behind, -90 held it flat ahead, -130 and -160 across the chest - looked at in the renders, 2026-11-28)
SWORDS = {'small': dict(length=0.55, grip_len=0.11, grip=[0, 0, -25]), 'medium': dict(length=0.9, grip_len=0.15, grip=[0, 0, -40]),
          'large': dict(length=1.3, grip_len=0.28, grip=[0, 0, -60])}
# the bodies after the first five: made with API credits Tripo gave (2026-12-03) - they wear plain fitted shorts (a woman a sports top too) of their own grey
HEIGHT_M = {'man': 1.75, 'woman': 1.65, 'boy': 1.55, 'girl': 1.5, 'child': 1.25, 'toddler': 0.95,
           'muscular_man': 1.85, 'muscular_woman': 1.72, 'heavy_man': 1.75, 'heavy_woman': 1.62, 'old_man': 1.68, 'old_woman': 1.55,
           'tall_man': 1.9, 'tall_woman': 1.8, 'curvy_woman': 1.68, 'idol_man': 1.78, 'idol_woman': 1.65, 'dwarf': 1.35, 'giant': 2.6, 'chibi': 1.0}
# THE BOY AND THE GIRL (about twelve: the child's head is too big for them, the grown-ups' too small - the user). One model, the boy's: the girl is it with
# the shoulders narrower and the hips a little wider (her own turnaround, a bare figure of a twelve-year-old girl, OpenAI's safety check turned down)
GLB = {'girl': 'boy'}; SHAPE = {'girl': {'shoulder_wide': 0.88, 'hip_wide': 1.12}}      # (mannequin.json's words: a mannequin rendered before the four colours has other words - rendered again)
HEAD_MAX = 64                                 # a person's frame is moved at most this far across to put its head over the mannequin's (px of the sheet)
STYLE = ("in exactly the drawing style of image 1: the same line - its weight and its colour - the same way of shading, the same colours and the same degree of realism. "
         "A finished illustration: not pixel art, not a 3D render")


def load(path):
    p = Path(path).resolve(); s = json.loads(p.read_text())
    for k in ('name', 'what'):
        if not s.get(k): sys.exit(f'spec: "{k}" is missing')
    s['height_given'] = bool(s.get('height'))
    if 'mannequin' not in s: s['mannequin'], s['mannequin_by'] = CL.who_of(s['what'])          # left out: the one "what" names (a man, a woman, a child, a four-legged animal)
    s.setdefault('frames', 8); s.setdefault('sheets', {}); s.setdefault('height', 96); s.setdefault('redo_below', 0.5); s['person'] = s['mannequin'] in PEOPLE
    s['plan'] = s['mannequin'] if s['mannequin'] in PLANS else None
    if 'per_sheet' not in s:
        # 8 TO A SHEET BY DEFAULT, from the side and from above (the user); 4 for steadier moves - each figure twice as tall, closer to the mannequin
        # and alike from frame to frame (a main character with many moves; from above, when a facing's frames turn about between the sheet's rows).
        # Pixel art lays out its own sheets. A set laid out before keeps its own (its walk-guide.json says how), so it is not drawn again
        wg = p.parent / s['name'] / 'walk-guide.json'
        try: old = json.loads(wg.read_text()).get('per_sheet', 8) if wg.exists() else None
        except ValueError: old = None
        s['per_sheet'] = old or 8
    if s['per_sheet'] not in (4, 8): sys.exit('spec: "per_sheet" is 8 (two rows of four, ~$0.06 a sheet: the default) or 4 (one row: each figure twice as tall - steadier from frame to frame)')
    if s.get('view') == 'above' or s.get('pixel'):
        if not 4 <= s['frames'] <= 32: sys.exit('spec: "frames" is from 4 to 32 - more than a sheet holds are drawn on more sheets, the frames dealt round them')
        if s.get('pixel'): s['per_sheet'] = 8          # (its own sheets: `pixel_guides`)
    elif not 4 <= s['frames'] <= 32: sys.exit('spec: "frames" is from 4 to 32 - more than "per_sheet" (8, or 4) are drawn on more sheets')
    s.setdefault('view', 'side')
    if s['view'] not in ('side', 'above'): sys.exit('spec: "view" is "side" (the default: a side-scrolling game, the frames facing right) or "above" (a game seen from above, '
                                                    '30° down: every facing drawn)')
    s['above'] = s['view'] == 'above'
    if s['above']:
        if 'turn' in s: sys.exit('spec: "turn" (the body turned toward the viewer) goes with "view": "side" - seen from above every facing is drawn')
        s['turn'] = None; s.setdefault('pitch', 30)
        fc = {8: 8, '8': 8, 4: 'diagonal', '4': 'diagonal', 'diagonal': 'diagonal', 'cardinal': 'cardinal'}.get(s.get('facings', 8))
        if fc is None: sys.exit('spec: "facings" is 8 (the default), 4 or "diagonal" (south-east, south-west, north-east, north-west) or "cardinal" (south, east, north, west)')
        s['dirs'] = list(CP.DIAGONALS) if fc == 'diagonal' else list(CP.CARDINALS) if fc == 'cardinal' else list(DIRS8)
        m = s.get('mirror', False); m = ['west', 'north-west', 'south-west'] if m is True else (m or [])
        s['mirrored'] = [x for x in m if x in s['dirs'] and CP.PAIR.get(x) in s['dirs']]
        bad = [x for x in s['mirrored'] if CP.PAIR[x] in s['mirrored']]
        if bad: sys.exit(f'spec: "mirror" lists facings flipped from their pair, not both of a pair: {bad}')
    else:
        s.setdefault('turn', 45); s['dirs'] = ['east']; s['mirrored'] = []
    s['drawn'] = [x for x in s['dirs'] if x not in s['mirrored']]
    s['pixel'] = int(s.get('pixel') or 0)
    sw = s.get('sword')
    if sw:
        sw = {'size': sw} if isinstance(sw, str) else dict(sw); sw['size'] = {'s': 'small', 'm': 'medium', 'l': 'large'}.get(str(sw.get('size', 'medium')).lower()[:1], sw.get('size'))
        if sw['size'] not in SWORDS: sys.exit('spec: "sword" is "small" (a short sword, 0.55 m), "medium" (an arming sword, 0.9 m) or "large" (a greatsword, 1.3 m) - or {"size": .., "hand": "right"}')
        if not s['person']: sys.exit('spec: "sword" goes with a person\'s mannequin (' + PEOPLE_SAID + ')')
        if s['mirrored']: sys.exit('spec: with a "sword" in one hand no facing can be flipped from its pair - the sword would change hands. Take "mirror" out')
        sw.setdefault('hand', 'right')
        sw['shape'] = {**SWORDS[sw['size']], **{k: float(sw[k]) for k in ('length', 'grip_len') if k in sw}}      # ("length", "grip_len": metres of its own - an umbrella 0.75)
    s['sword'] = sw or None
    acts = s.get('actions') or {}
    if acts:
        if not s['person']: sys.exit('spec: "actions" (a Mixamo clip on the mannequin) go with a person\'s mannequin (' + PEOPLE_SAID + '); an animal\'s moves are "sheets"')
        if s['above'] and s['pixel']: sys.exit('spec: "actions" seen from above as pixel art - the character\'s own 3D model (charpipe.py + pixelart.py); on the mannequin from above they are painted')
        for n_, a_ in acts.items():
            if s['above'] and (a_.get('trail') or a_.get('still')):
                sys.exit(f'spec: action "{n_}" - "{"trail" if a_.get("trail") else "still"}" goes with the side view for now; seen from above an action is drawn in every facing without it')
            if a_.get('between'):
                bt = a_['between']
                if a_.get('fbx') or a_.get('glb') or not (isinstance(bt, list) and len(bt) == 2):
                    sys.exit(f'spec: action "{n_}" - "between": [from, to], two of "idle", "walk", an action\'s name or "<action>:end" (its last pose) - and no "fbx": '
                             'its poses are made from the two ends')
                a_.setdefault('frames', 3)
            elif a_.get('glb'):
                g_, _, c_ = str(a_['glb']).partition('#')
                if not c_: sys.exit(f'spec: action "{n_}" - "glb" names the clip: "other-rig.glb#jump_cut" (a rig with Mixamo\'s bone names)')
                a_['glb'] = str((p.parent / g_).resolve()) + '#' + c_
            elif a_.get('fbx'): a_['fbx'] = str((p.parent / a_['fbx']).resolve())
            else: sys.exit(f'spec: action "{n_}" needs "fbx" (a Mixamo FBX of the move), "glb" (another rig\'s clip: "rig.glb#name") or "between": [from, to]')
            a_.setdefault('frames', 8); a_.setdefault('t0', 0.0); a_.setdefault('t1', None); a_.setdefault('words', n_); a_.setdefault('fps', 12); a_.setdefault('loop', False)
            if not 3 <= a_['frames'] <= 32: sys.exit(f'spec: action "{n_}" - "frames" is from 3 to 32')
            if a_.get('hold', True) not in (True, False, 'back') and not (isinstance(a_.get('hold'), dict) and a_['hold'].get('kind') in ('pistol', 'watergun', 'sword', 'umbrella')): sys.exit(f'spec: action "{n_}" - "hold" is "back" (the sword slung across the back, both hands free: '
                                                                            'a ladder) or false (nothing held); left out, the sword is in the hand')
    s['actions'] = acts
    if not s.get('above') and 'stand' in acts:          # (a side view's standing picture is out/stand.png - an action of that name would write over it)
        sys.exit('spec: action "stand" - seen from the side the standing picture is already the design cut out (out/stand.png); name the action otherwise')
    s['idle_from'] = s.get('idle_from', 'stand')
    if s.get('above') and s.get('person') and s['idle_from'] not in acts:
        print(f'NOTE: no "{s["idle_from"]}" action - the idle will be the walk paused mid-step (a foot up). For a standing pose (~$0.07 a facing): '
              '"actions": {"stand": {"between": ["idle", "idle"], "frames": 3, "words": "standing still, relaxed, both feet on the ground, arms at the sides"}}')
    # SEATED (a person seen from above: "sit": true, or charpipe.py's seat options {...}) - the mannequin bent into sitting in every facing (charpipe.py sit,
    # free), drawn over (`sit`, PAID) and put on a prop's seat by seat.py, as a character made over its own 3D model is
    if s.get('sit'):
        if not (s['person'] and s['above']): sys.exit('spec: "sit" - a person seen from above ("view": "above"); seen from the side a seated pose is a "sheets" entry or an action (Quaternius\'s "Sitting")')
        if s['pixel']: sys.exit('spec: "sit" with "pixel" - pixel art goes on the character\'s own 3D model (charpipe.py sit + pixelart.py)')
    s['sit'] = s.get('sit') or None
    # THE CHARACTER'S OWN PICTURES (a person seen from above): "front" - it standing, whole, from the front, in the look it is to have (then "style" is
    # needed only to bring it to another game's look); "face" - its face close up. `design` draws its turnaround on the mannequin from them
    for k in ('front', 'face'):
        if s.get(k):
            f_ = (p.parent / s[k]).resolve()
            if not f_.exists(): sys.exit(f'spec: "{k}" {f_} is not there')
            s[k] = str(f_)
    if s['pixel'] and not s.get('pixel_ok'):
        print('NOTE: pixel art - we recommend the character\'s own 3D model, from the side or from above (Tripo: charpipe.py + pixelart.py, as the Rain Girl '
              'game was made); the mannequin is for painted sprites. Shrunk to sprite pixels it leaves the image model too little to follow (a held umbrella '
              'hung down in three frames of eight; a walk\'s legs came out wrong). ("pixel_ok": true to go on quietly)')
    if s['pixel'] and not 64 <= s['pixel'] <= 192: sys.exit('spec: "pixel" is the figure\'s height in sprite pixels (a lizard\'s: its length), 64 to 192 (the image model keeps to its squares no smaller)')
    d = p.parent / s['name']; d.mkdir(parents=True, exist_ok=True); (d / 'out').mkdir(exist_ok=True); return s, d, p.parent


def design_facing(s):
    """the facing a person's design is drawn in: the side view's east; from above the three-quarter front (south-east), where face and side both show"""
    return 'east' if not s['above'] else 'south-east' if 'south-east' in s['dirs'] else s['dirs'][0]


def blank(d):
    g = d / 'blank.png'
    if not g.exists(): Image.new('RGB', SHEET, 'white').save(g)
    return g


def draw(what, P, imgs, out, size):
    """one OpenAI picture (charpipe's gpt); its safety check turning it down three times running stops the step with a word, not a traceback"""
    try: return CP.gpt(P, imgs, out, size)
    except CP.Refused: sys.exit(f'{what}: turned down by OpenAI\'s safety check three times - {out.name} left as it was. Run it again later, or say '
                                f'it in other words in the spec ("what", or the sheet\'s "moments")')


def design(s, d, root, args):
    if s['person'] and s['above'] and not s['pixel']: return design_turn(s, d, root, args)
    out = d / 'design.png'
    if out.exists() and not args.again: return print(f'design: {out} is there (--again to draw it anew)')
    if not s.get('style'): sys.exit('spec: "style" is missing - a picture drawn in the look the creature is to have (a character of the game)')
    if not CP.gate(args, 'design: one OpenAI picture, about $0.06'): return
    # "style": a picture to draw in its look - or, for a person, the look in WORDS (no picture): a picture sets the line, the shading and how
    # real it is, and words asking for another look lose to it (the user, of an anime heroine drawn on the rain girl's picture: "more anime" -
    # "the style prompting has to be different")
    pic = root / s['style']; by_words = s['person'] and not (pic.suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp') and pic.exists())
    if not by_words and not pic.exists(): sys.exit(f'spec: "style" {pic} is not there - a picture of the look, or (a person) the look in words')
    words = (f"in this drawing style: {s['style']}. A finished illustration: not pixel art, not a 3D render" + (f" ({s['style_words']})" if s.get('style_words') else '')
             if by_words else STYLE + (f" ({s['style_words']})" if s.get('style_words') else '')); imgs = [] if by_words else [pic]
    if s['person']:                       # a person is drawn to the mannequin: standing as it stands, of its build (an animal's mannequin is fitted to the design instead)
        idle = d / f'mannequin/render/idle-{design_facing(s)}.png'
        if not idle.exists(): sys.exit('design: a person - `mannequin` first (the design is drawn standing as the mannequin stands)')
        imgs.append(idle)
        game = 'game seen from above' if s['above'] else 'side-scrolling game'
        P = (("" if by_words else f"Image 1 is a character of a {game}, shown for its DRAWING STYLE only. ") + f"Image {1 if by_words else 2} is a plain grey mannequin, shown for its VIEW and its BUILD only: the new "
             "character stands exactly as the mannequin stands - seen from the same height, turned the same way, facing the same way, the arms hanging at the sides - and has the mannequin's height, proportions "
             f"and build under its clothes (the mannequin's colours only mark its limbs: its right arm red, right leg yellow, left arm blue, left leg green). "
             + (f"The MAGENTA stick in the mannequin's {s['sword']['hand'].upper()} hand marks what the character holds - a sword, or what the words below put in that hand "
                "(an umbrella, a staff): the character holds it there, as the stick is held, as long as the stick, as the words below say it is - nothing magenta. "
                if s.get('sword') else '') + f"Draw a new CHARACTER for {'a ' + game if by_words else 'the same game'} {words}: {s['what']} "
             "ONE character, whole from head to feet, in the middle of the picture, small enough that there is white all round it. Plain pure white background, no ground, no shadow, "
             f"no text, no frame, and nothing of {'the' if by_words else 'image 1 or of the'} mannequin's grey or colours in the picture.")
    else:
        P = (f"Image 1 is a character of a side-scrolling game, shown for its DRAWING STYLE only. Draw a CREATURE for the same game {words}: {s['what']} "
             "ONE creature, whole, seen from the side and FACING RIGHT, in the middle of the picture, small enough that there is white all round it. "
             "Drawn seriously as a real living thing with believable anatomy and materials - not a mascot, not a sticker; not gory or horrible either. "
             "Plain pure white background, no ground, no shadow, no text, no frame, and nothing of image 1 in the picture.")
    (d / 'design-prompt.txt').write_text(P); c = draw('design', P, imgs, out, '1024x1024'); print(f'design: {out}  ${c:.2f} - look at it before anything is drawn from it')
    if not s['person'] and (d / 'walk-guide.png').exists(): print('design: the walk guide was fitted to the design before this one - run `mannequin` again before `walk`')


TURN = ('front', 'side', 'back')
TURN_FACING = {'front': 'south', 'side': 'east', 'back': 'north'}


def turn_views(d):
    """the turnaround's three views as cut (`design` of a person seen from above): {view: path} - or None for a set drawn from one design picture"""
    T = {v: d / f'design-{v}.png' for v in TURN}
    return T if all(f.exists() for f in T.values()) else None


def design_turn(s, d, root, args):
    """PAID (~$0.09): A PERSON SEEN FROM ABOVE - ITS TURNAROUND ON THE MANNEQUIN, as the 3D way's `turnaround`: the mannequin standing seen by the game's camera from the
    front, its right side and behind, laid side by side (turn-guide.png), the character drawn over the three - its own build the mannequin's, from its "front"
    picture (and "face") or from the words. -> design-front.png, design-side.png, design-back.png (design.png: the front). Each facing is then drawn with the
    view nearest it (the user: one SE picture left the backs and sides to guesswork)"""
    out = d / 'design-turn.png'
    if out.exists() and not args.again and turn_views(d): return print(f'design: {out} is there (--again to draw it anew)')
    R = d / 'mannequin/render'; ren = {v: R / f'idle-{TURN_FACING[v]}.png' for v in TURN}
    if not all(f.exists() for f in ren.values()): sys.exit('design: a person - `mannequin` first (the turnaround is drawn on the mannequin standing)')
    pic = root / s['style'] if s.get('style') else None; pic = pic if pic and pic.suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp') and pic.exists() else None
    front, face = s.get('front'), s.get('face')
    if not front and not s.get('style'): sys.exit('spec: "front" (the character standing, from the front, in its look) or "style" (a picture of the look, or the look in words) is missing')
    fr = {v: Image.open(f).convert('RGBA') for v, f in ren.items()}; bb = {v: f.getbbox() for v, f in fr.items()}
    W = max(b[2] - b[0] for b in bb.values()); H = max(b[3] - b[1] for b in bb.values()); cl = cells(3); _, _, cw, ch = cl[0]; k = min((cw - 80) / W, (ch - 160) / H)
    g = Image.new('RGB', SHEET, 'white')
    for (cx, cy, _, _), v in zip(cl, TURN):
        c = fr[v].crop(bb[v]); c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS); g.paste(c, (cx + (cw - c.width) // 2, cy + ch - 80 - c.height), c)
    gp = d / 'turn-guide.png'; g.save(gp)
    imgs = [gp]; said = []
    if front: imgs.append(Path(front)); said.append(f"Image {len(imgs)} is the CHARACTER, standing, from the front: WHO it is - its face, hair, clothes, colours and everything it wears"
                                                   + ("" if pic or (s.get('style') and not pic) else " - and its drawing style") + ". Its own proportions in it do not count: the build is the mannequin's")
    if pic: imgs.append(pic); said.append(f"Image {len(imgs)} is a character of the game, shown for its DRAWING STYLE only - draw in exactly its style: its line, its shading, "
                                          "its colours and degree of realism" + (f" ({s['style_words']})" if s.get('style_words') else ''))
    if face: imgs.append(Path(face)); said.append(f"Image {len(imgs)} is the character's FACE close up - draw the face exactly so")
    style = (f" Drawn in this drawing style: {s['style']}" + (f" ({s['style_words']})" if s.get('style_words') else '') + "." if s.get('style') and not pic else
             f" Drawn in exactly the drawing style of image 2" + (f" ({s['style_words']})" if s.get('style_words') else '') + "." if front and not pic else '')
    P = (f"Image 1 is a TURNAROUND SHEET: a plain bald MANNEQUIN of a {WHO[s['mannequin']]} standing, shown three times side by side, each seen by a game's camera from ABOVE, "
         f"looking about {s['pitch']} degrees down: on the LEFT from the FRONT (facing the viewer), in the MIDDLE from its RIGHT SIDE (facing RIGHT), on the RIGHT from "
         f"BEHIND (its back to the viewer). It has no hair and no clothes - it shows only the three VIEWS and the BUILD; {EYES}. Its {LIMBS_P}; the rest of it is grey. "
         + ' '.join(w + '.' for w in said) +
         " Draw the character three times - one in place of each mannequin, exactly at its place and size, standing exactly as it stands, turned exactly as it is turned "
         "(the front, its right side, its back), the arms hanging at the sides - with the mannequin's height, proportions and build under its clothes. The side and the back "
         "drawn as they must be to belong to the front: the back of the hair and of every garment, how each garment goes round the body. The same character in all three: "
         f"the same face, hair, clothes and colours.{style} A finished illustration: not pixel art, not a 3D render. The character: {s['what']} "
         f"Each one whole from head to feet, none touching another or the sheet's edge. NOTHING of the mannequin shows: none of its {MARKS}, no bald head, no bare body. "
         "Plain pure white background, no ground, no shadow, no lines, no text.")
    if not CP.gate(args, f'design: the turnaround - one OpenAI picture, about ${0.07 + 0.02 * (len(imgs) - 1):.2f}'): return
    (d / 'design-prompt.txt').write_text(P); c = draw('design', P, imgs, out, f'{SHEET[0]}x{SHEET[1]}')
    im = Image.open(out).convert('RGB'); im = im if im.size == SHEET else im.resize(SHEET, Image.LANCZOS)
    for i, ((cx, cy, cw_, ch_), v) in enumerate(zip(cl, TURN)):
        cc, m = figure_in_cell(out, im, (cx, cy, cw_, ch_), i, 3, '`design --again`'); f = cut_out(cc, m); f = f.crop(f.getbbox())
        bg = Image.new('RGBA', (f.width + 80, f.height + 80), (255, 255, 255, 255)); bg.alpha_composite(f, (40, 40)); bg.convert('RGB').save(d / f'design-{v}.png')
    shutil.copy(d / 'design-front.png', d / 'design.png')
    print(f'design: {out}  ${c:.2f} - the turnaround: design-front.png, design-side.png, design-back.png. LOOK at the three (the same person, the back belonging to the front) and SHOW them - the clothes as the user\'s picture or words have them: every facing is drawn from these; `design --again` (PAID) if not - before `walk`')


def refs_for(s, d, x, w='character'):
    """THE PICTURES A FACING IS DRAWN FROM (after the pose sheet): with a turnaround, the view nearest it first - the front for the south ones (and the face),
    the side for east and west, the back for the north ones (and the front, for the clothes' colours and details) - else the design. -> [(path, words)]"""
    T = turn_views(d)
    if not T: return [(d / 'design.png', f"a {w} of a game, drawn standing - it shows WHO it is, not the view")]
    face = [(Path(s['face']), "its FACE close up - the face exactly so")] if s.get('face') else []
    if x.startswith('south'): return [(T['front'], "the character standing, seen by the same camera from the FRONT")] + face
    if x in ('east', 'west'): return [(T['side'], "the character standing, seen by the same camera from its SIDE (facing right)"), (T['front'], "the character from the FRONT")]
    return [(T['back'], "the character standing, seen by the same camera from BEHIND"), (T['front'], "the character from the FRONT - the colours and details of its clothes")]


def refs_words(refs):
    return (' '.join(f"Image {i + 2} is {w}." for i, (_, w) in enumerate(refs)) + (" They show WHO it is and how it looks from each side - the pose and the way it faces "
            "come from image 1 alone. " if len(refs) > 1 or turn_like(refs) else ' '))


def turn_like(refs):
    return any(Path(p).name.startswith('design-') for p, _ in refs)


def between_sheet(k):
    return BETWEEN_SHEET.replace(' Image 3 ', f' Image {k} ').replace("image 3's", f"image {k}'s").replace("pose in the same cell of image 3", f"pose in the same cell of image {k}")


# ---- the design's build, read off its picture ------------------------------------------------------------------------------------------
def build(d):
    """the design's build in its own picture's px (it faces right; y down): the ground, where its fore and hind feet stand, its back, its belly, its nose"""
    m = CL.white_key(Image.open(d / 'design.png').convert('RGB')); ys, xs = np.nonzero(m); x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1; H = y1 - y0
    foot = m[y1 - max(4, round(H * 0.035)):y1].any(0); runs = []; x = 0
    while x < len(foot):
        if foot[x]:
            a = x
            while x < len(foot) and foot[x]: x += 1
            if runs and a - runs[-1][1] < 6: runs[-1][1] = x
            else: runs.append([a, x])
        x += 1
    c = [(a + b) / 2 for a, b in runs]
    if len(c) < 2: sys.exit(f'mannequin: {len(c)} feet found on the ground in {d / "design.png"} - the design must stand on four legs, seen from the side')
    g = max(range(len(c) - 1), key=lambda i: c[i + 1] - c[i]); hx, fx = float(np.mean(c[:g + 1])), float(np.mean(c[g + 1:])); L = fx - hx
    col = np.nonzero(m[:, round((hx + fx) / 2)])[0]; back, belly = float(col.min()), float(col.max())
    nose = (x1 - 1.0, float(np.nonzero(m[:, x1 - 3])[0].mean()))
    return dict(L=L, leg=y1 - belly, depth=belly - back, nose_up=back - nose[1], nose_out=nose[0] - fx, height=H, width=x1 - x0)


def plan_build(m):
    """a lizard's build off its picture seen from the side (`m` its mask, y down), in px - measured ALIKE on the design and on the plain mannequin's render, so
    their ratios compare: its BODY is what is left when everything thinner than 0.6 of its thickest part is peeled off (the legs, the tail's end) and grown back
    - the piece round that thickest point; its whole length, its body's depth (the middle of its middle two fifths: not a raised head or a tail's root) and how
    high its belly is off the ground there"""
    ys, xs = np.nonzero(m); ground = int(ys.max()); dt = ndimage.distance_transform_edt(m); r = 0.6 * float(dt.max())
    body = ndimage.distance_transform_edt(~(dt > r)) <= r; lab, k = ndimage.label(body); body = lab == lab[np.unravel_index(int(np.argmax(dt)), dt.shape)]
    by, bx = np.nonzero(body); x0, x1 = int(bx.min()), int(bx.max())
    cols = [np.nonzero(body[:, x])[0] for x in range(round(x0 + 0.3 * (x1 - x0)), round(x0 + 0.7 * (x1 - x0)) + 1)]
    depth = float(np.median([c.max() - c.min() + 1 for c in cols if len(c)])); belly = float(np.median([c.max() for c in cols if len(c)]))
    return dict(L=float(xs.max() - xs.min() + 1), depth=depth, clear=ground - belly)


def plan_fit(plan, des, man):
    """the plain mannequin made the design's build (render_char.html fitPlan), against the whole length: its legs as long as the design's belly is high off the
    ground, its body as deep. Each kept within bounds (legs 0.4-2.5, the body a half to twice): a picture that is measured wrong does not make a monster.
    (An unfitted mannequin's build is what gets drawn: a tarantula's short thick legs came out long, as the spider mannequin's)"""
    cl = lambda v, a, b: round(min(b, max(a, v)), 3)
    return {'legs': cl((des['clear'] / des['L']) / (man['clear'] / man['L']), 0.4, 2.5), 'thick': 1, 'body_y': cl((des['depth'] / des['L']) / (man['depth'] / man['L']), 0.5, 2)}


def cells(n):
    c, r = GRID[n]; cw, ch = SHEET[0] // c, SHEET[1] // r; return [(i % c * cw, i // c * ch, cw, ch) for i in range(n)]


def _red(f):
    a = np.asarray(f.convert('RGBA')).astype(int); return a, a[..., 3] > 128, (a[..., 0] > a[..., 2] + 60)


def paw_step(fr):
    """an animal's step, px of its renders a whole step: each near paw's place (the leg's lowest part) in the frames where render_char.html's gait has that
    leg on the ground - its phase (k/n + PHASE) % 1 under STANCE - a straight line through its place against the phase; the fore and the hind paw's lines
    given one slope (least squares), the paws drawn planted then slide least. → (px, {leg: its own}). Which near leg is which: by its COLOUR - the fore red,
    the hind yellow (render_char.html setPlain). A mannequin rendered before the four colours has both red: split by x then (left of the middle the hind),
    which on the four-colour wolf gave the two paws 214 and 136 px a step - a leg reaching under the body was taken for the other"""
    n = len(fr); X = {leg: [] for leg in NEAR}
    for f in fr:
        a, al, rd = _red(f); ys, xs = np.nonzero(al & rd); yel = (a[ys, xs, 1] > 0.55 * a[ys, xs, 0]) & (a[ys, xs, 1] > a[ys, xs, 2] + 40)     # (yellow: its green well over its blue - red's and grey's are level)
        if yel.sum() > 30 and (~yel).sum() > 30: parts = (('fore', ~yel), ('hind', yel))
        else:
            cut = (xs.min() + xs.max()) / 2
            for _ in range(8): cut = (xs[xs < cut].mean() + xs[xs >= cut].mean()) / 2
            parts = (('fore', xs >= cut), ('hind', xs < cut))
        for leg, sel in parts: y, x = ys[sel], xs[sel]; X[leg].append(float(x[y > y.max() - 6].mean()))
    num = den = 0.0; own = {}
    for leg, p0 in NEAR.items():
        t = np.array([(k / n + p0) % 1 for k in range(n)]); on = t < STANCE; t, x = t[on], np.array(X[leg])[on]
        num += float(((t - t.mean()) * (x - x.mean())).sum()); den += float(((t - t.mean()) ** 2).sum()); own[leg] = -float(np.polyfit(t, x, 1)[0])
    return -num / den, own


def foot_step(fr):
    """a person's step, px of its renders a whole step: the near foot (the red; the far one, half hidden behind the near leg, only if the near one tells
    nothing) is followed through the frames in which its lowest point is on the ground (the figures' lowest line, a few px either way). While the sole is FLAT
    (its lowest band as wide as the foot) the heel is where it was set down: the heel's place against the frame, a straight line, its slope. With fewer than two
    flat frames (a 4-frame walk) every frame on the ground counts - the heel, or where the heel would be under a toe still down. → (px, words) or None"""
    A = [_red(f) for f in fr]; n = len(fr); bot = [int(np.nonzero(al.any(1))[0][-1]) for _, al, _ in A]; top = min(int(np.nonzero(al.any(1))[0][0]) for _, al, _ in A)
    ground = max(bot); H = ground - top; tol, band = max(2, round(H * 0.004)), max(3, round(H * 0.007))
    for side, pick in (('near', lambda a, rd: rd), ('far', lambda a, rd: np.maximum(a[..., 1], a[..., 2]) > a[..., 0] + 60)):
        R = []
        for a, al, rd in A:
            ys, xs = np.nonzero(al & pick(a, rd))
            if not len(ys): R.append(None); continue
            lo = int(ys.max()); b = xs[ys > lo - band]; shoe = xs[ys > lo - round(H * 0.04)]
            R.append(dict(on=lo >= ground - tol, x0=int(b.min()), x1=int(b.max()) + 1, mid=(int(shoe.min()) + int(shoe.max()) + 1) / 2))
        on = [bool(r and r['on']) for r in R]
        if all(on) or not any(on): continue
        L = max(R[k]['x1'] - R[k]['x0'] for k in range(n) if on[k]); s0 = next(k for k in range(n) if on[k] and not on[k - 1]); ks = []
        while on[(s0 + len(ks)) % n] and len(ks) < n: ks.append(s0 + len(ks))        # the frames it is down in, in order (round the end of the walk too)
        flat = [k for k in ks if R[k % n]['x1'] - R[k % n]['x0'] >= 0.8 * L]
        use, how = (flat, 'flat') if len(flat) >= 2 else (ks, 'down') if len(ks) >= 2 else (None, None)
        if not use: continue
        heel = [R[k % n]['x0'] if k in flat or (R[k % n]['x0'] + R[k % n]['x1']) / 2 < R[k % n]['mid'] else R[k % n]['x1'] - L for k in use]
        return -float(np.polyfit(use, heel, 1)[0]) * n, f'the {side} foot\'s heel in {len(use)} frames{" with the sole flat" if how == "flat" else " on the ground"}'
    return None


def feet_step(feet):
    """a lizard's step, px of its renders a whole step: each near foot's place in the frames it is down in (render_char.html planFrames: "feet"),
    against the frame - one slope for all of them (least squares). → (px, words)"""
    n = len(feet); num = den = 0.0; own = {}
    for j in range(len(feet[0])):
        ks = [k for k in range(n) if feet[k][j]['down']]
        if len(ks) < 2: continue
        # (the frames it is down in, in order round the end of the walk: 6, 7, 0, 1 as 6, 7, 8, 9)
        gap = max(range(len(ks)), key=lambda i: (ks[i] - ks[i - 1]) % n if i else (ks[0] + n - ks[-1]))
        kk = np.array(ks[gap:] + [k + n for k in ks[:gap]], float); x = np.array([feet[int(k) % n][j]['x'] for k in kk])
        num += float(((kk - kk.mean()) * (x - x.mean())).sum()); den += float(((kk - kk.mean()) ** 2).sum()); own.setdefault(feet[0][j]['leg'], []).append(-float(np.polyfit(kk, x, 1)[0]) * n)
    return -num / den * n, 'the near feet in the frames they are down in (alone: ' + ', '.join(f'{k} {" ".join(f"{v:.0f}" for v in vs)}' for k, vs in own.items()) + ' px of the render)'


def plan_feet(s, d, x='east'):
    if not s.get('plan'): return None
    return json.loads((d / 'mannequin/render/render.json').read_text())['feet'][x]


def step_of(fr, person=False, feet=None):
    """how far ONE whole step carries the mannequin, px of its renders - what the game moves it while its walk goes round once, so that a foot on the
    ground stays where it was set down: measured only in the frames in which the foot IS on the ground (paw_step, foot_step). → (px, how it was measured)
    (It was a foot's whole sweep, max - min over ALL frames, / the share of the step it is down: the stag's least x came from a frame with the paw up - 3 %
    long; a person's foot rolls heel to toe, its lowest point going forward along it - 7-11 % short; and 6 or 4 frames missed touch-down and lift-off.)"""
    if feet: return feet_step(feet)
    if not person:
        v, own = paw_step(fr); return v, f'the near paws in the frames they are down in (alone: the fore {own["fore"]:.0f}, the hind {own["hind"]:.0f} px of the render)'
    got = foot_step(fr)
    if got: return got
    xs = []
    for f in fr:
        _, al, rd = _red(f); ys, xx = np.nonzero(al & rd); xs.append(float(xx[ys > ys.max() - 6].mean()))
    return (max(xs) - min(xs)) / PACE, 'ROUGHLY: no foot was seen on the ground in two frames - the near foot\'s sweep / the share of the step it is down'


def render_once(spec, text, copied=False):
    """the mannequin rendered (charpipe.py render: ~5 minutes for eight facings) - unless its renders are there already, made from this same mannequin.json and rig
    (the guides laid out again for other "frames"... no: those change the json. For another "pixel", "mirror", "facings" or "height" nothing is rendered again)"""
    rj = spec.parent / 'mannequin/render/render.json'
    # (and not older than the renderer: an update that changes how a mannequin is rendered - its eyes in 0.32, its shadow's sun in 0.33 - renders
    # it anew; by the spec alone the README's stag, wolf and herbalist kept the eyeless renders of the day before - the user: "the woman has no eyes")
    # (and not older than the effects either: a trail's style or picture changed - a bolder lightning band - left the old trail renders in place)
    made_by = max([(HERE / f).stat().st_mtime for f in ('render_char.html', 'charpipe.py')] + [f.stat().st_mtime for f in (HERE.parent / 'effects').glob('*.json')]
                  + [f.stat().st_mtime for f in (HERE.parent / 'effects' / 'smooth').glob('*.png')])
    if not copied and spec.exists() and spec.read_text() == text and rj.exists() and rj.stat().st_mtime > max(spec.stat().st_mtime, made_by):
        print('mannequin: its renders are there, of this same mannequin - not rendered again (delete mannequin/render to render it anew)'); return ''
    spec.write_text(text); return charpipe_render(spec)


# what an action hands on to charpipe.py's render as it is: "air" (off the ground: the clip's own height kept), "in_place" (a climb: not carried up),
# "face" ("away": its back to the viewer - a ladder), "trail" (what the swing leaves in the air: "water" ...), "trail_reach", "head_up", "canvas"
PASS = ('air', 'in_place', 'face', 'trail', 'trail_reach', 'head_up', 'canvas', 'calm', 'still')


def mannequin_actions(s, d, rig):
    """THE SPEC'S "actions" ON THE MANNEQUIN (free): each FBX - or another rig's clip ("glb": "rig.glb#name", a move joined there from several) -
    carried onto a copy of the mannequin's rig (addclip.py: Mixamo's motion by direction, whatever the two bodies' proportions), then rendered as
    charpipe.py renders a character's actions - from the side, the sword (a magenta stick) in the hand held as a sword is (its blade on from the fist:
    the grip an umbrella held as a sword has), or slung across the back ("hold": "back"). An action "between" two others is the poses joining them
    (charpipe.py's). The rig now carries Mixamo's motion: keep it out of a public repository. → what mannequin.json gets: the rig with every clip,
    and the actions"""
    if not s['actions']: return {}
    rd = d / 'mannequin/rig'; rd.mkdir(parents=True, exist_ok=True); cur = rig; acts = []
    for n_, a_ in s['actions'].items():
        h = None
        if isinstance(a_.get('hold'), dict) and a_['hold'].get('kind'):          # (a thing of its own in this move - "hold": {"kind": "pistol", "model": "pistol.glb"}: the skill's props/)
            h = {'hand': 'right', **a_['hold']}
        elif s['sword'] and a_.get('hold', True) is not False:
            h = {'kind': 'sword', 'hand': s['sword']['hand'], **s['sword']['shape'], 'grip': a_.get('grip', [0, 0, -90]), **({'on': 'back'} if a_.get('hold') == 'back' else {})}
        own = {k: a_[k] for k in PASS if k in a_}; base = {'name': n_, 'loop': a_['loop'], 'frames': a_['frames'], 'fps': a_['fps'], 'words': a_['words'], **own, **({'hold': h} if h else {})}
        if a_.get('between'): acts.append({**base, 'between': a_['between'], 'loop': False}); continue
        src = a_.get('fbx') or a_['glb']; f_ = Path(src.partition('#')[0]); out = rd / f'rig-{n_}.glb'
        # (the fixes addclip.py lays on as it carries the move: "upright": [spine°, neck and head°], "stance": hip-widths, "ground": true)
        fx = (['--upright', ','.join(str(v) for v in a_['upright'])] if a_.get('upright') else []) + (['--stance', str(a_['stance'])] if a_.get('stance') else []) + (['--ground'] if a_.get('ground') else []) + (['--support', a_['support']] if a_.get('support') else [])
        stamp = rd / f'rig-{n_}.fix.json'; was = json.loads(stamp.read_text()) if stamp.exists() else []
        if not out.exists() or out.stat().st_mtime < max(f_.stat().st_mtime, cur.stat().st_mtime) or was != fx:
            # ("view": "side" - the side view lifts no head, so none is taken off the clip: without it a Mixamo move came out looking 24° down)
            tmp = d / 'addclip.json'; tmp.write_text(json.dumps({'name': 'mannequin', 'design': blank(d).name, 'description': PLAIN, 'rig_glb': str(cur), **({} if s['above'] else {'view': 'side'})}))
            r = subprocess.run([sys.executable, str(HERE / 'addclip.py'), str(tmp), src, n_] + fx, capture_output=True, text=True); tmp.unlink(); stamp.write_text(json.dumps(fx))
            if r.returncode or not out.exists(): sys.exit(f'mannequin: action "{n_}" - {f_.name} could not be carried onto the mannequin:\n' + (r.stdout + r.stderr)[-600:])
            print(f'mannequin: action "{n_}" carried onto the mannequin\'s rig' + (f' ({" ".join(fx)})' if fx else '') + (f' (Mixamo motion: keep {rd} out of a public repository)' if a_.get('fbx') and not str(a_['fbx']).lower().endswith('.bvh') else ''))
        cur = out; acts.append({**base, 'clip': n_, 't0': a_['t0'], 't1': a_['t1']})
    return {'rig_glb': str(cur), 'actions': acts}


def charpipe_render(spec):
    r = subprocess.run([sys.executable, str(HERE / 'charpipe.py'), 'render', str(spec)], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout[-600:] + r.stderr[-600:])
    return r.stdout


def split_sheets(n, per=8):
    """the frames of a walk or an action, sheet by sheet: up to `per` on a sheet ("per_sheet": 8, or 4 - each figure drawn twice as tall, as charpipe.py
    draws a character, for the detail), the frames dealt round the sheets in turn - with two, the even ones (a walk of 8 already drawn IS that sheet) and
    the ones between them - each sheet after the first drawn as the first (the user: 8 frames a step looked choppy - "16, as animation does"; "any number")"""
    if not 2 <= n <= 32: sys.exit(f'spec: "frames" {n} - from 3 to 32')
    m = -(-n // per); return [list(range(g, n, m)) for g in range(m)]


def sheet_file(d, stem, kind, g):
    """a walk's or an action's guide or drawing, sheet g: the first as it always was (<stem>-guide.png, <stem>-drawn.png), the in-between one <stem>-<kind>-b.png"""
    return d / (f'{stem}-{kind}.png' if g == 0 else f'{stem}-{kind}-{chr(ord("a") + g)}.png')


BETWEEN_SHEET = (" Image 3 is the FIRST sheet of this same move, already drawn: the character exactly as it must look - draw it EXACTLY so here: the same face, "
                 "hair, clothes and colours, the same outline, shading and drawing style, the same size. The mannequins on THIS sheet are OTHER moments of the "
                 "move, in between image 3's: the pose in each cell here comes a little after the pose in the same cell of image 3. Draw them in THIS sheet's poses "
                 "(image 1), not image 3's.")


def before_frame(s, d, name):
    """THE MOMENT BEFORE AN ACTION, AS DRAWN (the user: the face should carry on from the move before - each move drawn from the design alone
    turned the head another way at the joins): an action "between" [x, ...] starts from x, one with "still" {"from": x} holds parts of x - that
    end of x already cut from its drawn strip (x's last frame for "x:end", its first for "x", the walk's first for "walk"), on white ->
    <name>-before.png, or None when x is not drawn yet"""
    a_ = s['actions'][name]; x = (a_.get('between') or [None])[0] or (a_.get('still') or {}).get('from')
    if not x: return None
    x, _, tt = x.partition('@'); x, _, at = x.partition(':'); o = d / 'out'          # ("turn@0": the clip's start, nearest its first frame)
    try:
        if x == 'walk': j = json.loads((o / 'creature.json').read_text())['walk']; strip, k = o / 'walk.png', 0
        elif x in s['actions']: j = json.loads((o / 'creature.json').read_text())[x]; strip, k = o / f'{x}.png', j['n'] - 1 if at == 'end' else 0
        else: return None
        w, h = j['cell']; f = Image.open(strip).convert('RGBA').crop((k * w, 0, (k + 1) * w, h))
    except (OSError, KeyError, ValueError): return None
    bb = f.getbbox(); f = f.crop(bb) if bb else f; pad = 40; bg = Image.new('RGBA', (f.width + 2 * pad, f.height + 2 * pad), (255, 255, 255, 255)); bg.alpha_composite(f, (pad, pad))
    out = d / f'{name}-before.png'; bg.convert('RGB').save(out); return out


def head_ref(s, d, name):
    """THE HEAD THIS ACTION'S HEADS ARE SIZED TO: the frame of the move next to it, as cut - the last of a "between" that ends at it (the
    pose nearest its own: a hello's raised hand next to the wave's), else the end it starts from ("between" [x, ...], "still" {"from": x}).
    Each move drawn on its own sheets came out with its own head size - the hello's 4 % under the wave's, the head jumping as the hand went
    up (the user). → an RGBA frame, or None"""
    acts = s['actions']; a_ = acts[name]; x = None
    for n2, a2 in acts.items():
        bt = a2.get('between')
        if n2 != name and bt and bt[1].partition('@')[0].partition(':')[0] == name: x = n2 + ':end'; break
    x = x or (a_.get('between') or [None])[0] or (a_.get('still') or {}).get('from')
    # (none joined to it: the walk - each move on its own sheets kept the head size it was drawn with, the grander knight's wide-legged ready
    #  stance 9 % under her walk's, her head shrinking as she stopped to fight: the user)
    x = x or ('walk' if (d / 'out/walk.png').exists() and name != 'walk' else None)
    if not x: return None
    x = x.partition('@')[0]; x, _, at = x.partition(':'); o = d / 'out'
    try:
        if x == 'walk': j = json.loads((o / 'creature.json').read_text())['walk']; strip, k = o / 'walk.png', 0
        elif x in acts: j = json.loads((o / 'creature.json').read_text())[x]; strip, k = o / f'{x}.png', j['n'] - 1 if at == 'end' else 0
        else: return None
        w, h = j['cell']; return Image.open(strip).convert('RGBA').crop((k * w, 0, (k + 1) * w, h)), x, k
    except (OSError, KeyError, ValueError): return None


def cut_order(s):
    """the actions in the order their heads are sized: each after the move its heads are sized to (`head_ref`) - a stop after the walk, the
    turn after the stop that ends at it, the hello after the turn, the wave after the hello"""
    acts = s['actions']
    def ref(name):
        for n2, a2 in acts.items():
            bt = a2.get('between')
            if n2 != name and bt and bt[1].partition('@')[0].partition(':')[0] == name: return n2
        x = (acts[name].get('between') or [None])[0] or (acts[name].get('still') or {}).get('from')
        x = x and x.partition('@')[0].partition(':')[0]; return x if x in acts else None
    out = []
    def put(n, seen=()):
        if n in out or n in seen: return
        r = ref(n)
        if r: put(r, seen + (n,))
        out.append(n)
    for n in acts: put(n)
    return out


def before_words(k):
    return (f" Image {k} is this same character a moment BEFORE this move begins - the last frame of the move it follows, already drawn: the face, hair and "
            "clothes exactly as there; the head and face turned exactly as there wherever image 1's mannequin holds its head as it was - they turn only "
            "where the mannequin's head turns.")


def guide_frames(d, n, per=8):
    """the mannequin's rendered walk and the one scale the guide lays it out at: (frames, their boxes, the box round them all, scale)"""
    fr = [Image.open(d / f'mannequin/render/walk-east-{k}.png').convert('RGBA') for k in range(n)]; bb = [f.getbbox() for f in fr]
    x0 = min(b[0] for b in bb); y0 = min(b[1] for b in bb); x1 = max(b[2] for b in bb); y1 = max(b[3] for b in bb); _, _, cw, ch = cells(len(split_sheets(n, per)[0]))[0]
    return fr, bb, (x0, y0, x1, y1), min((cw - 60) / (x1 - x0), (ch - 80) / (y1 - y0))


def lay_out(s, d, extra):
    """the mannequin's rendered walk as the guide sheet: every frame at one scale, its own lowest point on its cell's ground line"""
    n = s['frames']; SH = split_sheets(n, s['per_sheet']); fr, bb, (x0, y0, x1, y1), k = guide_frames(d, n, s['per_sheet']); _, _, cw, ch = cells(len(SH[0]))[0]; gy = ch - 30
    for gi, idx in enumerate(SH):
        g = Image.new('RGB', SHEET, 'white')
        for j, (cx, cy, _, _) in zip(idx, cells(len(idx))):
            c = fr[j].crop((x0, y0, x1, bb[j][3])); c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS); g.paste(c, (cx + (cw - c.width) // 2, cy + gy - c.height), c)
        g.save(sheet_file(d, 'walk', 'guide', gi))
    if len(SH) == 1: sheet_file(d, 'walk', 'guide', 1).unlink(missing_ok=True)
    v, how = step_of(fr, s['person'], plan_feet(s, d)); adv = v * k
    (d / 'walk-guide.json').write_text(json.dumps({'n': n, 'per_sheet': s['per_sheet'], 'ground': gy, 'advance': adv, 'advance_by': how, 'mannequin': s['mannequin'], 'turn': s['turn'] if s['person'] else None, 'limbs': 4, 'sword': (s['sword'] or {}).get('size'), **extra}))
    print(f'mannequin: one whole step carries it {adv:.0f} px of the sheet - {how}'); return adv


def mannequin(s, d, root, args):
    """FREE. An animal: the mannequin with THIS creature's proportions - its legs' length, its body's depth, how its head is carried, each read off the design as a ratio
    to the distance between its fore and hind feet - walking in the side view. A person: the bald man, woman or child as it is, walking turned `turn` degrees toward the
    viewer (the design is then drawn to IT). Either way its frames are laid out as the guide the walk is drawn on"""
    if s['mannequin'] is None: sys.exit('mannequin: the spec leaves "mannequin" out, and "what" names no man, woman, child (a boy, a girl) or animal on four legs to '
                                        'choose one by - give it: "mannequin": ' + PEOPLE_SAID + ', "dog" (any four-legged animal), "lizard", an animal\'s .glb of yours, or '
                                        'false (no walk of this kind: sheets only)')
    if not s['mannequin']: sys.exit('mannequin: this spec has "mannequin": false - its animations are "sheets"')
    if s.get('mannequin_by'): print(f'mannequin: "{s["mannequin"]}" - the spec leaves "mannequin" out, and "what" says "{s["mannequin_by"]}" (give "mannequin" for another)')
    n = s['frames']; spec = d / 'mannequin.json'; base = {'name': 'mannequin', 'frames': n, 'mannequin': True, 'description': PLAIN}
    base.update({'facings': 8, 'pitch': s['pitch'], 'sun_disc': float(s.get('sun_disc', SUN_DISC))} if s['above'] else {'view': 'side'})
    if s.get('feet_out') is not None: base['feet_out'] = float(s['feet_out'])        # (standing poses: toes in, soles flat, knees over the toes - charpipe.py)      # (from above all eight are rendered, free: the step is measured on east)
    if s['person']:
        rig, src = d / 'mannequin-rig.glb', HERE.parent / 'mannequins' / f"{GLB.get(s['mannequin'], s['mannequin'])}.glb"     # (a copy: the render writes a standing clip beside the rig it is given)
        copied = not rig.exists() or not filecmp.cmp(src, rig, shallow=False)
        if copied:                                                               # another mannequin than the copy's ("man" made "woman"): copied again, and
            for old in d.glob('mannequin-rig-idle*.glb'): old.unlink()            # the standing clips made from the old one go with it
            if rig.exists(): print(f'mannequin: the copy of the mannequin is not "{s["mannequin"]}" - copied again')
            shutil.copy(src, rig)
        held = {'hold': {'kind': 'sword', 'hand': s['sword']['hand'], **s['sword']['shape'], **({'grip': s['sword']['grip']} if s['sword'].get('grip') else {}),
                         **({'clear': False} if s['sword'].get('clear') is False else {}), **({'stand_grip': s['sword']['stand_grip']} if s['sword'].get('stand_grip') else {})},
                'height_m': HEIGHT_M[s['mannequin']]} if s['sword'] else {}
        # ("clear": false - the "grip" given kept as it is: a 1 m sword turned out of the leg by the search came to point at the viewer or across the body)
        held.update(mannequin_actions(s, d, rig))
        # The mannequins are modelled with square shoulders: charpipe.py's defaults (shoulder_up 15, shoulder_wide 1.05) square the slope of
        # a Tripo rig, and on a mannequin they made the shoulders too broad. Its own shoulders as modelled, then its build's SHAPE, then the spec's.
        held.update({'shoulder_up': 0, 'shoulder_wide': 1.0}); held.update(SHAPE.get(s['mannequin'], {}))
        held.update({k: float(s[k]) for k in ('shoulder_up', 'shoulder_wide', 'hip_wide') if s.get(k) is not None})
        out = render_once(spec, json.dumps({**base, **({} if s['above'] else {'turn': s['turn']}), 'rig_glb': str(rig), 'design': blank(d).name, **held, **({'sit': s['sit']} if isinstance(s['sit'], dict) else {})}, indent=1), copied)
        print('\n'.join(l for l in out.splitlines() if 'the sword' in l or 'held stick turned' in l))          # (how clear of the body the sword is kept)
        for n_ in s['actions']: (lay_out_action_above if s['above'] else lay_out_action_pixel if s['pixel'] else lay_out_action)(s, d, n_)
        if s['sit']: sit_render(s, d, spec)
        lay_out_any(s, d, {})
        return print(f'mannequin: {guide_names(s, d)} - {n} moments of one step, and mannequin/render/idle-{design_facing(s)}.png: the view the design is drawn in. Then `design`'
                     + (' (there is a design already: drawn to this mannequin? else `design --again`)' if (d / 'design.png').exists() else ''))
    if s['plan']:                         # a lizard's: fitted to the design - its legs' length, its body's depth
        if not (d / 'design.png').exists(): sys.exit('mannequin: `design` first (or put your own design at <name>/design.png: the creature from the side, facing right, on white)')
        glb = HERE.parent / 'mannequins' / f"{s['plan']}.glb"; one = {**base, 'kind': 'animal', 'plan': s['plan'], 'model_glb': str(glb), 'design': blank(d).name, **({} if s['above'] else {'turn': 0})}
        pb = d / 'mannequin/plain-build.json'; tag = f"{s['plan']} {glb.stat().st_mtime_ns} {(HERE / 'render_char.html').stat().st_mtime_ns} side"
        plain = json.loads(pb.read_text()) if pb.exists() else {}
        if plain.get('of') != tag:       # the plain mannequin measured once, as it is (rendered again only when it or the page changes) - straight from the SIDE
            # whatever the game's view, as the design is drawn (from 30 degrees above, its legs measured 2.5 times as long against its length: a
            # lizard seen from above came out on stubs - a review, 2026-11-29)
            render_once(spec, json.dumps({k: v for k, v in {**one, 'view': 'side', 'turn': 0}.items() if k not in ('facings', 'pitch', 'sun_disc')}, indent=1))
            plain = {'of': tag, **plan_build(np.asarray(Image.open(d / 'mannequin/render/idle-east.png').convert('RGBA'))[..., 3] > 128)}; pb.write_text(json.dumps(plain))
        im = Image.open(d / 'design.png').convert('RGB'); A = CL.ai_key(im)
        if A is None: sys.exit(CL.NO_ORT.format(py=sys.executable))
        des = plan_build(CL.white_key(im) | A); fit = plan_fit(s['plan'], des, plain)          # (the white key and the AI cut-out: a pale belly as pale as the paper stays)
        print(f'mannequin: the design asks for {fit} (its legs\' length, its body\'s depth - each a ratio to the plain {s["plan"]}\'s)')
        print('\n'.join(l for l in render_once(spec, json.dumps({**one, 'fit': fit}, indent=1)).splitlines() if 'fitted' in l)); lay_out_any(s, d, {'plan': s['plan'], 'fit': fit})
        return print(f'mannequin: {guide_names(s, d)} - {n} moments of one step. LOOK: its legs as long, its body as deep as the design\'s? then `walk`')
    if not (d / 'design.png').exists(): sys.exit('mannequin: `design` first (or put your own design at <name>/design.png: the creature from the side, facing right, on white)')
    B = build(d); L = B['L']; fit = {k: round(B[v] / L, 3) for k, v in (('leg', 'leg'), ('body', 'depth'), ('nose_up', 'nose_up'), ('nose_out', 'nose_out'))}
    glb = HERE.parent / 'mannequins' / f"{s['mannequin']}.glb" if not str(s['mannequin']).endswith('.glb') else (root / s['mannequin'])
    if not glb.exists(): sys.exit(f'mannequin: {glb} is not there ("mannequin": "dog", {PEOPLE_SAID}, or an animal\'s .glb of your own)')
    # ("turn": 0 - an animal is drawn straight from the side, as its design is: left to the side view's default, 45 since 0.29.0, the dog came
    # out turned toward the viewer - the stag's body short, its step 203 px of the render where it walks 251)
    print(f'mannequin: the design asks for {fit} (each a ratio to the distance between its fore and hind feet)')
    print('\n'.join(l for l in render_once(spec, json.dumps({**base, 'kind': 'animal', 'fit': fit, 'model_glb': str(glb), 'design': 'design.png', **({} if s['above'] else {'turn': 0})},
                                                         indent=1)).splitlines() if 'fitted' in l)); lay_out_any(s, d, {'fit': fit})
    print(f'mannequin: {guide_names(s, d)} - {n} moments of one step. LOOK: its legs as long and its body as deep as the design\'s? then `walk`')


def sword_words(s):
    """what the prompt says of the stick the mannequin holds for a sword (nothing without one)"""
    if not s.get('sword'): return ''
    return (f"In its {s['sword']['hand'].upper()} hand the mannequin holds a plain MAGENTA STICK: it marks where a SWORD is. Draw in its place the sword the "
            "character holds in image 2 - its own blade, crossguard, grip and pommel, their shape and colours exactly as image 2 shows them - held as the stick is held: "
            "the fist round the grip where the mannequin's fist is, the blade along the stick at the same angle, as long as the stick, its point at the stick's far end, "
            f"in every frame. ONLY the {'RED' if s['sword']['hand'] == 'right' else 'BLUE'} hand holds it: where the other hand ({'BLUE' if s['sword']['hand'] == 'right' else 'RED'}) "
            "passes over or beside the stick it does NOT hold it - draw that hand empty, open or loose, in front of or behind the sword, never on its grip. "
            "Nothing magenta in the drawing. ")


PLAN_WORDS = {
    'lizard': ("a plain MANNEQUIN of a low four-legged animal whose legs stand out to the SIDES of its body, bent at the knee and the elbow (as a lizard's, a newt's, a "
               "crocodile's), with a long tapering tail. It has no skin, no scales and no markings - it shows only the body plan and the pose; " + EYES_A,
               "RIGHT fore leg is RED and its RIGHT hind leg YELLOW - the ones nearest the viewer; its LEFT fore leg is BLUE and its LEFT hind leg GREEN - the far ones"),
}


def plan_prompt(n, s):
    c, r = GRID[n]; rows = f"in {r} row{'s' if r > 1 else ''} of {c} - {n} moments of one walking step, read left to right{', top row first' if r > 1 else ''}" + (f", the last {c * r - n} place{'s' if c * r - n > 1 else ''} on the sheet left EMPTY - leave it white" if c * r > n else '')
    what, legs = PLAN_WORDS[s['plan']]; feet = 'paw'
    return (f"Image 1 is a POSE SHEET: {what}. It is shown {n} times, {rows}. In every one it faces RIGHT. Its {legs}; the rest of it is grey. Image 2 is a creature of a "
            f"side-scrolling game. Draw the creature of image 2 {n} times - one in place of each mannequin, at that mannequin's place and size on the sheet, in exactly that "
            f"mannequin's pose: every leg where the mannequin's leg of the same colour is and bent as it is bent, each {feet} exactly where the mannequin's {feet} is (a {feet} "
            f"that is off the ground in the mannequin is off the ground by as much), the body where the mannequin's body is, turned as it is turned. The legs that are red and "
            "yellow on the mannequin are drawn in front of the body; those that are blue and green behind it and a little darker. The mannequin has been given this "
            "creature's own proportions: its legs exactly as LONG as the mannequin's legs, its body as deep, its belly as high off the ground - do not make the legs longer or "
            "shorter than the mannequin's. It is the creature of image 2 with its own build, its own head and face, its own skin or scales and markings, and its own tail as "
            f"image 2 has it, swaying as the mannequin's tail sways. It is the same creature in all {n}: the same colours, the same markings, the same drawing style "
            f"and line as image 2, the same size - only its legs change. NOTHING of the mannequin shows in the finished sheet: none of its {MARKS}, none of its smooth bare "
            "shape - only the creatures (its black dots become the creature's own eyes, as image 2 has them). Each one whole, none touching another or the sheet's edge. "
            "Plain pure white background: no ground, no shadow, no lines, no numbers, no text.")


def walk_prompt(n, person=False, s=None):
    if person: return person_prompt(n, s)
    if s and s.get('plan'): return plan_prompt(n, s)
    c, r = GRID[n]; rows = f"in {r} row{'s' if r > 1 else ''} of {c} - {n} moments of one walking step, read left to right{', top row first' if r > 1 else ''}" + (f", the last {c * r - n} place{'s' if c * r - n > 1 else ''} on the sheet left EMPTY - leave it white" if c * r > n else '')
    return (f"Image 1 is a POSE SHEET: a plain MANNEQUIN of a four-legged animal shown {n} times, {rows}. It has no coat and no tail - it shows only the pose; " + EYES_A + ". In every one it "
            "faces RIGHT. Its two legs on the side NEAREST the viewer are warm - the near FORE leg RED, the near HIND leg YELLOW; its two legs on the FAR side are cool - the far "
            f"FORE leg BLUE, the far HIND leg GREEN (half hidden behind the body and the near legs); the rest of it is grey. Image 2 is a creature of a side-scrolling game. Draw the creature of image 2 {n} times - one in place of each mannequin, at that mannequin's place and size on the "
            "sheet, in exactly that mannequin's pose: every leg where the mannequin's leg of the same colour is and bent as it is bent, each paw exactly where the mannequin's paw is (a "
            "paw that is off the ground in the mannequin is off the ground by as much), the back, the chest and the neck where the mannequin's are. The legs that are red and yellow on the "
            "mannequin are drawn in front of the body; those that are blue and green behind it and a little darker. The mannequin has been given this creature's own proportions: its legs are exactly as "
            "LONG as the mannequin's legs, its body as deep, its back at the same height - do not make the legs longer or shorter than the mannequin's. It is the creature of image 2 "
            "with its own build, its own head and face, its own coat and markings - and its own TAIL, as in image 2, swaying a little from frame to frame. "
            f"It is the same creature in all {n}: the same colours, the same markings, the same drawing style and line as image 2, the same size - only its legs change, and its tail a "
            f"little. NOTHING of the mannequin shows in the finished sheet: none of its {MARKS}, none of its smooth bare shape - only the creatures (its black dots become the "
            "creature's own eyes, as image 2 has them). Each one whole, none "
            "touching another or the sheet's edge. Plain pure white background: no ground, no shadow, no lines, no numbers, no text.")


def person_prompt(n, s=None):
    c, r = GRID[n]; rows = f"in {r} row{'s' if r > 1 else ''} of {c} - {n} moments of one walking step, read left to right{', top row first' if r > 1 else ''}" + (f", the last {c * r - n} place{'s' if c * r - n > 1 else ''} on the sheet left EMPTY - leave it white" if c * r > n else '')
    return (f"Image 1 is a POSE SHEET: a plain bald MANNEQUIN of a person shown {n} times, {rows}. It has no hair and no clothes - it shows only the pose; " + EYES + f". In every one it walks "
            "to the RIGHT, its body turned a little toward the viewer. Its RIGHT arm is RED and its RIGHT leg YELLOW - the ones nearer the viewer; its LEFT arm is BLUE and its LEFT "
            f"leg GREEN - the far ones; the rest of it is grey. Image 2 is a character of a side-scrolling game. Draw the character of image 2 {n} times - one in place of each mannequin, at that mannequin's "
            "place and size on the sheet, in exactly that mannequin's pose: each arm and each leg where the mannequin's limb of the same colour is and bent as it is bent, each foot "
            "exactly where the mannequin's foot is (a foot that is off the ground in the mannequin is off the ground by as much), the head, the shoulders and the hips where the "
            "mannequin's are, the head turned as the mannequin's head is turned. The body under the clothes IS the mannequin's: the same height, legs and arms exactly as long. On it, "
            "the character of image 2 with its own head and face, its own hair, its own clothes and everything it wears, all as in image 2; hair and loose cloth (a cloak, a skirt, a "
            "braid, a strap) sway a little with the step and hang naturally over the moving limbs. " + sword_words(s or {}) +
            f"It is the same character in all {n}: the same face, the same hair, the same clothes and colours, the same drawing style and line as image 2, the same size. "
            f"NOTHING of the mannequin shows in the finished sheet: none of its {MARKS}, no bald head, no bare body - only the characters (its black dots become the "
            "character's own eyes, as image 2 has them). Each one whole, none touching "
            "another or the sheet's edge. Plain pure white background: no ground, no shadow, no lines, no numbers, no text.")


def walk(s, d, root, args):
    if s['above'] or s['pixel']: return walk_grid(s, d, root, args)
    SH = split_sheets(s['frames'], s['per_sheet']); jobs = [g_ for g_ in range(len(SH)) if args.again or not sheet_file(d, 'walk', 'drawn', g_).exists()]
    if not jobs: cut_walk(s, d); game_json(s, d); return print(f'walk: {", ".join(sheet_file(d, "walk", "drawn", g_).name for g_ in range(len(SH)))} drawn (--again to draw anew); cut')
    g, gj, ds = d / 'walk-guide.png', d / 'walk-guide.json', d / 'design.png'
    if not g.exists() or not gj.exists(): sys.exit('walk: `mannequin` first - and look at walk-guide.png')
    if not ds.exists(): sys.exit('walk: `design` first - the walk is drawn as the design')
    info = json.loads(gj.read_text()); was = (info.get('n'), info.get('mannequin', s['mannequin']), info.get('turn', s['turn']) if s['person'] else None)
    if was != (s['frames'], s['mannequin'], s['turn'] if s['person'] else None):        # (an older guide has no "mannequin" and "turn": taken as the spec's)
        turned = lambda t: f' turned {t}°' if s['person'] else ''
        sys.exit(f'walk: walk-guide.png is of {was[0]} frames of "{was[1]}"{turned(was[2])} - the spec asks for {s["frames"]} of "{s["mannequin"]}"{turned(s["turn"])}: '
                 'run `mannequin` again (free) and look at the guide')
    if info.get('limbs') != 4: sys.exit(OLD_LIMBS)
    if info.get('per_sheet', 8) != s['per_sheet']: sys.exit(f'walk: the guide was laid out {info.get("per_sheet", 8)} frames a sheet - the spec says "per_sheet": {s["per_sheet"]}: run `mannequin` again (free)')
    if info.get('sword') != (s['sword'] or {}).get('size'): sys.exit(f'walk: the guide is of the mannequin with sword {info.get("sword")} - the spec asks for {(s["sword"] or {}).get("size")}: run `mannequin` again (free)')
    if not s['person'] and ds.stat().st_mtime > g.stat().st_mtime:      # an animal's guide is fitted to its design: one drawn after it is not this guide's
        sys.exit('walk: design.png is newer than walk-guide.png - the guide was fitted to the design before it (its legs, body and neck). Run `mannequin` again '
                 '(free), look at the guide, then `walk`')
    if s['person'] and g.stat().st_mtime > ds.stat().st_mtime:          # a person's design is drawn FROM the mannequin's standing view: a mannequin changed after it
        print('walk: NOTE - walk-guide.png was made after design.png. If the mannequin changed since the design was drawn to it (another "mannequin" or "turn"), '
              'draw the design again first (`design --again`); if `mannequin` was only run again as it was, this is fine')
    if not CP.gate(args, f'walk: {len(jobs)} OpenAI picture{"s" if len(jobs) > 1 else ""}, about ${sum(0.06 if g_ == 0 else 0.08 for g_ in jobs):.2f}' + (' (the in-between sheets drawn as the first, which goes with them: ~$0.08 each)' if len(SH) > 1 else '')): return
    for g_ in jobs:
        out = sheet_file(d, 'walk', 'drawn', g_); P = walk_prompt(len(SH[g_]), s['person'], s) + (BETWEEN_SHEET if g_ else '')
        (d / ('walk-prompt.txt' if not g_ else 'walk-prompt-b.txt')).write_text(P)
        c = draw('walk', P, [sheet_file(d, 'walk', 'guide', g_), ds] + ([sheet_file(d, 'walk', 'drawn', 0)] if g_ else []), out, f'{SHEET[0]}x{SHEET[1]}')
        print(f'walk: {out}  ${c:.2f}')
    cut_walk(s, d); cut_stand(s, d) if s['person'] else None
    game_json(s, d)          # (what export.py packs, written again too: after `walk` it kept the old cut's strips - a review, 2026-11-29)


def ai_mask(path, im, box):
    """the AI cut-out (CL.ai_key: BiRefNet) of ONE cell `box` of a drawn picture `im` (the picture at `path`, maybe resized) - run on that cell alone, as it always
    was - kept with the picture's other cells in <stem>-ai.png and made again only when the picture changes (its size and time, and each cell's box, are written
    into the kept one): run once per cell that needs it, not again on every `cut`. (Run once on the whole picture instead, 1536 px squeezed into BiRefNet's 1024
    took the pale of a mist for paper - 710 px of holes in a stag's misty sheet.)"""
    c = path.with_name(path.stem + '-ai.png'); st = path.stat(); tag = f'{st.st_size} {st.st_mtime_ns} {im.width}x{im.height}'; box = tuple(int(v) for v in box)
    x0, y0, x1, y1 = box; m, boxes = np.zeros((im.height, im.width), bool), []
    try:
        with Image.open(c) as k:
            if k.info.get('of') == tag and k.size == im.size:
                m = np.array(k.convert('L')) > 127; boxes = [tuple(int(v) for v in b.split(',')) for b in k.info.get('boxes', '').split(';') if b]
    except (OSError, ValueError): pass
    if box in boxes: return m[y0:y1, x0:x1]
    a = CL.ai_key(im.crop(box)); m[y0:y1, x0:x1] = a
    boxes = [b for b in boxes if b[2] <= x0 or b[0] >= x1 or b[3] <= y0 or b[1] >= y1] + [box]         # (a cell laid over another's place takes it)
    meta = PngInfo(); meta.add_text('of', tag); meta.add_text('boxes', ';'.join(','.join(map(str, b)) for b in boxes))
    Image.fromarray(m).save(c, pnginfo=meta, optimize=True); return a


def key(im, ai=None):
    """what of a picture is the figure. The paper's white joined to the picture's edge is not (so a spray of drops, a wisp of mist, a scattering of leaves all
    stay - an AI cut-out alone drops such loose pieces); and the paper SHUT IN between its limbs is not either - told from white clothes and pale coats by the AI
    cut-out (BiRefNet, as for a character's frames): paper is the white where IT sees no figure. A herbalist stood with a white panel between her legs, a stag walked
    with one between its forelegs, while this was the white key alone. And the AI's figure joined to it is kept: white fur or lace on the figure's edge,
    which the white key took for paper. `ai`: () → the AI cut-out of `im` (kept from an earlier `cut`: ai_mask). SPRITECAST_KEY=white: only white as pure as the paper is taken
    for paper. With no onnxruntime it stops (CL.NO_ORT), as a character's frames do: it fell back on the white key by itself and nobody knew."""
    m = CL.white_key(im); x = np.asarray(im.convert('RGB')).astype(int)
    if os.environ.get('SPRITECAST_KEY') == 'white':
        hl, hn = ndimage.label(m & (x.min(2) >= 246) & (x.max(2) - x.min(2) < 8)); big = np.bincount(hl.ravel()) >= 30; big[0] = False
        return m & ~big[hl]
    if not CL._have_ort(): sys.exit(CL.NO_ORT.format(py=sys.executable))
    paper = (x.min(2) > 232) & (x.max(2) - x.min(2) < 18); hl, hn = ndimage.label(m & paper)                  # (paper is white_key's own near-white: m & paper is
    A = ai() if ai else CL.ai_key(im)                                                                         # exactly the white shut in)
    if hn: m = _paper_off(m, x, paper, A)
    # WHITE ON THE FIGURE'S EDGE (fur, lace, a white collar - the user: "white ears and the chest's fur cut, see-through"): the white key takes near-white
    # joined to the picture's edge for paper, and a white plush ear or a fur neckline drawn against the paper IS joined to it. What the AI sees as the figure
    # (its 1 px soft rim left to the white key) comes back - only where it joins the figure the white key found, so a loose speck the AI imagines does not
    A2 = ndimage.binary_fill_holes(A) & ~ndimage.binary_dilation(~A, iterations=1); lab, n = ndimage.label(m | A2)
    if n: keep = ndimage.maximum(m, lab, np.arange(1, n + 1)) > 0; A2 = A2 & np.concatenate([[False], keep])[lab]
    return m | A2


def _paper_off(m, x, paper, A):
    """key()'s paper shut in between the limbs taken off: the white where the AI cut-out `A` sees no figure, and what is left of it at a gap's edge"""
    hl, hn = ndimage.label(m & paper & ~ndimage.binary_dilation(A, iterations=3)); big = np.bincount(hl.ravel()) >= 12; big[0] = False; m = m & ~big[hl]
    # WHAT IS LEFT OF THE PAPER AT A GAP'S EDGE (the user: "white pixels left on the new guard and the woman" - 14 and 37 of them, between the legs and by an
    # arm): the patches under 12 px, and the rim the 3 px of grace round the AI's figure kept. Near-white that the AI sees no figure in and that touches what is
    # not figure is peeled off, three passes; then any speck of near-white wholly outside the AI's figure. White clothes and the white of an eye are inside it.
    pale = (x.min(2) > 220) & (x.max(2) - x.min(2) < 20)
    for _ in range(3):
        rim = m & pale & ~A & ndimage.binary_dilation(~m)
        if not rim.any(): break
        m = m & ~rim
    hl, hn = ndimage.label(m & pale)
    if hn: inside = ndimage.maximum(A, hl, np.arange(1, hn + 1)) > 0; m = m & ~np.concatenate([[False], ~inside])[hl]
    return m


def cut_out(im, m):
    return CL.defringe(Image.fromarray(np.dstack([np.asarray(im.convert('RGB')), (m * 255).astype(np.uint8)])))


def widest(row):
    """the widest run of a mask's row: (start, end) or None"""
    e = np.flatnonzero(np.diff(np.concatenate(([0], row.astype(np.int8), [0]))))
    if not len(e): return None
    a, b = e[0::2], e[1::2]; i = int(np.argmax(b - a)); return int(a[i]), int(b[i])


def head_x(mk, minw):
    """the middle of a person's head across: in the rows 5-18 % of the figure's height under its crown - the crown the first row with a run `minw` wide (the tip
    of a spear, a feather or a tuft of hair standing above the head is not it) - each row's widest run (a staff or a spear beside the head is a run of its own),
    its middle; the median of those rows (a braid or a collar widening a few does not move it). None if there is no such row"""
    ys = np.nonzero(mk.any(1))[0]; top = next((y for y in ys if (w := widest(mk[y])) and w[1] - w[0] >= minw), None)
    if top is None: return None
    H = ys[-1] - top; mids = [(w[0] + w[1]) / 2 for w in (widest(r) for r in mk[top + round(0.05 * H):top + round(0.18 * H) + 1]) if w]
    return float(np.median(mids)) if mids else None


def walk_step(s, d, info):
    """the guide's step (walk-guide.json "advance"); a guide laid out before the step was measured in the frames a foot is down in has it measured again here
    from the same renders - the guide's frames and scale are those renders' - and walk-guide.json is given it"""
    if 'advance_by' in info: return info['advance'], None
    n = s['frames']; ren = [d / f'mannequin/render/walk-east-{k}.png' for k in range(n)]
    if not all(p.exists() for p in ren) or max(p.stat().st_mtime for p in ren) > (d / 'walk-guide.png').stat().st_mtime:
        print(f'  NOTE: walk-guide.json\'s step was measured the old way (a person\'s 7-11 % short) - run `mannequin` again (free) for the right one'); return info['advance'], None
    fr, _, _, k = guide_frames(d, n, s['per_sheet']); v, how = step_of(fr, s['person'], plan_feet(s, d)); old = info['advance']
    print(f'  the step measured again from mannequin/render (walk-guide.json had it the old way) - {how}')
    info.update(advance_old=old, advance=v * k, advance_by=how); (d / 'walk-guide.json').write_text(json.dumps(info)); return v * k, old


def low_overlap(s, what, ov, again):
    """a walk's frames' overlap with the mannequin (the drawn figure's outline against the mannequin's in the guide: 1 = the same shape), printed, and the frames under
    "redo_below" (0.5) named. Clothes, hair and a cloak are not on the bare mannequin, so a drawing in its pose overlaps it far less than a character's frame its own
    render (charpipe.py's 0.75): drawings in the pose came to 0.54-0.86 (the lowest a cloak flared wide), a walk drawn on another guide 0.33.
    AN ANIMAL HAS NO THRESHOLD (the user: "check it by eye"): antlers, a mane, a tail, a snout are not on the plain fitted dog, by a different
    amount for every animal - its overlap is printed and kept, and it is looked at"""
    if not s['person']:
        return print(f'  {what}: overlap with the mannequin {ov} (1 = the same shape) - an animal has no threshold: LOOK at the strip and preview.gif yourself '
                     f'(the legs where the mannequin\'s are, the same animal in every frame); {again} (PAID) to draw it anew')
    lo = [i + 1 for i, v in enumerate(ov) if v < s['redo_below']]
    print(f'  {what}: overlap with the mannequin {ov} (1 = the same shape)' + (f' - LOW, frame{"s" if len(lo) > 1 else ""} {lo} under {s["redo_below"]}: LOOK; {again} (PAID)' if lo else ''))


def figure_in_cell(src, im, box, i, n, again):
    """the figure drawn in one cell (cx, cy, cw, ch) of a walk's picture: (the cell's picture, its mask). Every piece stays (a drop, a leaf, a wisp of mist) but the
    ones at the cell's left or right edge - a neighbour's nose or tail come over it; a cell with no figure stops the step"""
    cx, cy, cw, ch = box; c = im.crop((cx, cy, cx + cw, cy + ch)); m = key(c, lambda: ai_mask(src, im, (cx, cy, cx + cw, cy + ch))); lab, cnt = ndimage.label(m)
    if cnt > 1:
        size = np.bincount(lab.ravel()); size[0] = 0; edge = np.zeros(cnt + 1, bool); edge[np.concatenate([lab[:, 0], lab[:, -1]])] = True
        edge[0] = False; edge[int(np.argmax(size))] = False; m = m & ~edge[lab]
    if not lab.any() or np.bincount(lab[m])[1:].max(initial=0) < 0.05 * cw * ch:          # (a drawn figure fills its cell as the mannequin does: 15-25 % of it)
        sys.exit(f'cut: frame {i + 1} of the walk (row {i // GRID[n][0] + 1}, column {i % GRID[n][0] + 1} of {src.name}) has no figure in it - the drawing has fewer '
                 f'than {n}, or one is out of its place. Look at {src.name}; draw it again with {again} (PAID)')
    return c, m


def head_dx(gm, m, P):
    """how far across a person's drawn frame (mask m) is moved to put its head over the mannequin's in the guide (mask gm), at most P px. (The crown: a row 40 %
    as wide as the mannequin's bald head)"""
    ys = np.nonzero(gm.any(1))[0]; hw = max((w[1] - w[0] for w in map(widest, gm[ys[0]:ys[0] + round(0.15 * (ys[-1] - ys[0]))]) if w), default=0)
    hg, hm = head_x(gm, 0.4 * hw), head_x(m, 0.4 * hw); return 0 if hg is None or hm is None else int(np.clip(round(hg - hm), -P, P))


def cut_walk(s, d):
    """the drawn walk cut by the guide's cells: every frame keeps its place in its cell (the body does not jump about), its lowest point on the ground"""
    n = s['frames']; SH = split_sheets(n, s['per_sheet']); per = len(SH[0]); info = json.loads((d / 'walk-guide.json').read_text())
    if info.get('n', n) != n: sys.exit(f'cut: walk-guide.png is of {info["n"]} frames, the spec\'s "frames" is {n} - put it back, or run `mannequin` and `walk --again`')
    if info.get('per_sheet', 8) != s['per_sheet']: sys.exit(f'cut: walk-guide.png was laid out {info.get("per_sheet", 8)} frames a sheet, the spec says {s["per_sheet"]} - put it back, or run `mannequin` and `walk --again`')
    fr = [None] * n; moved = [None] * n; ov = [None] * n; hc = [None] * n
    P = HEAD_MAX if s['person'] else 0                     # (a person's frames are moved across on a canvas this much wider each side: nothing is cut off)
    for gi, idx in enumerate(SH):                           # (16 frames: two sheets - the even frames and the ones between them - back into one walk)
      src = sheet_file(d, 'walk', 'drawn', gi)
      if not src.exists(): sys.exit(f'cut: {src.name} is not drawn - `walk` (PAID) draws it')
      im = Image.open(src).convert('RGB'); im = im if im.size == SHEET else im.resize(SHEET, Image.LANCZOS); guide = Image.open(sheet_file(d, 'walk', 'guide', gi)).convert('RGB')
      for i, (cx, cy, cw, ch) in enumerate(cells(len(idx))):
        j = idx[i]; c, m = figure_in_cell(src, im, (cx, cy, cw, ch), i, len(idx), '`walk --again`'); f = cut_out(c, m); dx = 0
        gm = np.asarray(guide.crop((cx, cy, cx + cw, cy + ch))).min(2) < 245
        if s['person']:               # a person's drawing sits where it likes across its cell (a cloak behind pushes the body forward, by a different amount each frame - 17 to 49 px
            dx = head_dx(gm, m, P); moved[j] = dx                                                      # on a guard and a herbalist): each frame is moved so that its HEAD is over the mannequin's
            w = Image.new('RGBA', (cw + 2 * P, ch), (0, 0, 0, 0)); w.paste(f, (P + dx, 0)); f = w
        m2 = np.asarray(f)[:, P:P + cw, 3] > 128; ov[j] = round(float((m2 & gm).sum() / max(1, (m2 | gm).sum())), 2)
        if s['sword']: hc[j] = held_cover(np.asarray(guide.crop((cx, cy, cx + cw, cy + ch))), m2, max(2, round(0.012 * np.ptp(np.nonzero(gm.any(1))[0]))))
        fr[j] = (f, f.getbbox())
    moved = [v for v in moved if v is not None]; hc = [v for v in hc if v is not None]
    OVER['east'] = ov; low_overlap(s, 'walk', ov, '`walk --again`')
    if hc: say_held('walk', hc, '`walk --again`')
    if s['person']:
        ims, hk = even_heads([f for f, _ in fr]); fr = [(f, f.getbbox()) for f in ims]
        if max(hk) - min(hk) > 0.02: print(f'  heads evened - each made {[round(float(c), 2) for c in hk]} times as big')
    if moved:
        print(f'  each frame moved across to put its head over the mannequin\'s: {moved} px')
        if max(moved) - min(moved) > 40 or max(map(abs, moved)) >= P:
            print(f'  NOTE: the moves spread over {max(moved) - min(moved)} px{" and reach the most allowed, " + str(P) if max(map(abs, moved)) >= P else ""} - something by the head '
                  '(a hood, a raised hand, loose hair) may have been taken for it: LOOK at out/walk.png, and at preview.gif')
    off = [abs((b[0] + b[2]) / 2 - (cells(per)[0][2] / 2 + P)) for _, b in fr]; tall = [b[3] - b[1] for _, b in fr]
    print(f'  frames {min(tall)}-{max(tall)} px tall on the sheet, their middles within {max(off):.0f} px of their cells\' (more than ~15: the drawing left the guide - look)')
    x0 = min(b[0] for _, b in fr); x1 = max(b[2] for _, b in fr); k = s['height'] / tall[0]; adv, old = walk_step(s, d, info)
    cw2, ch2 = round((x1 - x0) * k) + 4, round(max(tall) * k) + 4; strip = Image.new('RGBA', (cw2 * n, ch2), (0, 0, 0, 0))
    for i, (f, bb) in enumerate(fr):
        c = f.crop((x0, bb[1], x1, bb[3])); c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS); strip.alpha_composite(c, (i * cw2 + 2, ch2 - 2 - c.height))
    _, _, (gx0, _, gx1, _), kg = guide_frames(d, n, s['per_sheet']); Wr = Image.open(d / 'mannequin/render/walk-east-0.png').width
    root = (cells(per)[0][2] - round((gx1 - gx0) * kg)) // 2 + (Wr / 2 - gx0) * kg + P         # (the mannequin's root, in the frames' cells)
    strip.save(d / 'out/walk.png', optimize=True); meta = {'cell': [cw2, ch2], 'n': n, 'align': 'bottom', 'step': round(adv * k, 1), 'anchor': [round((root - x0) * k + 2, 1), ch2 - 2]}
    note(d, 'walk', meta)
    import bodyedit as BE          # (what was changed by hand - bodyedit.py - laid on again, as on every other move)
    if BE.apply_edits(d, 'walk'): print(f'  walk: the changes made by hand (out/walk-edits.json) laid on it again - out/walk-cut.png is the cut without them')
    if old is not None: print(f'  the walk\'s step in the game: {round(old * k, 1)} px (the old measure) -> {meta["step"]} px')
    print(f'cut: {d / "out/walk.png"}  cell {cw2}x{ch2}, {n} frames, one whole step carries it {meta["step"]} px - show the frame for how far it has walked, and its paws do not slide')


# ---- seen from above, and pixel art: a guide for each facing (and each sheet of pixel art), the frames on one cell with the ground at one place ---
# "view": "above" - the walk seen from a game's camera 30° (the spec's "pitch") above, in 8 facings (or 4), each drawn on the mannequin walking that way.
# "pixel": N - the walk drawn as pixel art, the figure N sprite pixels tall, on the mannequin already reduced to those pixels (as pixelart.py draws a
# character over its render), read back on the grid the image model drew it on (pixelgrid.py). Either way a frame is not stood on its lowest point: seen
# from above a step goes up and down the picture. Every frame of every facing keeps the place the mannequin's has, the ground under it at one point
# of the cell ("anchor" in out/creature.json) - where the game puts the figure's position.
def guide_names(s, d):
    if not s['above'] and not s['pixel']: return str(d / 'walk-guide.png')
    return f'{d}/walk-guide-*.png ({len(list(d.glob("walk-guide-*.png")))} pictures)'


def lay_out_any(s, d, extra):
    return lay_out(s, d, extra) if not s['above'] and not s['pixel'] else lay_out_grid(s, d, extra)


def renders(d, x, n):
    return [Image.open(d / f'mannequin/render/walk-{x}-{k}.png').convert('RGBA') for k in range(n)]


def anchor_of(d, size):
    """the ground under the figure in its renders (px): the middle across, render.json's footY down (render_char.html: the camera looks at the ground's origin).
    An action rendered on a bigger canvas (room for a raised sword, a trail: charpipe.py canvas_of) has the same middle and the same scale - its ground as far
    below its middle as the walk's (by footY of its own size the rain girl's cut came out 256 sprite px tall, the ground 60 px under her)"""
    r = json.loads((d / 'mannequin/render/render.json').read_text()); W = r.get('px') or size[1]
    return size[0] / 2, size[1] / 2 + (r['footY'] - 0.5) * W


def step_vec(s, v, x):
    """a whole step's move on the picture, (across, down) px, of a walk facing `x` that goes v px a step along the ground - the ground seen `pitch`° from above"""
    if not s['above']: return v, 0.0
    a = np.radians(ANGLE[x]); return v * np.cos(a), -v * np.sin(a) * np.sin(np.radians(s['pitch']))


def many(s):
    """is a facing's walk drawn on numbered sheets (pixel art; from above at 4 a sheet, or more frames than 8)?"""
    return bool(s['pixel'] or s['per_sheet'] == 4 or s['frames'] > s['per_sheet'])


def drawn_path(s, d, x, g=0):
    return d / (f'walk-drawn-{x}-{g}.png' if many(s) else f'walk-drawn-{x}.png')          # (from above, 4 a sheet: two sheets a facing)


def guide_path(s, d, x, g=0):
    return d / (f'walk-guide-{x}-{g}.png' if many(s) else f'walk-guide-{x}.png')


def lay_out_grid(s, d, extra):
    """FREE. A guide for each facing drawn: walk-guide-<facing>.png, its 8 moments at ONE scale for every facing, the ground under the figure at the same point of
    every cell - or for pixel art walk-guide-<facing>-<sheet>.png, a few frames a sheet already reduced to sprite pixels. The step is measured on east (rendered
    from above as all eight are), the frame the walk stands still in is its narrowest there: the feet passing each other"""
    n = s['frames']; fr = {x: renders(d, x, n) for x in s['drawn']}; east = fr['east'] if 'east' in fr else renders(d, 'east', n)
    W, H = east[0].size; ax, ay = anchor_of(d, (W, H)); bb = [f.getbbox() for v in fr.values() for f in v]
    half = max(max(ax - b[0], b[2] - ax) for b in bb); up = max(ay - b[1] for b in bb); dn = max(0.0, max(b[3] - ay for b in bb))
    v, how = step_of(east, s['person'], plan_feet(s, d)); stand = int(np.argmin([f.getbbox()[2] - f.getbbox()[0] for f in east]))
    info = {'n': n, 'view': s['view'], 'mannequin': s['mannequin'], 'turn': s['turn'] if s['person'] else None, 'pixel': s['pixel'] or None, 'drawn': s['drawn'],
            'step_render': v, 'advance_by': how, 'stand': stand, 'limbs': 4, 'sword': (s['sword'] or {}).get('size'), **extra}
    for old in d.glob('walk-guide-*.png'): old.unlink()
    (d / 'pixel-state.json').unlink(missing_ok=True)          # (the size the first sheet of pixel art was drawn at: of the old guides)
    if s['pixel']: info.update(pixel_guides(s, d, fr, (ax, ay), half, up, dn))
    else:
        # (4 a sheet - "per_sheet": 4, the default: each figure twice as tall, the frames dealt round two sheets a facing, as a side view's are)
        SH = split_sheets(n, s['per_sheet']); _, _, cw, ch = cells(len(SH[0]))[0]; k = min((cw - 60) / (2 * half), (ch - 60) / (up + dn)); gx, gy = cw / 2, ch - 30 - dn * k
        for x, frs in fr.items():
            for gi, idx in enumerate(SH):
                g = Image.new('RGB', SHEET, 'white')
                for j, (cx, cy, _, _) in zip(idx, cells(len(idx))):
                    f = frs[j]; b = f.getbbox(); c = f.crop(b); c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS)
                    g.paste(c, (cx + round(gx + (b[0] - ax) * k), cy + round(gy + (b[1] - ay) * k)), c)
                g.save(guide_path(s, d, x, gi))
        info.update(k=k, anchor=[gx, gy], per_sheet=s['per_sheet'], sheets=SH)
    (d / 'walk-guide.json').write_text(json.dumps(info))
    print(f'mannequin: one whole step carries it {v:.0f} px of the renders along the ground - {how}; it stands still in frame {stand + 1}'); return v


def pixel_frames(s, d, fr, anchor):
    """the renders reduced to sprite pixels (area average, as pixelart.py's guide), the standing figure `pixel` px tall - a lizard `pixel` px LONG (long and low:
    64 px tall it came out about 200 long, one frame a sheet, eight pictures for a walk): {facing: [(rgb, mask)]}, the anchor, the factor"""
    side = d / 'mannequin/render/idle-east.png'          # (a lizard's LENGTH read off its side, as it stands east, from above too: off the design's facing seen from above it came out 1.3 to several times too long)
    ref = Image.open(side if s.get('plan') and side.exists() else d / f'mannequin/render/idle-{design_facing(s)}.png').convert('RGBA').getbbox(); q = s['pixel'] / ((ref[2] - ref[0]) if s.get('plan') else (ref[3] - ref[1])); out = {}
    for x, frs in fr.items():
        out[x] = []
        for f in frs:
            a = np.asarray(f, np.float32) / 255; pm = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); w, h = round(f.width * q), round(f.height * q)
            c = [np.asarray(Image.fromarray(pm[..., i]).resize((w, h), Image.BOX)) for i in range(4)]
            out[x].append((np.clip(np.dstack(c[:3]) / np.maximum(c[3], 1e-4)[..., None], 0, 1), c[3] >= 0.5))
    return out, (anchor[0] * q, anchor[1] * q), q


def put(dst, src, m, ox, oy):
    """src's pixels under mask m into dst at (ox, oy), what falls outside dst left out"""
    H, W = dst.shape[:2]; h, w = m.shape; x0, y0 = max(0, -ox), max(0, -oy); x1, y1 = min(w, W - ox), min(h, H - oy)
    if x1 <= x0 or y1 <= y0: return
    sub = dst[oy + y0:oy + y1, ox + x0:ox + x1]; mm = m[y0:y1, x0:x1]; sub[mm] = src[y0:y1, x0:x1][mm]


def px_idx(L, n, g):
    """the frames on sheet g of a pixel-art layout: dealt round the sheets (`order`), or - laid out before that - one run after another"""
    return list(L['order'][g]) if L.get('order') else list(range(g * L['per'], min(n, g * L['per'] + L['per'])))


def px_guide(d, name, x, g):
    return d / f'{name}-guide-{x}-{g}.png'


def px_drawn(d, name, x, g):
    return d / f'{name}-drawn-{x}-{g}.png'


def pixel_guides(s, d, fr, anchor, half, up, dn, name='walk'):
    """the pixel art's sheets, each facing its own: as many frames side by side as fit (4 if they can), each in the middle of its cell, the ground under them on one
    line; squares of Z px (one sprite pixel) - pixelart.py's size (8 at 96 px; 6 at 128), made smaller down to 6 where that puts four frames on a sheet (a stride
    seen from the side is wide: 2 a sheet at 8 px - and every sheet is a picture paid for)"""
    pf, (pax, pay), q = pixel_frames(s, d, fr, anchor); H_ = s['pixel']; Zmax = 1024 // (H_ * 4 // 3); lay = {}
    for x, frs in pf.items():
        n = len(frs); bb = [(lambda ys, xs: (xs.min(), xs.max() + 1, ys.min(), ys.max() + 1))(*np.nonzero(m)) for _, m in frs]; w = max(b[1] - b[0] for b in bb)
        up_, dn_ = max(pay - b[2] for b in bb), max(0.0, max(b[3] - pay for b in bb))
        fit = [(p_, Z) for p_ in (4, 3, 2, 1) for Z in range(Zmax, min(6, Zmax) - 1, -1) if (1536 // Z) // p_ >= w + 4 and up_ + dn_ <= 1024 // Z - 6]
        if not fit:          # (a move reaching far above the head - a cut with an umbrella raised over it - may need squares of 5 px: the image model draws them larger anyway)
            fit = [(p_, 5) for p_ in (4, 3, 2, 1) if (1536 // 5) // p_ >= w + 4 and up_ + dn_ <= 1024 // 5 - 6]
            if fit: print(f'mannequin: {name} {x} - {round(up_ + dn_)} sprite px from its highest to its lowest point: squares of 5 px to fit it on a sheet')
        if not fit: sys.exit(f'mannequin: {name} - a frame of {x} is {round(up_ + dn_)} x {w} sprite px, too big for a sheet at "pixel": {H_} - a smaller "pixel"')
        per, Z = fit[0]; SW, SH = 1536 // Z, 1024 // Z; CWp = SW // per; gy = round(SH - SH // 12 - dn_)
        if gy - up_ < 2: gy = round(up_ + 2)
        ox = [int((CWp - (b[1] - b[0])) // 2 - b[0]) for b in bb]; oy = int(round(gy - pay)); sheets = -(-n // per)
        order = split_sheets(n, per) if name == 'walk' and sheets > 1 else None          # (a walk's frames dealt round its sheets, as everywhere else)
        for g in range(sheets):
            sh = np.ones((SH, SW, 3), np.float32)
            for j, k in enumerate(order[g] if order else range(g * per, min(n, g * per + per))): put(sh, frs[k][0], frs[k][1], j * CWp + ox[k], oy)
            Image.fromarray((sh * 255).round().astype(np.uint8)).resize((SW * Z, SH * Z), Image.NEAREST).save(px_guide(d, name, x, g))
        lay[x] = {'Z': Z, 'per': per, 'cwp': CWp, 'shp': SH, 'ox': ox, 'oy': oy, 'sheets': sheets, **({'order': order} if order else {})}
        print(f'mannequin: {name + " " if name != "walk" else ""}{x} in pixel art - squares of {Z} px, {per} frames a sheet: {sheets} sheets')
    return {'px': lay, 'q': float(q), 'px_anchor': [float(pax), float(pay)]}


def sheets_of(info, x):
    return info['px'][x]['sheets'] if 'px' in info else len(info.get('sheets') or [0])


OLD_LIMBS = ('walk: the guide is of the mannequin as it was - its two limbs of one side one colour, the prompt now says four colours. Run `mannequin` again '
             '(free: rendered again), look at the guide, then `walk`')


def check_guide(s, info, name, drawing=True):
    if drawing and info.get('limbs') != 4: sys.exit(OLD_LIMBS)
    if drawing and info.get('sword') != (s['sword'] or {}).get('size'): sys.exit(f'walk: the guide is of the mannequin with sword {info.get("sword")} - the spec asks for {(s["sword"] or {}).get("size")}: run `mannequin` again (free)')
    was = (info.get('n'), info.get('mannequin', s['mannequin']), info.get('view', 'side'), info.get('pixel'), info.get('turn', s['turn']) if s['person'] else None)
    now = (s['frames'], s['mannequin'], s['view'], s['pixel'] or None, s['turn'] if s['person'] else None)
    if was != now or (info.get('drawn') and not set(s['drawn']) <= set(info['drawn'])):
        sys.exit(f'walk: {name} was laid out for {was[0]} frames of "{was[1]}", view "{was[2]}"{", pixel " + str(was[3]) if was[3] else ""} - the spec asks for '
                 f'{now[0]} of "{now[1]}", view "{now[2]}"{", pixel " + str(now[3]) if now[3] else ""}{" (or other facings)" if was == now else ""}: run `mannequin` '
                 'again (free) and look at the guides')


def mannequin_words(s):
    if s.get('plan'): return (PLAN_WORDS[s['plan']][0].split('. It has')[0], 'skin and no markings')
    return ('a plain bald MANNEQUIN of a person', f'hair and no clothes ({EYES})') if s['person'] else ('a plain MANNEQUIN of a four-legged animal', f'coat and no tail ({EYES_A})')


def limbs(s):
    if s.get('plan'): return PLAN_WORDS[s['plan']][1]
    return LIMBS_P if s['person'] else LIMBS_A


def marks(s):
    return MARKS


def pose_words(s):
    if s['person']: return ("Each arm and each leg where the mannequin's limb of the same colour is and bent as it is bent, each foot exactly where the mannequin's foot is, the "
                            "head, the shoulders and the hips where the mannequin's are. The body under the clothes IS the mannequin's. ")
    return ("Every leg where the mannequin's leg of the same colour is and bent as it is bent, each paw exactly where the mannequin's paw is, the back, the chest and the "
            "neck where the mannequin's are, the legs exactly as long as the mannequin's. ")


def own_words(s, x):
    back = s['above'] and x.startswith('north')
    if s['person']:
        return ("On it, the character of image 2: its own head and hair, its own clothes and everything it wears"
                + (" - seen from BEHIND: the back of its head and hair, the back of every garment, drawn as they must be to belong to what image 2 shows; its face does not show. "
                   if back else " - its face, its hair and every garment turned to this view. ")
                + "Hair and loose cloth (a cloak, a skirt, a braid, a strap) sway a little with the step. ")
    return ("It is the creature of image 2 with its own build, its own head and face, its own coat and markings and its own TAIL, swaying a little from frame to frame"
            + (" - seen from BEHIND: its back, its hindquarters and its tail, the back of its head; its face does not show. " if back else ". "))


def above_prompt(s, x, idx=None, refs=None):
    """the walk of ONE facing seen from above, drawn on its guide (image 1) as the design (image 2) - the sheet the user's isometric test drew a guard on
    (`idx`: the frames of this sheet, when a facing is drawn on two)"""
    n = len(idx) if idx else s['frames']; c, r = GRID[n]; man, bare = mannequin_words(s); w = 'character' if s['person'] else 'creature'
    rows = f"in {r} row{'s' if r > 1 else ''} of {c} - {n} moments of one walking step, read left to right{', top row first' if r > 1 else ''}" + (f", the last {c * r - n} place{'s' if c * r - n > 1 else ''} on the sheet left EMPTY - leave it white" if c * r > n else '')
    return (f"Image 1 is a POSE SHEET: {man} shown {n} times, {rows}. It has no {bare} - it shows only the pose and the VIEW. It is seen by a game's camera from ABOVE, "
            f"looking about {s['pitch']} degrees down - {'the top of the head and the shoulders show' if s['person'] else 'the top of its back and of its head show'}, the "
            f"legs are a little shortened. In every one it {VIEWS[x]}. Its {limbs(s)}; the rest of it is grey. " + (refs or f"Image 2 is a {w} of a game, drawn standing - it shows WHO "
            f"it is, not the view. ") + f"Draw the {w} of image 2 {n} times - one in place of each mannequin, at that mannequin's place and size on the sheet, in exactly that "
            "mannequin's pose AND seen exactly as the mannequin is seen: from the same height above, turned the same way. " + pose_words(s) + sword_words(s) + own_words(s, x)
            + f"It is the same {w} in all {n}: the same colours, the same drawing style and line as image 2, the same size. NOTHING of the mannequin shows in the finished "
            f"sheet: none of its {marks(s)}, none of its smooth bare shape{', no bald head' if s['person'] else ''} - only the {w}s. Each one whole, none touching "
            "another or the sheet's edge. Plain pure white background: no ground, no shadow, no lines, no numbers, no text.")


def pixel_prompt(s, info, x, g):
    """a sheet of the walk as pixel art, on the mannequin reduced to sprite pixels (image 1), as the design (image 2), going on from the first sheet (image 3)"""
    n = s['frames']; per = info['px'][x]['per']; idx = px_idx(info['px'][x], n, g); Z = info['px'][x]['Z']; man, bare = mannequin_words(s); w = 'character' if s['person'] else 'creature'
    view = (f"seen by a game's camera from ABOVE, looking about {s['pitch']} degrees down; in every cell it {VIEWS[x]}" if s['above'] else
            "seen straight from the side; in every cell it walks to the RIGHT" + (", its body turned a little toward the viewer" if s['person'] else ''))
    return (f"Image 1 is a SHEET of {len(idx)} frames of one walking step, side by side, read left to right: {man} {view}, already reduced to LOW-RESOLUTION PIXELS - every "
            f"square of {Z}x{Z} px in the picture is ONE sprite pixel, on a grid that starts at the picture's top-left corner; the figure is about {s['pixel']} sprite pixels "
            f"{'long' if s.get('plan') else 'tall'}. It has no {bare} - it shows only the pose and the view. Its {limbs(s)}; the rest of it is grey.\n"
            f"Redraw EVERY cell as FINISHED PIXEL ART of the {w} of image 2, ON THE SAME GRID: every sprite pixel one flat {Z}x{Z} square of a single colour, its edges "
            "exactly on the grid - no anti-aliasing, no blur, no gradients, no dithering, no half-pixels, no detail smaller than one square. Decide every pixel as a pixel "
            "artist would: a dark outline one sprite pixel wide around the whole figure; one-pixel darker lines INSIDE the figure wherever one part passes in front of "
            "another (an arm in front of the body, the near leg in front of the far one); each area in two or three flat tones (light, base, shadow) in clean large "
            f"clusters; {'a face that reads at this size; ' if s['person'] else ''}about 16 colours in all, the SAME colours in every cell"
            + (f" ({s['pixel_words']})" if s.get('pixel_words') else '') + ".\n"
            "Keep the sheet exactly as it is: the same cells, each figure at exactly the same position, size and pose - the same pixels covered. " + pose_words(s) + sword_words(s) + own_words(s, x)
            + f"The same {w} in every cell. NOTHING of the mannequin shows: none of its {marks(s)}{', no bald head' if s['person'] else ''}. Nothing between the cells, "
            "no borders, no numbers.\n"
            + (f"Image 2 is the {w} ALREADY DRAWN AS PIXEL ART, on this same grid and at this same size: draw it EXACTLY so in every cell - the same outline, the "
               "same colours and shading, the same face, hair and clothes, each part drawn with the same pixels where the pose allows; only its pose is not to be "
               "copied (it stands still there; here it walks as image 1).\n" if s.get('pixel_ref') else
               f"Image 2 is the {w} as a finished illustration: {'the face, the hair, the outfit' if s['person'] else 'the head, the coat, the markings'} and the colours to "
               "match - NOT its drawing style, NOT its pose and NOT its view.\n")
            + (("Image 3 is the FIRST sheet of this same walk, already drawn as pixel art: the same " + w + ", the same colours, outline and shading, the same size of "
               "square. THIS sheet's cells are OTHER moments of the step, each a little after the same cell of image 3 - draw them in THIS sheet's poses (image 1).\n")
               if g and info['px'][x].get('order') else ("Image 3 is the FIRST frames of this same walk, already drawn as pixel art: continue it exactly - the same " + w + ", the same colours, outline and shading, "
               "the same size of square - but in the poses of THIS sheet's cells (image 1).\n" if g else ''))
            + f"The {w}: {s['what']} Plain pure white background, no shadow on the ground, no text.")


def pixel_design(s, d, root, args):
    """PAID (~$0.07): the character drawn ONCE as pixel art - standing as the mannequin stands, at the walk's size and on its grid (the standing render reduced
    to sprite pixels as the walk's guides are) - from the design. Every sheet of the walk is then drawn AS IT: its outline, colours, shading and face decided
    once, not read again from the painted design on every sheet (the user: "make the pixel art with GPT first and have it draw in that style" - a sheet drawn
    from the illustration had its own face and, once, a leg bent the wrong way)"""
    if not s['pixel']: sys.exit('pixeldesign: for a walk drawn as pixel art ("pixel" in the spec)')
    gj, ds = d / 'walk-guide.json', d / 'design.png'
    if not gj.exists(): sys.exit('pixeldesign: `mannequin` first')
    if not ds.exists(): sys.exit('pixeldesign: `design` first - the pixel design is drawn from it')
    out = d / 'design-pixel.png'
    if out.exists() and not args.again: return print(f'pixeldesign: {out} is there (--again to draw it anew)')
    info = json.loads(gj.read_text()); x = design_facing(s); L = info['px'][x]; Z = L['Z']
    idle = Image.open(d / f'mannequin/render/idle-{x}.png').convert('RGBA'); pf, (pax, pay), _ = pixel_frames(s, d, {x: [idle]}, anchor_of(d, idle.size)); rgb, m = pf[x][0]
    S_ = 1024 // Z; ys, xs = np.nonzero(m); gy = round(S_ - S_ // 10); sh = np.ones((S_, S_, 3), np.float32)
    put(sh, rgb, m, int(S_ // 2 - (xs.min() + xs.max() + 1) / 2), int(round(gy - ys.max() - 1)))
    g = d / 'design-pixel-guide.png'; Image.fromarray((sh * 255).round().astype(np.uint8)).resize((S_ * Z, S_ * Z), Image.NEAREST).save(g)
    man, bare = mannequin_words(s); w = 'character' if s['person'] else 'creature'
    seen = (f"seen from {s['pitch']} degrees above, as the game's camera sees it, turned {x.replace('-', ' ')} (south is toward the viewer)" if s['above'] else
            "seen straight from the side and facing RIGHT" + (", its body turned a little toward the viewer" if s['person'] else ''))          # (from above it said "from the side" too: a review)
    P = (f"Image 1 is {man} standing, {seen}"
         + f", already reduced to LOW-RESOLUTION PIXELS - every square of {Z}x{Z} px in the picture is ONE sprite pixel, on a grid that starts at the picture's "
         f"top-left corner; the figure is about {s['pixel']} sprite pixels {'long' if s.get('plan') else 'tall'}. It has no {bare} - it shows only the pose, the view and "
         f"the build. Its {limbs(s)}; the rest of it is grey.\n"
         f"Redraw it as FINISHED PIXEL ART of the {w} of image 2, ON THE SAME GRID: every sprite pixel one flat {Z}x{Z} square of a single colour, its edges exactly "
         "on the grid - no anti-aliasing, no blur, no gradients, no dithering, no half-pixels, no detail smaller than one square. Decide every pixel as a pixel artist "
         "would: a dark outline one sprite pixel wide around the whole figure; one-pixel darker lines INSIDE the figure wherever one part passes in front of another; "
         f"each area in two or three flat tones (light, base, shadow) in clean large clusters; {'a face that reads at this size; ' if s['person'] else ''}about 16 colours "
         "in all" + (f" ({s['pixel_words']})" if s.get('pixel_words') else '') + ". This is the character's pixel design: every frame of its walk will be drawn "
         "as this one is, so make it clean and clear.\n"
         "The figure at exactly the same position, size and pose as the mannequin - the same pixels covered, standing as it stands. " + pose_words(s) + sword_words(s)
         + own_words(s, x) + f"NOTHING of the mannequin shows: none of its {marks(s)}{', no bald head' if s['person'] else ''}.\n"
         f"Image 2 is the {w} as a finished illustration: {'the face, the hair, the outfit' if s['person'] else 'the head, the coat, the markings'} and the colours to "
         f"match - NOT its drawing style, NOT its pose and NOT its view.\nThe {w}: {s['what']} Plain pure white background, no shadow on the ground, no text.")
    if not CP.gate(args, 'pixeldesign: one OpenAI picture, about $0.07'): return
    (d / 'design-pixel-prompt.txt').write_text(P); c = draw('pixeldesign', P, [g, ds], out, '1024x1024')
    (d / 'design-pixel.json').write_text(json.dumps({'Z': Z, 'pixel': s['pixel'], 'facing': x}))          # (the grid it is drawn on: pixel_ref)
    print(f'pixeldesign: {out}  ${c:.2f} - look at it; then `walk --again` draws every sheet as it')


def pixel_ref(s, d, Z):
    """the pixel design (`pixeldesign`) to draw a sheet of squares of Z px as - or None: drawn before the design it was made from (`design --again`),
    or for another "pixel", it is not this character's any more (a review: every paid sheet was drawn as the old look). On a sheet of other squares
    (a facing's own Z, an action's) it is given redrawn on them - the same sprite pixels, each Z px - where it said "on this same grid" and was not"""
    ref, ds, nj = d / 'design-pixel.png', d / 'design.png', d / 'design-pixel.json'
    if not ref.exists(): return None
    meta = json.loads(nj.read_text()) if nj.exists() else {}
    if (ds.exists() and ds.stat().st_mtime > ref.stat().st_mtime) or (meta and meta.get('pixel') != s['pixel']):
        print(f'NOTE: {ref.name} is of an older design or another "pixel" - drawn from the design instead (`pixeldesign --again` to draw it anew)'); return None
    z0 = meta.get('Z')
    if not z0 or z0 == Z: return ref
    im = Image.open(ref).convert('RGB'); n_ = im.width // z0
    sp = im.resize((n_, n_), Image.NEAREST, box=(0, 0, n_ * z0, n_ * z0))          # (each square's middle: square i's centre is (i + 0.5) * z0)
    out = d / f'design-pixel-z{Z}.png'; sp.resize((n_ * Z, n_ * Z), Image.NEAREST).save(out); return out


def walk_grid(s, d, root, args):
    """PAID: each facing's walk (seen from above), or each sheet of pixel art, one OpenAI picture - `--only south-east,east` for some"""
    gj, ds = d / 'walk-guide.json', d / 'design.png'
    if not gj.exists(): sys.exit('walk: `mannequin` first - and look at the guides')
    if not ds.exists(): sys.exit('walk: `design` first - the walk is drawn as the design')
    info = json.loads(gj.read_text()); check_guide(s, info, 'the guides')
    if s['pixel'] and pixel_ref(s, d, info['px'][s['drawn'][0]]['Z']):        # (`pixeldesign`: the look drawn once as pixel art - every sheet drawn as it)
        s['pixel_ref'] = True; print('walk: drawn as design-pixel.png (the pixel design)')
    only = args.only.split(',') if args.only else s['drawn']; bad = [x for x in only if x not in s['drawn']]
    if bad: sys.exit(f'walk: --only {",".join(bad)} - the facings drawn here are {", ".join(s["drawn"])}' + (f' ({", ".join(s["mirrored"])} flipped from their pairs)' if s['mirrored'] else ''))
    front = design_facing(s); only = sorted(only, key=lambda x: x != front)          # (the design's facing first: the others are drawn with it beside them)
    jobs = [(x, g) for x in only for g in range(sheets_of(info, x)) if args.again or not drawn_path(s, d, x, g).exists()]
    if not jobs: print('walk: every facing asked for is drawn (--again to draw anew); cut'); cut_grid(s, d); return game_json(s, d)
    T = turn_views(d) if not s['pixel'] else None
    if T: print('walk: each facing drawn with the turnaround\'s nearest view')
    extra = lambda x, g: (len(refs_for(s, d, x)) - 1) if T else 0
    if not CP.gate(args, f'walk: {len(jobs)} OpenAI picture{"s" if len(jobs) > 1 else ""}, about ${sum(0.07 + 0.02 * (g > 0) + 0.02 * extra(x, g) for x, g in jobs):.2f} - '
                         + ', '.join(f'{x}' + (f' sheet {g + 1}' if sheets_of(info, x) > 1 else '') for x, g in jobs)): return
    spent = 0.0
    if s['pixel'] and (design_facing(s), 0) in jobs: (d / 'pixel-state.json').unlink(missing_ok=True)      # (the first sheet cut - the design's facing's - drawn anew: the size every sheet is brought to is its, again)
    for x, g in jobs:
        out = drawn_path(s, d, x, g)
        if T:          # (a turnaround: the views nearest this facing, then this facing's first sheet - no other facing's sheet: a south walk given the south-east one came back turned toward it)
            refs = refs_for(s, d, x); imgs = [guide_path(s, d, x, g)] + [f for f, _ in refs]; words = refs_words(refs)
            if g: imgs.append(drawn_path(s, d, x, 0))
            P = above_prompt(s, x, (info.get('sheets') or [None])[g], words) + (between_sheet(len(imgs)) if g else '')
        else:
            P = pixel_prompt(s, info, x, g) if s['pixel'] else above_prompt(s, x, (info.get('sheets') or [None])[g]) + (BETWEEN_SHEET if g else '')
            imgs = [guide_path(s, d, x, g), (pixel_ref(s, d, info['px'][x]['Z']) if s.get('pixel_ref') else None) or ds] + ([drawn_path(s, d, x, 0)] if g else [])
        out.with_name(out.stem.replace('drawn', 'prompt') + '.txt').write_text(P); c = draw(f'walk {x}', P, imgs, out, f'{SHEET[0]}x{SHEET[1]}'); spent += c
        print(f'walk: {out}  ${c:.2f}')
    print(f'walk: ${spent:.2f} spent'); cut_grid(s, d); game_json(s, d)


def feet_dx(gm, m, P):
    """how far across to move a drawing to put its feet - the middle of its lowest 4 % - over the mannequin's (at most P)"""
    def mid(k):
        ys = np.nonzero(k.any(1))[0]
        if not len(ys): return None
        band = k[max(ys[0], ys[-1] - max(2, round(0.04 * np.ptp(ys)))):ys[-1] + 1]; xs = np.nonzero(band.any(0))[0]; return (xs[0] + xs[-1]) / 2
    a, b = mid(gm), mid(m)
    return 0 if a is None or b is None else int(np.clip(round(a - b), -P, P))


def head_dy(gm, m, P):
    """how far down a frame drawn from above is moved to put its lowest point (the nearer foot) on the mannequin's, at most P px"""
    a, b = np.nonzero(gm.any(1))[0], np.nonzero(m.any(1))[0]; return int(np.clip(int(a[-1]) - int(b[-1]), -P, P)) if len(a) and len(b) else 0


def cut_grid(s, d):
    """FREE: every facing drawn cut again -> out/walk-<facing>.png (a side view's pixel art: out/walk.png), out/pause-<facing>.png, out/creature.json"""
    info = json.loads((d / 'walk-guide.json').read_text()); check_guide(s, info, 'the guides', drawing=False)
    got = [x for x in s['drawn'] if all(drawn_path(s, d, x, g).exists() for g in range(sheets_of(info, x)))]
    if not got: return print('cut: no facing drawn yet - `walk`')
    front = design_facing(s) if design_facing(s) in got else got[0]; got = [front] + [x for x in got if x != front]
    fr = cut_pixel(s, d, info, got) if s['pixel'] else cut_above(s, d, info, got)
    assemble(s, d, info, fr)
    low = [x for x in got if s['person'] and min(OVER.get(x) or [1]) < s['redo_below']]
    if low: print(f'cut: {", ".join(low)} - a frame under {s["redo_below"]} overlap with the mannequin: LOOK at them; `walk --only {",".join(low)} --again` (PAID) draws them anew')


NECK = 0.16                                   # (charpipe.py's "neck": the share of the figure's height its head and neck take - CL.rescale_head scales the head about it
#  when no chin is found)
CHIN = {}                                     # {facing: soles-to-chin over crown-to-soles} of the walk just cut (CL.chin_shares): the neck under the chin in a frame
#                                               whose face is not seen - a back, a profile (cut_above sets it; empty without mediapipe)


def even_heads(frames, k=None, chin=None):
    """A PERSON'S HEADS TO ONE SIZE over a walk (CL.steady, as charpipe.py's `finish` evens a drawn character's): the image model draws each frame's head
    a little bigger or smaller (the guard from above: his head 8 % apart between frames - the user: "the head changes size too"). `k`: each frame's
    scale still to come (a row brought to the facing's size) - the heads are measured as they will be, the correction laid on the frames as they are.
    -> (frames, the heads' factors)"""
    px, CL.PX = CL.PX, 1.0
    try:
        tmp = [f.resize((round(f.width * c), round(f.height * c)), Image.LANCZOS) if c != 1.0 else f for f, c in zip(frames, k or [1.0] * len(frames))]
        _, hk = CL.steady(tmp, NECK, chin)
        return [CL.rescale_head(f, c, NECK, chin=chin) if abs(c - 1) >= 0.004 else f for f, c in zip(frames, hk)], hk
    finally: CL.PX = px


def crown_height(m):
    """a figure's height from its CROWN to its soles (CL._figure: what stands up off the head - bunny ears, a hat - left out). Each facing is brought to
    the mannequin's height by it: measured to the ears' tips, a facing whose ears stood taller (a side view: both ears in a row) came out shrunk - the
    facings 8 % apart in height (the user: "the head looks bigger from the side")"""
    t, H = CL._figure(np.dstack([np.zeros(m.shape + (3,)), m * 255.0])); return H


def cut_above(s, d, info, got):
    """each facing's painted walk cut by its guide's cells; a person's frame moved across to put its head over the mannequin's, every frame down to put its nearer foot
    on the mannequin's; each facing's figures brought to one size (the image model draws each picture at a size of its own), the first facing's first frame `height`"""
    n = s['frames']; gx, gy = info['anchor']; P = HEAD_MAX; out = {}; ratio = {}; rowk = {}
    SH = info.get('sheets') or [list(range(n))]
    for x in got:
        fs, hs, gh, mv, iou, hc, gms, row = [None] * n, [None] * n, [None] * n, [None] * n, [None] * n, [], [None] * n, [None] * n
        for gi, idx in enumerate(SH):          # (two sheets a facing at 4 a sheet: each frame back into its place)
          src = drawn_path(s, d, x, gi); im = Image.open(src).convert('RGB'); im = im if im.size == SHEET else im.resize(SHEET, Image.LANCZOS)
          guide = Image.open(guide_path(s, d, x, gi)).convert('RGB')
          for i, (cx, cy, cw, ch) in enumerate(cells(len(idx))):
            j = idx[i]; c, m = figure_in_cell(src, im, (cx, cy, cw, ch), i, len(idx), f'`walk --only {x} --again`'); gm = np.asarray(guide.crop((cx, cy, cx + cw, cy + ch))).min(2) < 245
            dx = head_dx(gm, m, P) if s['person'] else 0; dy = head_dy(gm, m, P); mv[j] = (dx, dy); row[j] = (gi, cy)
            w = Image.new('RGBA', (cw + 2 * P, ch + 2 * P), (0, 0, 0, 0)); w.paste(cut_out(c, m), (P + dx, P + dy)); fs[j] = w
            m2 = np.asarray(w)[P:P + ch, P:P + cw, 3] > 128; iou[j] = round(float((m2 & gm).sum() / max(1, (m2 | gm).sum())), 2); gms[j] = gm
            if s['sword']: hc.append(held_cover(np.asarray(guide.crop((cx, cy, cx + cw, cy + ch))), m2, max(2, round(0.012 * np.ptp(np.nonzero(gm.any(1))[0])))))
            hs[j] = crown_height(m); gh[j] = np.ptp(np.nonzero(gm.any(1))[0])
        ratio[x] = float(np.median(hs) / np.median(gh)); out[x] = [(f, (gx + P, gy + P)) for f in fs]; OVER[x] = iou
        # EACH ROW OF THE SHEET BROUGHT TO THE FACING'S SIZE: the image model draws one row a little larger than the other - the guard's second row 7 %
        # taller, his head jumping 10 px up mid-walk while his feet kept to the mannequin's (the user: "the legs go lower and higher")
        rr = {y: float(np.median([hs[i] / gh[i] for i in range(n) if row[i] == y])) for y in set(row)}          # (a row: of one sheet - two sheets, two rows of one)
        # (against the median of the SAME per-frame ratios the rows are read by - the median heights' ratio is another number, and with one row of
        #  four it rescaled a whole facing for nothing: a review, 2026-11-29)
        rall = float(np.median([hs[i] / gh[i] for i in range(n)]))
        rowk[x] = [rall / rr[row[i]] if len(rr) > 1 and abs(rall / rr[row[i]] - 1) > 0.02 else 1.0 for i in range(n)]
        print(f'  {x}: moved {mv} px (across: the head over the mannequin\'s; down: the nearer foot on its); {ratio[x]:.2f}x the mannequin\'s height'
              + (f'; rows drawn {", ".join(f"{v / rall:.2f}" for _, v in sorted(rr.items()))}x that - each brought to it' if any(k != 1.0 for k in rowk[x]) else ''))
        low_overlap(s, x, iou, f'`walk --only {x} --again`')
        if hc: say_held(x, hc, f'`walk --only {x} --again`')
        GMS[x] = gms
    if s['person']:
        # THE NECK UNDER THE CHIN in every facing (CL.chin_shares - one whose face is not seen takes the chin's height from the others), then each walk's heads to one size
        CHIN.clear(); CHIN.update(CL.chin_shares({x: [f for f, _ in fl] for x, fl in out.items()}))
        if CHIN: print('  the neck under the chin: soles-to-chin ' + ', '.join(f'{x} {v:.3f}' for x, v in CHIN.items()) + ' of the height')
        for x in out:
            fs, hk = even_heads([f for f, _ in out[x]], rowk[x], CHIN.get(x)); out[x] = [(f, (gx + P, gy + P)) for f in fs]
            if max(hk) - min(hk) > 0.02: print(f'  {x}: heads evened - each made {[round(float(c), 2) for c in hk]} times as big')
    if s['person'] and len(out) > 1: heads_over_facings(s, d, info, out, GMS)
    R = float(np.median(list(ratio.values()))); h0 = (lambda b: b[3] - b[1])(out[got[0]][0][0].getbbox()) * R / ratio[got[0]] * rowk[got[0]][0]; G = s['height'] / h0          # (its row's size in too: the first frame IS `height`)
    drift = {x: round(R / r, 3) for x, r in ratio.items() if abs(R / r - 1) > 0.03}
    if drift: print(f'  brought to one size - each facing\'s figures made this many times as big: {drift}')
    return {x: [(f, a, G * R / ratio[x] * rowk[x][i]) for i, (f, a) in enumerate(fl)] for x, fl in out.items()} | {'_scale': G * info['k'], '_ratio': R}


def px_lay(m, rm):
    """a sprite's mask laid on the guide's where the two overlap most -> (overlap, row, column) (pixelart.py's lay)"""
    y0, y1, x0, x1 = (lambda ys, xs: (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1))(*np.nonzero(rm)); R = np.pad(rm, 12); best = (-1, 0, 0)
    for oy in range(y0 + (y1 - y0 - m.shape[0]) // 2 - 6, y0 + (y1 - y0 - m.shape[0]) // 2 + 7):
        for ox in range(x0 + (x1 - x0 - m.shape[1]) // 2 - 6, x0 + (x1 - x0 - m.shape[1]) // 2 + 7):
            w = R[oy + 12:oy + 12 + m.shape[0], ox + 12:ox + 12 + m.shape[1]]
            if w.shape != m.shape: continue
            sc = (w & m).sum() / (rm.sum() + m.sum() - (w & m).sum())
            if sc > best[0]: best = (sc, oy, ox)
    return best


def scale_about(a, ref, my, mx):
    """an array (a mask, or an RGB picture) made `ref` times its size about the point (my, mx), kept in the place and the size it had (False / white round it)"""
    rgb = a.ndim == 3; H, W = a.shape[:2]
    big = np.asarray(Image.fromarray(a.astype(np.uint8) if rgb else a).resize((max(1, round(W * ref)), max(1, round(H * ref))), Image.NEAREST))
    C = np.full_like(a, 255) if rgb else np.zeros((H, W), bool); dy, dx = round(my * ref - my), round(mx * ref - mx)
    ys, xs = slice(max(0, dy), min(big.shape[0], H + dy)), slice(max(0, dx), min(big.shape[1], W + dx))
    C[ys.start - dy:ys.stop - dy, xs.start - dx:xs.stop - dx] = big[ys, xs]; return C


def px_lay_scaled(m, gm, ref, my, mx):
    """a sprite's mask laid on the guide's as px_lay does, the guide first made `ref` times its size about its middle (my, mx) - the size the sprite was drawn at.
    (Laid on the guide as it is, a sprite drawn 1.24x its size could sit anywhere in the 24 % it was taller: the rain girl's feet came out 5-7 sprite px
    under the others' in three frames of eight.) → (overlap, row, column) in the guide's own place"""
    P = 24; G = np.pad(gm, P); H, W = G.shape; big = np.asarray(Image.fromarray(G).resize((round(W * ref), round(H * ref)), Image.NEAREST))
    ys, xs = np.nonzero(big); ys = ys - round((my + P) * ref - (my + P)); xs = xs - round((mx + P) * ref - (mx + P)); ok = (ys >= 0) & (ys < H) & (xs >= 0) & (xs < W)
    C = np.zeros((H, W), bool); C[ys[ok], xs[ok]] = True; sc, oy, ox = px_lay(m, C); return sc, oy - P, ox - P


def cut_pixel(s, d, info, got, name='walk'):
    """each sheet of pixel art read on the grid it was drawn on (pixelgrid.py, the white shut in between the legs told from white things by the AI cut-out), every sheet
    brought to the first's size, each sprite laid where it covers the guide's best; then one palette of "colours" (32) for every frame of every facing.
    AN ACTION (`name`): its frames brought to the WALK's size and given the walk's palette - the same sprite, not one 3 % smaller and of other colours"""
    import pixelgrid as PG, pixelkit as PK
    n = info.get('n', s['frames']); pad = 12; walk = name == 'walk'
    fr = {x: renders(d, x, n) for x in got} if walk else {'east': action_frames(d, name, n)}; size = fr[got[0]][0].size; pf, (pax, pay), _ = pixel_frames(s, d, fr, anchor_of(d, size))
    st = d / 'pixel-state.json'; state = json.loads(st.read_text()) if st.exists() else {}; out = {}; ref = None if walk else state.get('scale')
    for x in got:
        fl = []; ovs = []; hcs = []; L = info['px'][x]; Z, per, CWp, SHp = L['Z'], L['per'], L['cwp'], L['shp']; PG.Z = Z
        for g in range(L['sheets']):
            src = px_drawn(d, name, x, g); im = Image.open(src).convert('RGB'); a = np.asarray(im, np.float32) / 255; idx = px_idx(L, n, g)
            lab, _ = ndimage.label(ndimage.binary_opening(a.min(2) < 0.93, np.ones((3, 3)))); cw = CWp * Z * im.width / SHEET[0]; boxes = [None] * len(idx); big = [0] * len(idx)
            for k, sl in enumerate(ndimage.find_objects(lab)):
                npx = int((lab[sl] == k + 1).sum()); c_ = int((sl[1].start + sl[1].stop) / 2 // cw)
                if npx < 40 or c_ >= len(idx): continue
                b = boxes[c_]; big[c_] = max(big[c_], npx); bx = (sl[0].start, sl[0].stop, sl[1].start, sl[1].stop)
                boxes[c_] = bx if b is None else (min(b[0], bx[0]), max(b[1], bx[1]), min(b[2], bx[2]), max(b[3], bx[3]))
            if min(big) < 4000: sys.exit(f'cut: {src.name} has {sum(v >= 4000 for v in big)} figures for {len(idx)} frames - look at it; '
                                         + (f'`walk --only {x} --again`' if walk else f'`action {name} --again`') + ' (PAID)')
            bxs = [(max(0, x0 - 12), max(0, y0 - 12), min(im.width, x1 + 12), min(im.height, y1 + 12)) for y0, y1, x0, x1 in boxes]
            crops = [a[b[1]:b[3], b[0]:b[2]] for b in bxs]; fgs = [ai_mask(src, im, b) for b in bxs]; PG.PITCH_[0] = PG.pitch_of(crops)
            gms = []; anc = []
            for i in idx:
                gm = np.zeros((SHp, CWp), bool); put(gm, np.ones_like(pf[x][i][1]), pf[x][i][1], L['ox'][i], L['oy']); gms.append(gm); anc.append((L['ox'][i] + pax, L['oy'] + pay))
            # each sheet's size against the guide BY HEIGHT, frame for its own frame (a walk stands upright in every frame): the figures of two sheets of one
            # facing were drawn the same height (747-766 px) but their squares read 8.09 and 8.59 px - by how the shape fits (pixelart.py's size_on_render) the
            # second came out 6 % LARGER and was made smaller still: its sprites 84 px tall beside the first's 90-94. By height it is read 0.94 and brought up
            reads = [PG.read(c, 0.0, 0.27, fg=q) for c, q in zip(crops, fgs)]
            rs = [r[1].shape[0] / (np.ptp(np.nonzero(gm.any(1))[0]) + 1) for r, gm in zip(reads, gms)]; rsh = float(np.median(rs))
            ref = (state.setdefault('scale', round(rsh, 4)) if walk else round(rsh, 4)) if ref is None else ref; k_ = ref / rsh if abs(ref / rsh - 1) > 0.012 else 1.0
            if k_ != 1.0:
                sz = [(round(c.shape[1] * k_), round(c.shape[0] * k_)) for c in crops]
                crops = [np.asarray(Image.fromarray((c * 255).round().astype(np.uint8)).resize(z, Image.LANCZOS), np.float32) / 255 for c, z in zip(crops, sz)]
                fgs = [np.asarray(Image.fromarray(q).resize(z, Image.NEAREST)) for q, z in zip(fgs, sz)]; reads = [PG.read(c, 0.0, 0.27, fg=q) for c, q in zip(crops, fgs)]
            print(f'  {x} sheet {g + 1}: squares of {PG.PITCH_[0]:.2f} px (asked {Z}), drawn {rsh:.2f}x the guide' + (f' - brought to {ref:.2f}x' if k_ != 1.0 else ''))
            for j_, ((low, m, hr), gm, (ax, ay)) in enumerate(zip(reads, gms, anc)):
                # the sprite is drawn about `ref` times the guide's size (the image model's own: ~1.1): laid on the guide's middle, its ground is the guide's anchor moved
                # out from that middle as much - so a sprite's feet stand on it, not 5 % under it
                ys, xs = np.nonzero(gm); my, mx = (ys.min() + ys.max() + 1) / 2, (xs.min() + xs.max() + 1) / 2; _, oy, ox = px_lay_scaled(m, gm, ref, my, mx)
                if s['person'] and not walk:          # an action: across where the whole shape covers the guide best (an umbrella overhead tops the head), down its lowest point on the guide's
                    sy_ = np.nonzero(m)[0]; oy = int(round(my + (ys.max() - my) * ref - sy_.max()))
                elif s['person']:
                    # A PERSON'S WALK: the head over the mannequin's head, the lowest point (a foot) on its ground - not where the whole shape overlaps it
                    # best: an umbrella held out ahead, drawn at another angle than the stick, pulled the rain girl's last three frames 3-4 px forward and
                    # one 3 px off the ground, while the mannequin's head kept within a pixel and its feet on one line in all eight
                    band = lambda a, y0, y1: a[y0:y0 + max(2, round(0.12 * (y1 - y0)))]
                    ghx = float(np.nonzero(band(gm, ys.min(), ys.max()))[1].mean()); sy_, sx_ = np.nonzero(m); shx = float(np.nonzero(band(m, sy_.min(), sy_.max()))[1].mean())
                    ox = int(round(mx + (ghx - mx) * ref - shx)); oy = int(round(my + (ys.max() - my) * ref - sy_.max()))
                if s['sword'] and (walk or s['actions'][name].get('hold', True) is True):          # the held thing where the 3D has it, on the guide's sprite pixels
                    i_ = idx[j_]; gr = np.full((SHp, CWp, 3), 255, np.uint8); put(gr, (pf[x][i_][0] * 255).round().astype(np.uint8), pf[x][i_][1], L['ox'][i_], L['oy'])
                    dm = np.zeros((SHp, CWp), bool); put(dm, np.ones(m.shape, bool), m, ox, oy); hcs.append(held_cover(scale_about(gr, ref, my, mx), dm, 1))
                cs = (SHp + 2 * pad, round(CWp * 1.3) + 2 * pad); sh_ = (cs[1] - 2 * pad - CWp) // 2
                big_ = np.asarray(Image.fromarray(gm).resize((round(gm.shape[1] * ref), round(gm.shape[0] * ref)), Image.NEAREST)); ovs.append(round(float(px_lay(m, big_)[0]), 2))
                fl.append((low, m, hr, cs, (ox + pad + sh_, oy + pad), (mx + (ax - mx) * ref + pad + sh_, my + (ay - my) * ref + pad)))
        out[x] = fl; OVER[x if walk else name] = ovs; low_overlap(s, x if walk else name, ovs, f'`walk --only {x} --again`' if walk else f'`action {name} --again`')
        if hcs: say_held(x if walk else name, hcs, f'`walk --only {x} --again`' if walk else f'`action {name} --again`')
    if walk: st.write_text(json.dumps(state))
    # ONE PALETTE FOR THE BODIES, ONE FOR THE HEADS (pixelart.py's way: among a body's colours a face's few - the eyes, a brow, a beard's edge - were lost, and a
    # face came back a blank of skin). The heads' rows are not cleaned of lone pixels either: an eye is one. White is kept white (k-means greys an eye's white)
    nb = int(s.get('colours', 32)); nh = min(13, max(3, round(nb * 0.36))); nb = max(3, nb - nh)
    def pal(pix, k):
        pl = PK.palette(pix, k)
        if (pix.min(1) > 0.9).sum() >= 2: pl = np.vstack([pl, PK.lab(np.ones((1, 3)))])
        return pl, np.clip(PK.lab2rgb(pl), 0, 1)
    body = lambda low, m, hr: np.concatenate([low[:hr[0]][m[:hr[0]]], low[hr[1]:][m[hr[1]:]]]); head = lambda low, m, hr: low[hr[0]:hr[1]][m[hr[0]:hr[1]]]
    pz = d / 'pixel-palette.npz'
    if walk or not pz.exists():
        bl, br = pal(np.concatenate([body(*f[:3]) for fl in out.values() for f in fl]), nb); hl, hrgb = pal(np.concatenate([head(*f[:3]) for fl in out.values() for f in fl]), nh)
        if walk: np.savez(pz, bl=bl, br=br, hl=hl, hrgb=hrgb)
    else: P_ = np.load(pz); bl, br, hl, hrgb = P_['bl'], P_['br'], P_['hl'], P_['hrgb']; print('  the walk\'s palette')
    res = {}
    for x, fl in out.items():
        res[x] = []
        for low, m, hr, cs, (px0, py0), a in fl:
            ix = PK.clean(PK.snap(low, bl, br), m); rgb_ = br[ix]
            if hr[1] > hr[0]: rgb_[hr[0]:hr[1]] = hrgb[PK.snap(low[hr[0]:hr[1]], hl, hrgb)]
            c = np.zeros(cs + (4,), np.float32); put(c, np.dstack([rgb_, np.ones(m.shape)]), m, px0, py0)
            res[x].append((Image.fromarray((c * 255).round().astype(np.uint8)), a, 1.0))
    print(f'  {len(bl) + len(hl)} colours in all the frames ({len(hl)} of them the heads\')')
    return res | {'_scale': info['q'] * ref}


LEG_HEM = 0.58          # legs_to_height: from the figure's top (ears and all) down this share it is moved whole; under it, it is stretched
LEG_SHORT = 0.024       # a frame this share of the facing's height short has its legs stretched (~10 px of 420)
LEG_FLOAT = 0.06        # a frame whose soles are this share above the facing's usual ground is put down on it (~25 px of 420)


def legs_to_height(s, L):
    """WALK FRAMES DRAWN SHORT-LEGGED (the user: "why do the legs suddenly get short walking sideways" - "the diagonal left has long legs, the right
    short"): the image model drew a frame or two of a facing - mostly its first - 5-9 % shorter, the head as big, only the legs short, and sometimes
    off the ground (two of a Santa girl's east frames 45 px up: she floated as she walked). Each frame against the median height of its facing and
    its mirror facing: one LEG_SHORT shorter has its legs - under LEG_HEM of it, the skirt's hem - stretched back to it, the head and body as drawn;
    one whose soles are LEG_FLOAT above the facing's usual ground is put down on it first. `L`: {facing: [(figure cut to its box, anchor x, y)]}, changed in place"""
    pair = dict(CP.PAIR) if s['above'] else {}; said = []
    def rows(c):          # (the figure's own top and soles: a faint speck far off - alpha under 40 - is not its height)
        ys = np.nonzero((np.asarray(c)[..., 3] > 40).any(1))[0]; return (int(ys[0]), int(ys[-1])) if len(ys) else (0, c.height - 1)
    R = {x: [rows(c) for c, _, _ in fl] for x, fl in L.items()}
    for x, fl in L.items():
        hs = [b - t for t, b in R[x]]; pool = float(np.median(hs + [b - t for t, b in R.get(pair.get(x), [])]))
        lows = [b - ay for (_, b), (_, _, ay) in zip(R[x], fl)]; ground = float(np.median(lows)); log = []
        for i, ((c, ax, ay), (t, b)) in enumerate(zip(fl, R[x])):
            h = b - t; low = b - ay; g = ground if low < ground - LEG_FLOAT * pool else low; T = max(h, pool)
            if T - h < LEG_SHORT * pool and g == low: continue
            T = int(round(T)); hem = t + LEG_HEM * h; b2 = t + T; H2 = c.height + (T - h)
            a = np.asarray(c).astype(float); pre = a.copy(); pre[..., :3] *= pre[..., 3:4] / 255; y = np.arange(H2, dtype=float)
            src = np.where(y < hem, y, np.where(y <= b2, hem + (y - hem) * (b - hem) / max(1.0, b2 - hem), b + (y - b2)))
            yy, xx = np.meshgrid(src, np.arange(c.width, dtype=float), indexing='ij')
            out = np.stack([ndimage.map_coordinates(pre[..., k], [yy, xx], order=1, mode='constant') for k in range(4)], -1)
            al = out[..., 3:4]; out[..., :3] = np.where(al > 0, out[..., :3] * 255 / np.maximum(al, 1e-6), 0)
            fl[i] = (Image.fromarray(out.clip(0, 255).astype(np.uint8)), ax, b2 - g)
            log.append(f'{i + 1}: {h}->{T} px' + (f', put down {round(g - low)} px' if g != low else ''))
        if log: said.append(f'{x} ({"; ".join(log)})')
    if said: print('  legs drawn short or off the ground, stretched to the facing\'s height under the hem: ' + ', '.join(said))


def assemble(s, d, info, fr):
    """the cut frames of every facing on ONE cell size, the ground under the figure at one point of it ("anchor"): out/walk-<facing>.png (the side view's pixel art:
    out/walk.png), a facing flipped from its pair where the spec says "mirror"; the frame the walk stands still in, out/pause-<facing>.png (stand.png); each
    facing's step - how far ONE whole step carries it on the picture, across and down - in out/creature.json"""
    n = s['frames']; scale = fr.pop('_scale'); R_ = fr.pop('_ratio', None); L = {}
    # (what an action or the seated views drawn from above are sized by: game px a px of the mannequin's renders, and how much bigger than the bald
    #  mannequin the walk is drawn - its hair, its clothes)
    if R_ and s['above'] and not s['pixel']: note(d, 'mannequin', {'scale': round(float(scale), 6), 'ratio': round(float(R_), 4)})
    for x, fl in fr.items():
        L[x] = []
        for img, (ax, ay), t in fl:
            if t != 1.0: img = img.resize((max(1, round(img.width * t)), max(1, round(img.height * t))), Image.LANCZOS); ax, ay = ax * t, ay * t
            b = img.getbbox(); L[x].append((img.crop(b), ax - b[0], ay - b[1]))
    if s['person']: legs_to_height(s, L)
    half = max(max(ax, c.width - ax) for v in L.values() for c, ax, _ in v); up = max(ay for v in L.values() for _, _, ay in v)
    dn = max(c.height - ay for v in L.values() for c, _, ay in v); cw, ch = int(np.ceil(2 * half)) + 4, int(np.ceil(up + dn)) + 4; A = (cw / 2, up + 2)
    tag = (lambda x: f'-{x}') if s['above'] else (lambda x: '')
    for x in s['dirs']:
        src = x if x in L else CP.PAIR.get(x) if x in s['mirrored'] and CP.PAIR.get(x) in L else None
        if src is None: continue
        strip = Image.new('RGBA', (cw * n, ch), (0, 0, 0, 0)); fl = []
        for i, (c, ax, ay) in enumerate(L[src]):
            if src != x: c = c.transpose(Image.FLIP_LEFT_RIGHT); ax = c.width - ax
            fl.append((c, ax, ay)); strip.alpha_composite(c, (i * cw + round(A[0] - ax), round(A[1] - ay)))
        strip.save(d / f'out/walk{tag(x)}.png', optimize=True); st = [round(float(v * scale), 1) for v in step_vec(s, info["step_render"], x)]
        rs = [round(float((info['k'] if not s['pixel'] and 'k' in info else scale) * t_), 6) for _, _, t_ in fr[src]]          # (strip px a render px, frame by frame)
        note(d, f'walk{tag(x)}', {'cell': [cw, ch], 'n': n, 'align': 'anchor', 'anchor': [round(A[0], 1), round(A[1], 1)], 'step': st if s['above'] else st[0], 'overlap': OVER.get(src, []),
                                 **({'flipped_from': src} if src != x else {}), **({'pixel': s['pixel']} if s['pixel'] else {}), 'render_scale': rs})
        import bodyedit as BE          # (the changes made by hand - bodyedit.py, headedit.py's heads - laid on the new cut again, as on every other move)
        if BE.apply_edits(d, f'walk{tag(x)}'): print(f'  walk{tag(x)}: the changes made by hand (out/walk{tag(x)}-edits.json) laid on it again - out/walk{tag(x)}-cut.png is the cut without them')
        c, ax, ay = fl[info['stand']]; one = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); one.alpha_composite(c, (round(A[0] - ax), round(A[1] - ay)))
        # (seen from above: out/pause-<facing>.png - the walk paused, a foot up; it was stand-<facing>.png, and an action named "stand" - the
        #  standing still drawn, which game_json makes the idle from - wrote its strips under that same name)
        pz = f'pause-{x}' if s['above'] else 'stand'
        one.save(d / f'out/{pz}.png', optimize=True); note(d, pz, {'size': [cw, ch], 'align': 'anchor', 'anchor': [round(A[0], 1), round(A[1], 1)],
                                                                                        'render_scale': rs[info['stand']], 'from_frame': info['stand']})
        print(f'cut: {d / f"out/walk{tag(x)}.png"}  cell {cw}x{ch}, {n} frames, one whole step carries it {st} px' + (f' (flipped from {src})' if src != x else ''))


def preview_grid(s, d):
    """out/preview.gif: every facing walking at its own step over dotted ground (does a foot slide?) - pixel art shown 3 times its size, square for square"""
    j = json.loads((d / 'out/creature.json').read_text()); tag = (lambda x: f'walk-{x}') if s['above'] else (lambda x: 'walk')
    ws = [x for x in s['dirs'] if tag(x) in j and (d / f'out/{tag(x)}.png').exists()]
    if not ws: sys.exit('preview: no walk cut yet - `walk` or `cut` first')
    m0 = j[tag(ws[0])]; cw, ch = m0['cell']; n = m0['n']
    st = {x: (lambda v: v if isinstance(v, list) else [v, 0])(j[tag(x)]['step']) for x in ws}
    z = 3 if s['pixel'] else min(1.0, 1600 / (min(4, len(ws)) * (cw + 3.2 * max(abs(v[0]) for v in st.values())) + 80))     # (a painted set: 4 tiles in 1600 px)
    TW = round((cw + 3.2 * max(abs(v[0]) for v in st.values())) * z) + 20; TH = round((ch + 3.2 * max(abs(v[1]) for v in st.values())) * z) + 20
    cols = min(4, len(ws)); rows = -(-len(ws) // cols); frames = []
    strips = {x: Image.open(d / f'out/{tag(x)}.png').convert('RGBA') for x in ws}
    cell = lambda x, k: (lambda c: c if z == 1 else c.resize((round(cw * z), round(ch * z)), Image.NEAREST if s['pixel'] else Image.LANCZOS))(strips[x].crop((k * cw, 0, (k + 1) * cw, ch)))
    sin = np.sin(np.radians(s['pitch'])) if s['above'] else 0
    for i in range(3 * n):
        f = Image.new('RGBA', (TW * cols, TH * rows), (126, 140, 150, 255))
        for t, x in enumerate(ws):
            ox, oy = t % cols * TW, t // cols * TH; gxs, gys = max(4, round(28 * z)), max(1, round(28 * z * sin)) if sin else 0
            if gys:
                for yy in range(oy + 6, oy + TH - 6, gys):
                    for xx in range(ox + 6 + (yy // gys % 2) * gxs // 2, ox + TW - 6, gxs): f.paste((96, 108, 118, 255), (xx, yy, xx + 3, yy + 2))
            else:
                gy_ = oy + TH - 10; f.paste((70, 80, 90, 255), (ox, gy_, ox + TW, gy_ + 2))
                for xx in range(ox, ox + TW, gxs): f.paste((96, 108, 118, 255), (xx, gy_ + 2, xx + 3, gy_ + 10))
            ax, ay = j[tag(x)]['anchor']; vx, vy = st[x]; k_ = i / n - 1.5                      # (it walks 3 steps, from 1.5 before the tile's middle to 1.5 past it)
            px = ox + (TW - cw * z) / 2 + k_ * vx * z; py = oy + (TH - ch * z) / 2 + k_ * vy * z
            if not gys: py = oy + TH - 10 - ay * z
            f.alpha_composite(cell(x, i % n), (round(px), round(py)))
        frames.append(f.convert('RGB'))
    pal = frames[0].quantize(255, method=Image.MEDIANCUT, dither=Image.NONE); q = [f.quantize(palette=pal, dither=Image.NONE) for f in frames]
    q[0].save(d / 'out/preview.gif', save_all=True, append_images=q[1:], duration=110, loop=0); print(f'preview: {d / "out/preview.gif"}  ({", ".join(ws)})')


# ---- an action on the mannequin ("actions": a Mixamo clip) ----------------------------------------------------------------------------
# (the user, after the rain girl's downward cut was drawn on the child mannequin: "put it in") Drawn as the walk is, on the mannequin's poses: the
# guide its N moments at ONE scale and in their own places (a cut moves the body about: no frame is stood on its own lowest point), the drawing cut
# by the guide's cells, a person's frame moved across to put its head over the mannequin's. What a flat guide cannot say is said frame by frame from
# the renders: how much of the held thing the body hides, and that the other hand holds nothing (the image model drew the girl taking the umbrella's
# tip where her left hand lay over it in the picture - charpipe.py turns a stick over the other hand where the two meet on the screen).
def action_frames(d, name, n):
    return [Image.open(d / f'mannequin/render/{name}-east-{k}.png').convert('RGBA') for k in range(n)]


def lay_out_action(s, d, name):
    a_ = s['actions'][name]; n = a_['frames']; SH = split_sheets(n, a_.get('per_sheet', s['per_sheet']))
    fr = action_frames(d, name, n); bb = [f.getbbox() for f in fr]; x0, y0 = min(b[0] for b in bb), min(b[1] for b in bb); x1, y1 = max(b[2] for b in bb), max(b[3] for b in bb)
    _, _, cw, ch = cells(len(SH[0]))[0]; k = min((cw - 40) / (x1 - x0), (ch - 60) / (y1 - y0)); gy = ch - 30
    for gi, idx in enumerate(SH):          # (12 or 16 frames: the even ones and those between them, on two sheets at one scale)
        g = Image.new('RGB', SHEET, 'white')
        for j, (cx, cy, _, _) in zip(idx, cells(len(idx))):
            c = fr[j].crop((x0, y0, x1, y1)); c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS); g.paste(c, (cx + (cw - c.width) // 2, cy + gy - c.height), c)
        g.save(sheet_file(d, name, 'guide', gi))
    if len(SH) == 1: sheet_file(d, name, 'guide', 1).unlink(missing_ok=True)
    rel = (json.loads((d / 'mannequin/render/render.json').read_text()).get('held_rel') or {}).get(f'{name}-east') or []
    (d / f'{name}-guide.json').write_text(json.dumps({'n': n, 'per': len(SH[0]), 'sheets': SH, 'k': k, 'crop': [x0, y0, x1, y1], 'ground': gy, 'sword': (s['sword'] or {}).get('size'), 'rel': rel}))
    print(f'mannequin: action "{name}" - {d / f"{name}-guide.png"}: {n} moments. LOOK at it, then `action {name}`')


def frame_label(info, k, cell=None):
    """how the prompt names frame k: its row and column on the sheet - or, for a sheet of pixel art (`cell`: k -> its place on THIS sheet, or None when on another), its cell"""
    if cell:
        j = cell(k)
        if j is None: return None
        if 'px' in info: return f'CELL {j} from the left'
        c_ = GRID[info.get('per', info['n'])][0]; return f'FRAME {j} (row {(j - 1) // c_ + 1}, column {(j - 1) % c_ + 1})'          # (a painted sheet of a two-sheet move)
    return f'FRAME {k + 1} (row {k // GRID[info["n"]][0] + 1}, column {k % GRID[info["n"]][0] + 1})'


def action_words(s, d, name, info, cell=None):
    """frame by frame, from the renders: how much of the held thing the body hides, and the other hand away from it"""
    if not s['sword']: return ''
    oh = 'LEFT' if s['sword']['hand'] == 'right' else 'RIGHT'; lines = []; rel = info.get('rel') or []
    f = d / 'mannequin/render/render.json'; hv = (json.loads(f.read_text()).get('head') or {}).get(f'{name}-east') or [] if f.exists() else []
    for k in range(info['n']):            # (every frame - the poses between two moves too, which have no `rel`: their stick went unsaid, and drawn
        c = rel[k] if k < len(rel) else None       # with her back to the viewer it went into her back - the user: "it is stabbing her back")
        hp = d / f'mannequin/render/{name}-east-{k}-held.png'
        if not hp.exists(): continue
        say = []
        al = np.asarray(Image.open(hp).convert('RGBA'))[..., 3] > 128
        x = np.asarray(Image.open(d / f'mannequin/render/{name}-east-{k}.png').convert('RGBA')).astype(int)
        hid = 1 - ((x[..., 0] > 150) & (x[..., 2] > 150) & (x[..., 1] < 110) & al).sum() / max(1, al.sum())
        back = k < len(hv) and hv[k] and (hv[k].get('chest') or 0) < -0.3
        if hid < 0.12: say.append('all of what is held shows - none of it hidden')
        elif hid > 0.3 and back:
            say.append(f'its BACK is to the viewer and what is held is on the FAR side of the body, away from the viewer - the body hides {round(hid * 100)} % of it where '
                       'it passes behind; the rest shows past the edge of the body - NOTHING of it goes into, onto or across the back')
        elif hid > 0.3: say.append(f'what is held goes BEHIND the body (on its far side from the viewer) - {round(hid * 100)} % of it hidden, only its end{"s" if hid < 0.8 else ""} showing past it')
        if c and len(c) > 4:             # which way it points from the fist, in the picture (she faces right: forward is to the right)
            q = ['FORWARD (to the right)', 'up and forward', 'straight UP', 'up and back', 'BACK (to the left)', 'down and back', 'straight DOWN', 'down and forward'][int(((c[4] + 22.5) % 360) // 45)]
            say.insert(0, f'it points {q} from the fist' + (' - the fist at its lower end, its point ABOVE the fist' if 22.5 <= c[4] <= 157.5 else ''))
        if c and c[2] > 0.08: say.append(f'the {oh} hand is well away from it and holds nothing')
        lb = frame_label(info, k, cell)
        if say and lb: lines.append(f'{lb}: ' + '; '.join(say) + '.')
    return (' What each frame shows, as the 3D render has it: ' + ' '.join(lines)) if lines else ''


def held_words(s, a_):
    h = a_.get('hold')
    if isinstance(h, dict) and h.get('kind') in ('pistol', 'watergun'):          # (a gun of its own in this move: drawn as the render shows it)
        side = (h.get('hand') or 'right').upper()
        return (f"In its {side} hand it holds a {'small handgun' if h['kind'] == 'pistol' else 'toy water pistol'}: draw it exactly where and how the render shows it - "
                "the same size, pointing the same way, its grip in the fist, its slide and barrel along the forearm's line; its shape and dark colours as the render has "
                f"them (no silencer, no scope, not longer). Where the other hand holds it too, both hands are on it as the render shows. " + (a_.get('hold_words') or ''))
    hd = a_.get('hold', True) if s['sword'] else False
    held = (f"In its {s['sword']['hand'].upper()} hand it holds a plain MAGENTA STICK: it marks where what the character holds is. In place of the stick draw what the character "
            "holds in that hand in image 2 - its own weapon (a sword, or whatever image 2 shows there), its shape and colours exactly as image 2 shows them - held as the stick is "
            "held: its grip in the fist where the mannequin's fist is, along the stick at the same angle, as long, its far end at the stick's far end, in every frame. ONLY the "
            f"{'RED' if s['sword']['hand'] == 'right' else 'BLUE'} hand holds it: where the other hand passes over or beside it, it does NOT hold it - that hand empty, open or "
            "loose, never on it. Nothing magenta in the drawing. ") if hd is True else \
           ("A plain MAGENTA STICK lies across its BACK: it marks where what the character carries is. In place of the stick draw what the character holds in image 2 - its own "
            "(a sword, an umbrella, whatever image 2 shows), its shape and colours as image 2 shows them - slung across the back exactly as the stick lies, as long, in every "
            "frame. BOTH hands hold nothing of it. Nothing magenta in the drawing. ") if hd == 'back' else ''
    return held


def faces_of(d, name, idx):
    """how much the mannequin's face looks at the camera in each of these frames of an action (1 straight at us; a side view's walk ~0.7), from its render"""
    try: h = json.loads((d / 'mannequin/render/render.json').read_text()).get('head') or {}
    except (OSError, ValueError): return None
    v = h.get(f'{name}-east') or next((x for k, x in h.items() if k.startswith(name + '-')), None)
    f = [v[i]['face'] for i in idx if v and i < len(v) and v[i]] if v else []
    return f if len(f) == len(idx) else None


def seen_words(a_, faces=None):
    fa = a_.get('face'); fd = {'away': 180.0, 'viewer': 0.0}.get(fa, fa) if fa is not None else None
    # NO "face" GIVEN: the side the mannequin is seen from, as its render has it - it said "faces RIGHT" of every action, and a wave rendered
    # straight at the viewer (and a turn toward us) came back drawn turned to the right again (the user: "why does she look sideways again?")
    if fa is None and faces:
        lo, hi = min(faces), max(faces)
        if lo >= 0.92: return "In every one it FACES THE VIEWER, straight on - its face and its front toward us (as the mannequin's eyes show). "
        if hi - lo >= 0.1:
            way = "from facing RIGHT, its body turned a little toward the viewer, round to FACING THE VIEWER" if faces[-1] > faces[0] else "from facing the viewer round to facing RIGHT"
            return (f"Over these moments it TURNS, {way}: each one faces exactly as its own mannequin faces - its face where that mannequin's eyes are, its "
                    "chest turned as that mannequin's chest is turned. ")
        if lo >= 0.8: return "In every one it is turned THREE-QUARTERS toward the viewer - its face and its front toward us, turned to the RIGHT (as the mannequin's eyes show). "
    seen = ("In every one it is seen from BEHIND - its BACK to the viewer: the back of its head, its back, the backs of its arms and legs; its RIGHT side on the right of the "
            "picture. ") if fa == 'away' else \
           ("In every one it FACES THE VIEWER, straight on - its face and its front toward us. " if fd is not None and abs(float(fd)) < 22.5 else
            "In every one it is turned THREE-QUARTERS toward the viewer - its face and its front toward us, turned to the RIGHT (as the mannequin's eyes show). "
            if fd is not None and abs(float(fd)) < 67.5 else "In every one it faces RIGHT, its body turned a little toward the viewer. ")
    return seen


WHO = {'man': 'man', 'woman': 'woman', 'boy': 'boy of about twelve', 'girl': 'girl of about twelve', 'child': 'child', 'toddler': 'toddler of about three',
       'muscular_man': 'heavily muscular man', 'muscular_woman': 'strong athletic woman', 'heavy_man': 'heavy stout man', 'heavy_woman': 'heavy plump woman',
       'old_man': 'old man, a little stooped', 'old_woman': 'old woman, a little stooped', 'tall_man': 'tall slender man', 'tall_woman': 'tall slender woman',
       'curvy_woman': 'curvy woman', 'idol_man': 'slim young man of an idol build', 'idol_woman': 'slim young woman of an idol build', 'dwarf': 'stocky dwarf', 'giant': 'huge brutish giant', 'chibi': 'chibi figure, a very big head on a small body'}


def legs_still(d, name):
    """do the legs stay put all through this action? - the mannequin's renders: its yellow and green legs in every frame against the first
    (0.95 of them over each other, or more). Then its clothes and hair are drawn as they hang, not swinging (the user: "when the legs stand
    still the dress must not change, nor on another sheet")"""
    fs = sorted((d / 'mannequin/render').glob(f'{name}-east-[0-9]*.png'), key=lambda f: int(f.stem.rsplit('-', 1)[1]) if f.stem.rsplit('-', 1)[1].isdigit() else -1)
    fs = [f for f in fs if f.stem.rsplit('-', 1)[1].isdigit()]
    if len(fs) < 2: return False
    def legs(f):
        a = np.asarray(Image.open(f).convert('RGBA')).astype(int); al = a[..., 3] > 128; r, g, b = a[..., 0], a[..., 1], a[..., 2]
        return al & (((r > 180) & (g > 150) & (b < 120)) | ((g > r + 40) & (g > b + 10)))
    m0 = legs(fs[0])
    return all((m0 & m).sum() / max(1, (m0 | m).sum()) >= 0.95 for m in map(legs, fs[1:]))


STILL_CLOTH = ("Its legs and hips do NOT move in this move: its clothes and its hair hang EXACTLY THE SAME in every one - the same skirt, the same folds, "
               "hem, flare and length, the same hair falling the same way; nothing sways or swings. Only what the mannequin moves (an arm, the head) moves. ")


def action_prompt(s, d, name, info, idx=None):
    idx = idx if idx is not None else list(range(info['n'])); n = len(idx); c_, r_ = GRID[n]; a_ = s['actions'][name]; who = WHO[s['mannequin']]; held = held_words(s, a_); seen = seen_words(a_, faces_of(d, name, idx))
    cell = (lambda k: idx.index(k) + 1 if k in idx else None) if n != info['n'] else None          # (a sheet of a two-sheet move: its own frames, named by their place on it)
    fw = ' '.join(f'FRAME {idx.index(int(k) - 1) + 1} (row {idx.index(int(k) - 1) // c_ + 1}, column {idx.index(int(k) - 1) % c_ + 1}): {w}'
                  for k, w in sorted((a_.get('frame_words') or {}).items(), key=lambda x: int(x[0])) if int(k) - 1 in idx)
    return (f"Image 1 is a POSE SHEET: a plain bald MANNEQUIN of a {who} shown {n} times, in {r_} row{'s' if r_ > 1 else ''} of {c_} - {n} moments of one move: {a_['words']} - "
            f"read left to right{', top row first' if r_ > 1 else ''}" + (f", the last {c_ * r_ - n} place{'s' if c_ * r_ - n > 1 else ''} left EMPTY - leave it white" if c_ * r_ > n else '') + ". It has no hair and no clothes - it shows only the pose; " + EYES + ". " + seen +
            "Its RIGHT arm is RED and its RIGHT leg YELLOW, its LEFT arm is BLUE and its LEFT leg GREEN; the rest of it is grey. " + held +
            f"Image 2 is a character of a side-scrolling game. Draw it {n} times - one in place of each mannequin, at that mannequin's place and size on the sheet, in exactly that "
            "mannequin's pose: each arm and each leg where the mannequin's limb of the same colour is and bent as it is bent, each foot where its foot is, the head, the shoulders "
            "and the hips where the mannequin's are, the head turned as the mannequin's head is turned. The body under the clothes IS the mannequin's. On it, the character of "
            "image 2 with its own head and face, hair, clothes and everything it wears" + ('. ' + STILL_CLOTH if legs_still(d, name) else '; hair and loose cloth swing with the move. ') +
            f"It is the same character in all {n}: the same face, hair, clothes and colours, the same drawing style and line as image 2, the same size. NOTHING of the "
            f"mannequin shows: none of its {MARKS}, no bald head, no bare body (its black dots become the character's own eyes, as image 2 has them). Each one whole, none "
            "touching another or the sheet's edge. Plain pure white background: no ground, no shadow, no lines, no numbers, no text." + action_words(s, d, name, info, cell) +
            facing_words(s, d, name, info, cell) + (' ' + fw if fw else ''))


def facing_words(s, d, name, info, cell=None):
    """frame by frame, from the 3D pose (render.json "head": the head and the chest against the camera, 1 toward it, -1 away): where it turns its
    BACK to the viewer, or bows its head far forward. Seen from the side the figure only half shows it: the rain girl's recovery from a spinning
    cut, her back to the viewer in the 3D, came back drawn facing up and leaning back (the user). Not for an action seen from behind ("face")"""
    a_ = s['actions'][name]
    if not s['person'] or a_.get('face'): return ''
    f = d / 'mannequin/render/render.json'; hv = (json.loads(f.read_text()).get('head') or {}).get(f'{name}-east') if f.exists() else None
    out = []
    for k, v in enumerate((hv or [])[:info['n']]):
        if not v or v.get('chest') is None: continue
        body = ('its BACK toward the viewer - the back of the clothes' if v['chest'] < -0.3 else
                'the FRONT of the body toward the viewer' if v['chest'] > 0.3 else 'the body side on')
        if v['up'] < -0.55 and v['face'] > -0.5:
            w = f'the head BOWED far forward, {body}: the TOP of the head toward the viewer, the face hidden under the hair - NOT the back of the head'
        elif v['face'] < -0.3: w = f'turned AWAY, {body}: the BACK of the head and the hair only - NO face, no eyes (at most the line of a cheek)'
        elif v['chest'] < -0.3: w = f'{body}, the head turned back over the shoulder'
        else: continue
        lb = frame_label(info, k, cell)
        if lb: out.append(f'{lb}: {w}.')
    return (' Which way it is turned, as the 3D pose has it: ' + ' '.join(out)) if out else ''


def lay_out_action_pixel(s, d, name):
    """FREE: an action's renders reduced to sprite pixels as the walk's are (the same size: the standing figure `pixel` px), laid out a few frames a sheet ->
    <name>-guide-east-<sheet>.png, <name>-guide.json"""
    n = s['actions'][name]['frames']; fr = {'east': action_frames(d, name, n)}; W, H = fr['east'][0].size; ax, ay = anchor_of(d, (W, H)); bb = [f.getbbox() for f in fr['east']]
    half = max(max(ax - b[0], b[2] - ax) for b in bb); up = max(ay - b[1] for b in bb); dn = max(0.0, max(b[3] - ay for b in bb))
    for old in d.glob(f'{name}-guide-east-*.png'): old.unlink()
    px = pixel_guides(s, d, fr, (ax, ay), half, up, dn, name)
    rel = (json.loads((d / 'mannequin/render/render.json').read_text()).get('held_rel') or {}).get(f'{name}-east') or []
    (d / f'{name}-guide.json').write_text(json.dumps({'n': n, 'pixel': s['pixel'], **px, 'sword': (s['sword'] or {}).get('size'), 'rel': rel}))
    print(f'mannequin: action "{name}" - {d}/{name}-guide-east-*.png: {n} moments as pixel art. LOOK at them, then `action {name}`')


def pixel_action_prompt(s, d, name, info, g):
    """a sheet of an action as pixel art: the walk's pixel rules, the action's own words (what is held, which way it is seen, frame by frame - each frame named by its cell)"""
    a_ = s['actions'][name]; L = info['px']['east']; per = L['per']; n = info['n']; idx = px_idx(L, n, g); Z = L['Z']
    cell = lambda k: idx.index(k) + 1 if k in idx else None
    fw = ' '.join(f'CELL {cell(int(k) - 1)} from the left: {w}' for k, w in sorted((a_.get('frame_words') or {}).items(), key=lambda x: int(x[0])) if cell(int(k) - 1))
    return (f"Image 1 is a SHEET of {len(idx)} frames of one move - {a_['words']} - side by side, read left to right: a plain bald MANNEQUIN of a {WHO[s['mannequin']]}, "
            f"seen from the side, already reduced to LOW-RESOLUTION PIXELS - every square of {Z}x{Z} px in the picture is ONE sprite pixel, on a grid that starts at the "
            f"picture's top-left corner; the figure is about {s['pixel']} sprite pixels tall standing. It has no hair and no clothes ({EYES}) - it shows only the pose and "
            f"the view. {seen_words(a_, faces_of(d, name, idx))}Its {LIMBS_P}; the rest of it is grey. " + held_words(s, a_) + "\n"
            f"Redraw EVERY cell as FINISHED PIXEL ART of the character of image 2, ON THE SAME GRID: every sprite pixel one flat {Z}x{Z} square of a single colour, its edges "
            "exactly on the grid - no anti-aliasing, no blur, no gradients, no dithering, no half-pixels, no detail smaller than one square. Decide every pixel as a pixel "
            "artist would: a dark outline one sprite pixel wide around the whole figure; one-pixel darker lines INSIDE the figure wherever one part passes in front of "
            "another; each area in two or three flat tones (light, base, shadow) in clean large clusters; a face that reads at this size; about 16 colours in all, the SAME "
            "colours in every cell" + (f" ({s['pixel_words']})" if s.get('pixel_words') else '') + ".\n"
            "Keep the sheet exactly as it is: the same cells, each figure at exactly the same position, size and pose - the same pixels covered: each arm and each leg where "
            "the mannequin's limb of the same colour is and bent as it is bent, each foot where its foot is, the head turned as its head is. The body under the clothes IS the "
            "mannequin's; hair and loose cloth swing with the move. The same character in every cell. NOTHING of the mannequin shows: none of its "
            f"{MARKS}, no bald head. Nothing between the cells, no borders, no numbers.\n"
            + ("Image 2 is the character ALREADY DRAWN AS PIXEL ART, on this same grid and at this same size: draw it EXACTLY so in every cell - the same outline, the same "
               "colours and shading, the same face, hair and clothes; only its pose is not to be copied (it stands still there; here it moves as image 1).\n" if s.get('pixel_ref') else
               "Image 2 is the character as a finished illustration: the face, the hair, the outfit and the colours to match - NOT its drawing style, NOT its pose and NOT its view.\n")
            + ("Image 3 is the FIRST frames of this same move, already drawn as pixel art: continue it exactly - the same character, the same colours, outline and shading, "
               "the same size of square - but in the poses of THIS sheet's cells (image 1).\n" if g else '')
            + f"The character: {s['what']} Plain pure white background, no shadow on the ground, no text." + action_words(s, d, name, info, cell)
            + facing_words(s, d, name, info, cell) + (' ' + fw if fw else ''))


def action_pixel(s, d, root, args, name):
    """PAID (~$0.07 a sheet): an action drawn as pixel art, sheet by sheet, as the pixel design (or the design) -> out/<name>.png"""
    gj = d / f'{name}-guide.json'
    if not gj.exists() or not json.loads(gj.read_text()).get('px'): sys.exit(f'action: `mannequin` first - it lays out {name}-guide-east-*.png as pixel art')
    info = json.loads(gj.read_text()); L = info['px']['east']; ds = d / 'design.png'; px_action_current(s, name, info)
    ref = pixel_ref(s, d, L['Z'])
    if ref: ds = ref; s['pixel_ref'] = True
    if not ds.exists(): sys.exit('action: `design` first')
    if info.get('sword') != (s['sword'] or {}).get('size'): sys.exit(f'action: {name}\'s guides are of the mannequin with sword {info.get("sword")}: run `mannequin` again (free)')
    jobs = [g for g in range(L['sheets']) if args.again or not px_drawn(d, name, 'east', g).exists()]
    if not jobs: cut_action_pixel(s, d, name); return game_json(s, d)
    if not CP.gate(args, f'action {name}: {len(jobs)} OpenAI picture{"s" if len(jobs) > 1 else ""}, about ${0.07 * len(jobs):.2f} (pixel art, drawn as {ds.name})'): return
    spent = 0.0
    for g in jobs:
        out = px_drawn(d, name, 'east', g); P = pixel_action_prompt(s, d, name, info, g); out.with_name(out.stem.replace('drawn', 'prompt') + '.txt').write_text(P)
        c = draw(f'action {name}', P, [px_guide(d, name, 'east', g), ds] + ([px_drawn(d, name, 'east', 0)] if g else []), out, f'{SHEET[0]}x{SHEET[1]}'); spent += c
        print(f'action: {out}  ${c:.2f}')
    print(f'action: ${spent:.2f} spent'); cut_action_pixel(s, d, name); game_json(s, d)


def px_action_current(s, name, info):
    """an action's pixel guides laid out for this spec - its \"pixel\" and its frames - or stop: drawn on a 96 guide and cut on 112 masks, an action came
    out ~17 % too big against the walk, unsaid (a review, 2026-11-29)"""
    if info.get('pixel') != s['pixel'] or info.get('n') != s['actions'][name]['frames']:
        sys.exit(f'action: {name}\'s guides were laid out for "pixel": {info.get("pixel")}, {info.get("n")} frames - the spec says {s["pixel"]}, '
                 f'{s["actions"][name]["frames"]}: run `mannequin` again (free), then `action {name} --again`')


def cut_action_pixel(s, d, name):
    """FREE: an action's pixel sheets read back (cut_pixel, at the walk's size and in its palette) -> out/<name>.png, its anchor the ground under the figure as the walk's"""
    info = json.loads((d / f'{name}-guide.json').read_text()); a_ = s['actions'][name]; px_action_current(s, name, info)
    if not all(px_drawn(d, name, 'east', g).exists() for g in range(info['px']['east']['sheets'])): return print(f'cut: action "{name}" not all drawn - `action {name}`')
    fr = cut_pixel(s, d, info, ['east'], name); fr.pop('_scale')
    L_ = []
    for img, (ax, ay), _ in fr['east']: b = img.getbbox(); L_.append((img.crop(b), ax - b[0], ay - b[1]))
    half = max(max(ax, c.width - ax) for c, ax, _ in L_); up = max(ay for _, _, ay in L_); dn = max(c.height - ay for c, _, ay in L_)
    cw, ch = int(np.ceil(2 * half)) + 4, int(np.ceil(up + dn)) + 4; A = (cw / 2, up + 2); strip = Image.new('RGBA', (cw * len(L_), ch), (0, 0, 0, 0))
    for i, (c, ax, ay) in enumerate(L_): strip.alpha_composite(c, (i * cw + round(A[0] - ax), round(A[1] - ay)))
    strip.save(d / f'out/{name}.png', optimize=True)
    note(d, name, {'cell': [cw, ch], 'n': len(L_), 'align': 'anchor', 'anchor': [round(A[0], 1), round(A[1], 1)], 'fps': a_['fps'], 'loop': a_['loop'], 'overlap': OVER.get(name, []), 'pixel': s['pixel']})
    print(f'cut: {d / f"out/{name}.png"}  cell {cw}x{ch}, {len(L_)} frames (pixel art)')


def action(s, d, root, args, name):
    """PAID (~$0.06): the spec's action `name` drawn on the mannequin's poses -> out/<name>.png"""
    if name not in s['actions']: sys.exit(f'action: "{name}" is not in the spec\'s "actions" ({", ".join(s["actions"]) or "none"})')
    if s['above']: return action_above(s, d, root, args, name)
    if s['pixel']: return action_pixel(s, d, root, args, name)
    gj, ds = d / f'{name}-guide.json', d / 'design.png'
    if not gj.exists(): sys.exit(f'action: `mannequin` first - it renders "{name}" on the mannequin and lays out {name}-guide.png')
    if not ds.exists(): sys.exit('action: `design` first')
    info = json.loads(gj.read_text())
    if info.get('sword') != (s['sword'] or {}).get('size'): sys.exit(f'action: {name}-guide.png is of the mannequin with sword {info.get("sword")}: run `mannequin` again (free)')
    SH = info.get('sheets') or split_sheets(info['n']); jobs = [g_ for g_ in range(len(SH)) if args.again or not sheet_file(d, name, 'drawn', g_).exists()]
    if not jobs: cut_action(s, d, name); game_json(s, d); return print(f'action: {name} is drawn (--again to draw it anew); cut')
    bf = before_frame(s, d, name)          # (the move before it, drawn: given with every sheet, the face carried on - ~$0.02 more a picture)
    cost = sum(0.02 + 0.02 * (2 + (g_ > 0) + (bf is not None)) for g_ in jobs)          # (~$0.02 a picture given, as OpenAI has charged)
    if not CP.gate(args, f'action {name}: {len(jobs)} OpenAI picture{"s" if len(jobs) > 1 else ""}, about ${cost:.2f}' + (f' (with {bf.name}: the move before it, as drawn)' if bf else '')): return
    for g_ in jobs:
        out = sheet_file(d, name, 'drawn', g_); P = action_prompt(s, d, name, info, SH[g_]) + (BETWEEN_SHEET if g_ else '') + (before_words(4 if g_ else 3) if bf else '')
        if g_ and legs_still(d, name): P += ' The legs stand still all through this move: the clothes and the hair EXACTLY as image 3 has them - the same skirt, folds and hem, the same hair.'
        (d / (f'{name}-prompt.txt' if not g_ else f'{name}-prompt-{chr(ord("a") + g_)}.txt')).write_text(P)
        c = draw(f'action {name}', P, [sheet_file(d, name, 'guide', g_), ds] + ([sheet_file(d, name, 'drawn', 0)] if g_ else []) + ([bf] if bf else []), out, f'{SHEET[0]}x{SHEET[1]}')
        print(f'action: {out}  ${c:.2f}')
    cut_action(s, d, name); game_json(s, d)


def cut_action(s, d, name):
    """the drawn action cut by the guide's cells, every frame in its place (the guide's one crop), a person's head over the mannequin's; scaled as the walk
    is - the mannequin made as many game px tall as in the walk's strip (each picture's figures are drawn at a size of their own: measured against the
    mannequin in it, sheet by sheet) -> out/<name>.png, its "anchor" the ground under the mannequin"""
    info = json.loads((d / f'{name}-guide.json').read_text()); n = info['n']; SH = info.get('sheets') or split_sheets(n); P = HEAD_MAX
    fr, ov, mv, rs, hc = [None] * n, [None] * n, [None] * n, [None] * n, [None] * n; arms = [None] * n
    # STANDING STILL, THE FEET STAY PUT (the user): a move whose legs do not move puts each frame's FEET over the mannequin's, not its head - put by
    # the head, the hello's feet crept 4 px and the wave's stood 10 px off them
    # ("body_fix": false - the cut as it was before any of the body's fixes, the proportions set by hand with bodyedit.py; "feet" - only the feet of a
    #  move whose legs stand still: on the ground and kept in their place; a stop's and a turn's left as drawn)
    bf = s.get('body_fix', True); fix = bf is True; feet = bf in (True, 'feet')
    still_feet = bool(s['person'] and feet and legs_still(d, name)); dys = [0] * n
    for gi, idx in enumerate(SH):          # (two sheets: the even frames and those between them, back into one move)
      src = sheet_file(d, name, 'drawn', gi)
      if not src.exists(): sys.exit(f'cut: {src.name} is not drawn - `action {name}` (PAID) draws it')
      im = Image.open(src).convert('RGB'); im = im if im.size == SHEET else im.resize(SHEET, Image.LANCZOS); guide = Image.open(sheet_file(d, name, 'guide', gi)).convert('RGB')
      for i, (cx, cy, cw, ch) in enumerate(cells(len(idx))):
        j = idx[i]; c, m = figure_in_cell(src, im, (cx, cy, cw, ch), i, len(idx), f'`action {name} --again`'); gm = np.asarray(guide.crop((cx, cy, cx + cw, cy + ch))).min(2) < 245
        dx = head_dx(gm, m, P) if not still_feet else feet_dx(gm, m, P); mv[j] = dx; w = Image.new('RGBA', (cw + 2 * P, ch), (0, 0, 0, 0))
        # THE FEET ON THE MANNEQUIN'S (as the walk's are): the drawing's lowest point down - or up - to the mannequin's in the cell, at most 4 % of its
        # height (a hello drawn 3-4 px off the ground stood up off it after the turn, which stood on it: the user saw her shrink)
        gy_, my_ = np.nonzero(gm.any(1))[0], np.nonzero(m.any(1))[0]; dy = int(np.clip(gy_.max() - my_.max(), -0.04 * np.ptp(gy_), 0.04 * np.ptp(gy_))) if (fix or still_feet) and len(gy_) and len(my_) else 0
        w.paste(cut_out(c, m), (P + dx, dy)); fr[j] = w; dys[j] = dy
        gq = np.asarray(guide.crop((cx, cy, cx + cw, cy + ch))).astype(int); am = Image.new('L', (cw + 2 * P, ch), 0)          # (its arms - red and blue - where the mannequin has them)
        am.paste(Image.fromarray((((gq[..., 0] > gq[..., 1] + 60) & (gq[..., 0] > gq[..., 2] + 60)) | ((gq[..., 2] > gq[..., 0] + 60) & (gq[..., 2] > gq[..., 1] + 25))).astype(np.uint8) * 255), (P, 0)); arms[j] = am
        m2 = np.asarray(w)[:, P:P + cw, 3] > 128; ov[j] = round(float((m2 & gm).sum() / max(1, (m2 | gm).sum())), 2)
        if s['sword'] and s['actions'][name].get('hold', True) is True: hc[j] = held_cover(np.asarray(guide.crop((cx, cy, cx + cw, cy + ch))), m2, max(2, round(0.012 * np.ptp(np.nonzero(gm.any(1))[0]))))
        # (its height against the mannequin's WITHOUT THE ARMS: a hand waved over the head is drawn higher or lower than the mannequin's - the 8-a-sheet
        #  wave's hands a little higher, and the whole wave came out 1 % short, 6 px under the hello beside it)
        if s['person'] and fix:
            ga = (((gq[..., 0] > gq[..., 1] + 60) & (gq[..., 0] > gq[..., 2] + 60)) | ((gq[..., 2] > gq[..., 0] + 60) & (gq[..., 2] > gq[..., 1] + 25)))
            ga = ndimage.binary_dilation(ga, iterations=max(2, round(0.05 * np.ptp(np.nonzero(gm.any(1))[0]))))
            # (and WITHOUT THE HELD THING: the mannequin's magenta stick and whatever is thin in the drawing - a long sword held up over the head was
            #  read as the figure drawn tall, the grander knight's ready stance cut 6 % small and her cut jumping bigger after it - the user)
            mg = ndimage.binary_dilation((gq[..., 0] > 150) & (gq[..., 2] > 150) & (gq[..., 1] < 110), iterations=2)
            wo = np.ones((max(3, round(0.035 * np.ptp(np.nonzero(gm.any(1))[0]))),) * 2)
            mb, gb = ndimage.binary_opening(m & ~ga, structure=wo), ndimage.binary_opening(gm & ~ga & ~mg, structure=wo)
            if mb.any() and gb.any(): rs[j] = np.ptp(np.nonzero(mb.any(1))[0]) / max(1, np.ptp(np.nonzero(gb.any(1))[0]))
            else: rs[j] = np.ptp(np.nonzero(m.any(1))[0]) / max(1, np.ptp(np.nonzero(gm.any(1))[0]))
        else: rs[j] = np.ptp(np.nonzero(m.any(1))[0]) / max(1, np.ptp(np.nonzero(gm.any(1))[0]))
    hc = [v for v in hc if v is not None]
    print(f'  {name}: heads moved {mv} px'); low_overlap(s, name, ov, f'`action {name} --again`')
    if hc: say_held(name, hc, f'`action {name} --again`')
    # the scale: game px per render px of the mannequin, from the walk (its strip's first frame `height` px, drawn ratio_w times the mannequin's height)
    wj = d / 'walk-guide.json'; wk = json.loads(wj.read_text()) if wj.exists() else {}
    gw = d / 'walk-guide.png'; wd = d / 'walk-drawn.png'
    if wk.get('advance') and gw.exists() and wd.exists():
        c0 = cells(len(split_sheets(s['frames'], s['per_sheet'])[0]))[0]          # (the walk's first frame: on its first sheet)
        g0 = np.asarray(Image.open(gw).convert('RGB').crop(c0[:2] + tuple(np.add(c0[:2], c0[2:])))).min(2) < 245
        d0 = key(Image.open(wd).convert('RGB').resize(SHEET).crop(c0[:2] + tuple(np.add(c0[:2], c0[2:]))))
        hm = np.ptp(np.nonzero(g0.any(1))[0]); hd = np.ptp(np.nonzero(d0.any(1))[0]); per_guide_px = s['height'] / hd          # (game px per px of the walk's sheet)
        kw = guide_frames(d, s['frames'], s['per_sheet'])[3]; G = per_guide_px * kw / info['k']                                                       # → per px of this guide
        G *= (hd / hm) / float(np.median(rs))                                                                                          # this sheet drawn at its own size
    else:          # no walk drawn: the mannequin standing (its idle render) made `height` px tall, as drawn on this sheet (ratio_a times the mannequin)
        ib = Image.open(d / 'mannequin/render/idle-east.png').getbbox(); G = s['height'] / ((ib[3] - ib[1]) * info['k'] * float(np.median(rs)))
    bx = [f.getbbox() for f in fr]; X0, Y0, X1, Y1 = min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx)
    # the anchor: the ground under the mannequin's root (the middle of its render, where charpipe.py keeps the hips), as the guide put it in the cell
    # (the middle of the cell was the middle of what the frames spread over - a sword swung back moved it: the cut stood a step behind the walk)
    x0, y0, x1, y1 = info['crop']; Wr = Image.open(d / f'mannequin/render/{name}-east-0.png').width; k = info['k']; cw = cells(len(SH[0]))[0][2]
    root = (cw - round((x1 - x0) * k)) // 2 + (Wr / 2 - x0) * k + P
    if not X0 <= root <= X1: X0, X1 = min(X0, int(root) - 1), max(X1, int(root) + 1)            # (the root outside every frame: the cell is widened to it)
    cs = [f.crop((X0, Y0, X1, Y1)) for f in fr]; cs = [c.resize((max(1, round(c.width * G)), max(1, round(c.height * G))), Image.LANCZOS) for c in cs]
    ams = [m_.crop((X0, Y0, X1, Y1)).resize(c.size, Image.NEAREST) for m_, c in zip(arms, cs)]
    HI = {'hk': None, 'fac': None, 'r': None, 'ay': None}          # (the steps below, for the hi-res copy to replay - `cut_hi`)
    # ROOM OVER THE HEAD - 8 % of the frame, for a person, whatever is fixed: a head made bigger, or a body made taller by hand (bodyedit.py), went
    # past the cell's top and was cut off (the user: "the wave's crown is cut")
    TOP = round(0.08 * max(c.height for c in cs)) if s['person'] else 0
    if TOP: cs = [_pad_top(c, TOP) for c in cs]
    if s['person'] and fix:
        # A PERSON'S HEADS TO ONE SIZE - over the move (as the walk's), then to the move next to it (`head_ref`); room left above for a head made bigger
        # (measured with the ARMS TAKEN OUT - a hand waved beside the head was taken for more head: the wave's heads read 9 % big against the turn's)
        grow = max(2, round(0.035 * max(c.height for c in cs)))
        def bare(c, m_):
            k_ = ndimage.binary_dilation(np.pad(np.asarray(m_) > 0, ((TOP, 0), (0, 0))), iterations=grow)
            a_ = np.array(c); a_[k_, 3] = 0
            # (and what is thin taken off - a blade held up by the head was measured as head, its tip as the head's top: the grander knight's
            #  head made 1.2 times as big and her sword bent - the user)
            w_ = max(3, round(0.035 * c.height)); keep = ndimage.binary_opening(a_[..., 3] > 128, structure=np.ones((w_, w_)))
            a_[~keep, 3] = 0; return Image.fromarray(a_)
        bs = [bare(c, m_) for c, m_ in zip(cs, ams)]
        h0 = [(lambda ys: (ys[-1] - ys[0]) if len(ys) else None)(np.nonzero((np.asarray(b_)[..., 3] > 128).any(1))[0]) for b_ in bs]          # (each frame's height as cut)
        # (only where the face keeps one way: a head is measured against another by its look, and a turn's three-quarter head against its front
        #  one came out 5 % off - made bigger for it, and every move sized after it 10 % too big)
        hv = json.loads((d / 'mannequin/render/render.json').read_text()).get('head') or {} if (d / 'mannequin/render/render.json').exists() else {}
        face = lambda nm, ks: [v['face'] for i, v in enumerate(hv.get(f'{nm}-east') or []) if v and i in ks]
        mine = face(name, range(n))
        if mine and max(mine) - min(mine) < 0.06:
            _, hk = even_heads(bs); cs = [CL.rescale_head(c, k_, NECK) if abs(k_ - 1) >= 0.004 else c for c, k_ in zip(cs, hk)]; bs = [bare(c, m_) for c, m_ in zip(cs, ams)]; HI['hk'] = list(hk)
            if max(hk) - min(hk) > 0.02: print(f'  {name}: heads evened - each made {[round(float(c), 2) for c in hk]} times as big')
        ref = head_ref(s, d, name)
        theirs = face(ref[1], [ref[2]]) if ref is not None else []
        if ref is not None and mine and theirs and abs(float(np.median(mine)) - theirs[0]) < 0.06:
            ref = ref[0]
            px, CL.PX = CL.PX, 1.0
            try:
                g = float(np.median([CL.head_scale(ref, c, NECK) for c in bs])); fac = min(1.15, max(0.87, 1 / g))
                if abs(fac - 1) >= 0.01: cs = [CL.rescale_head(c, fac, NECK) for c in cs]; HI['fac'] = fac; print(f'  {name}: heads made {fac:.2f} times as big - as the move next to it has them')
            finally: CL.PX = px
        # THE HEIGHT KEPT: a head made smaller (or bigger) took the top of the head down (or up) with it - the 8-a-sheet wave, its heads drawn big on a
        # short body, came out 6 px under the hello once its heads were evened (the user: "she shrinks as the wave begins"). Each frame stretched back
        # up from its feet to the height it had (the arms left out of it) - 1 % or so, up and down only
        def tall(c, m_): bm = np.asarray(bare(c, m_))[..., 3] > 128; ys = np.nonzero(bm.any(1))[0]; return (ys[-1] - ys[0]) if len(ys) else None
        h1 = [tall(c, m_) for c, m_ in zip(cs, ams)]
        r_ = [a_ / b_ if a_ and b_ else 1.0 for a_, b_ in zip(h0, h1)]
        ay_ = (info['ground'] - Y0) * G + TOP
        if any(abs(v - 1) > 0.004 for v in r_):
            cs = [stretch_up(c, v, ay_) if abs(v - 1) > 0.004 else c for c, v in zip(cs, r_)]; HI['r'], HI['ay'] = list(r_), ay_
            print(f'  {name}: each frame its height again after the heads - stretched up {[round(v, 3) for v in r_]} times')
    # ("take": [k, ...] - only those of the drawn frames kept, in that order: the user, "the stop's frames halved" - fewer frames, nothing drawn again)
    tk = s['actions'][name].get('take')
    if tk:
        tk = [int(i) for i in tk if 0 <= int(i) < n]; cs = [cs[i] for i in tk]; ov = [ov[i] for i in tk]; mv = [mv[i] for i in tk]
        if s['person']: ams = [ams[i] for i in tk]
        n = len(tk); print(f'  {name}: frames {[i + 1 for i in tk]} of the drawn {info["n"]} kept')
    SIDE = round(0.04 * max(c.height for c in cs)) if s['person'] else 0          # (room at both sides too: a lean or a widening in bodyedit.py, a hand reaching out, not cut off)
    cw2, ch2 = round((X1 - X0) * G) + 4 + 2 * SIDE, round((Y1 - Y0) * G) + 4 + TOP;
    if s['person']:          # (where its arms are, laid out as the strip - for bodyedit.py too, which leaves them alone: a move standing still after it borrows its legs, not its hanging arm)
        arm_strip = Image.new('L', (cw2 * n, ch2), 0)
        for i, m_ in enumerate(ams): arm_strip.paste(m_, (i * cw2 + 2 + SIDE, 2 + TOP))
        arm_strip.save(d / f'{name}-arms.png')
    strip = Image.new('RGBA', (cw2 * n, ch2), (0, 0, 0, 0))
    for i, c in enumerate(cs): strip.alpha_composite(c, (i * cw2 + 2 + SIDE, 2))
    strip.save(d / f'out/{name}.png', optimize=True)
    if s['person'] and not s['pixel']: cut_hi(d, name, fr, (X0, Y0, X1, Y1), G, TOP, SIDE, (cw2, ch2), HI, tk)
    meta = {'cell': [cw2, ch2], 'n': n, 'align': 'bottom', 'top': TOP, 'side': SIDE, 'anchor': [round((root - X0) * G + 2 + SIDE, 1), round((info['ground'] - Y0) * G + 2 + TOP, 1)],
            'fps': s['actions'][name]['fps'], 'loop': s['actions'][name]['loop'], 'overlap': ov}
    tr = cut_trail(s, d, name, info, lambda rx, ry, i: (((cw - round((x1 - x0) * k)) // 2 + (rx - x0) * k + P + mv[i] - X0) * G + 2 + SIDE,
                                                         (info['ground'] - round((y1 - y0) * k) + (ry - y0) * k - Y0) * G + 2 + TOP), k * G)
    if tr: meta['trail'] = tr
    note(d, name, meta)
    import bodyedit as BE          # (the proportions set by hand - bodyedit.py - laid on the new cut again)
    if tr and BE.apply_fx(d, name): print(f'  {name}: the effect moved to the muzzle marked on each drawn frame (out/fx-points.json)')
    if tr and BE.apply_fx_off(d, name, fresh=True): print(f'  {name}: the effect turned off on the frames chosen by hand (out/fx-off.json) - out/{name}-trail-full.png is it whole')
    if BE.apply_edits(d, name): print(f'  {name}: the changes made by hand (out/{name}-edits.json) laid on it again - out/{name}-cut.png is the cut without them')
    if tr and cut_bullet(s, d, name) and BE.bullet_at(d, name): print(f'  {name}: its bullet - out/{name}-bullet.png and out/{name}-impact.png, fired on frames {[f["frame"] for f in json.loads((d / "out/creature.json").read_text())[name]["bullet"]["fire"]]}')
    print(f'cut: {d / f"out/{name}.png"}  cell {cw2}x{ch2}, {n} frames' + (f'; its trail {d / f"out/{name}-trail.png"}: {tr["frames"]} cells of {tr["frame"][0]}x{tr["frame"][1]}, '
                                                                          f'{tr["per_frame"]} to a frame, at {tr["offset"]} from the frame\'s corner' if tr else ''))


def feet_mid(m):
    """the middle, across, of a mask's lowest 4 % (its feet)"""
    ys = np.nonzero(m.any(1))[0]
    if not len(ys): return float('nan')
    band = m[max(ys[0], ys[-1] - max(2, round(0.04 * np.ptp(ys)))):ys[-1] + 1]; xs = np.nonzero(band.any(0))[0]; return (xs[0] + xs[-1]) / 2



def cut_hi(d, name, fr, box, G, TOP, SIDE, cell, HI, tk):
    """THE STRIP AGAIN AT 2-4 TIMES THE GAME'S SIZE (out/<name>-hi.png - nearer the drawing's own), every step of the cut replayed on it: the
    changes made by hand in bodyedit.py are laid on this and the frame made small once, at the end - laid on the game-sized strip, each change
    resampled what was already small, and a frame made bigger came out soft (the user: "the quality got worse")"""
    SS = int(max(2, min(4, round(1 / max(G, 1e-6)))))
    X0, Y0, X1, Y1 = box; cs = [f.crop(box) for f in fr]; cs = [c.resize((max(1, round(c.width * G * SS)), max(1, round(c.height * G * SS))), Image.LANCZOS) for c in cs]
    if TOP: cs = [_pad_top(c, TOP * SS) for c in cs]
    if HI.get('hk'): cs = [CL.rescale_head(c, k_, NECK) if abs(k_ - 1) >= 0.004 else c for c, k_ in zip(cs, HI['hk'])]
    if HI.get('fac'): cs = [CL.rescale_head(c, HI['fac'], NECK) for c in cs]
    if HI.get('r'): cs = [stretch_up(c, v, HI['ay'] * SS) if abs(v - 1) > 0.004 else c for c, v in zip(cs, HI['r'])]
    if tk: cs = [cs[i] for i in tk]
    cw2, ch2 = cell; strip = Image.new('RGBA', (cw2 * SS * len(cs), ch2 * SS), (0, 0, 0, 0))
    for i, c in enumerate(cs): strip.alpha_composite(c, ((i * cw2 + 2 + SIDE) * SS, 2 * SS))
    strip.save(d / f'out/{name}-hi.png', compress_level=6)


def stretch_up(im, k, ay):
    """im stretched UP by k from the line y = ay (the ground: the feet stay where they are) - only up and down: a head evened across stays as wide"""
    big = im.resize((im.width, max(1, round(im.height * k))), Image.LANCZOS); out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.paste(big, (0, round(ay - ay * k)), big); return out


def _pad_top(im, n):
    out = Image.new('RGBA', (im.width, im.height + n), (0, 0, 0, 0)); out.alpha_composite(im, (0, n)); return out


def cut_trail(s, d, name, info, at, scale):
    """THE SWING'S TRAIL ("trail" - water, flame ...: charpipe.py renders it alone, from the held stick's path, `per_frame` cells to each frame of the body)
    → out/<name>-trail.png, every cell one box, laid OVER the body at the same frame (its "offset" from the frame's top-left corner); None without one.
    `at(rx, ry, i)`: a point of render i's picture in frame i's cell of the strip (game px), `scale`: game px per render px"""
    tr = s['actions'][name].get('trail')
    if not tr: return None
    tx = max(1, int((tr.get('frames_x') if isinstance(tr, dict) else 0) or (CP.effect_of(tr, d) or {}).get('frames_x') or 1)); n = info['n']; Wr = Image.open(d / f'mannequin/render/{name}-east-0.png').width
    cs = {}
    for i in range(n * tx):
        q = d / f'mannequin/render/{name}-east-{i}-t.png'
        if not q.exists(): continue
        im = Image.open(q).convert('RGBA'); r = Wr / im.width; b = im.getbbox()           # (a trail render may be larger than the frame's: its own px)
        if not b: continue
        (u0, v0), (u1, v1) = at(b[0] * r, b[1] * r, i // tx), at(b[2] * r, b[3] * r, i // tx); cs[i] = (im.crop(b), (u0, v0, u1, v1))
    if not cs: return None
    # (the far end - a gun's muzzle, a blade's tip - on each effect cell, in the body frame's px: where the effect starts; bodyedit.py moves the
    #  effect from there to where the DRAWN gun has it; a "bolt" is drawn along it)
    rj = d / 'mannequin/render/render.json'; tips_r = (json.loads(rj.read_text()).get('tips') or {}).get(f'{name}-east') if rj.exists() else None; tips = []
    for i in range(n * tx):
        tp = tips_r[i] if tips_r and i < len(tips_r) else None
        if tp: rr = Wr / tp[2]; u_, v_ = at(tp[0] * rr, tp[1] * rr, i // tx); tips.append([round(u_, 1), round(v_, 1)])
        else: tips.append(None)
    paths_r = (json.loads(rj.read_text()).get('tip_paths') or {}).get(f'{name}-east') if rj.exists() else None; paths = []
    for i in range(n * tx):
        pp = paths_r[i] if paths_r and i < len(paths_r) else None; rr = Wr / tips_r[i][2] if pp and tips_r and i < len(tips_r) and tips_r[i] else 1.0
        paths.append([list(at(x * rr, y * rr, i // tx)) for x, y in pp] if pp else None)
    U0 = min(v[1][0] for v in cs.values()); V0 = min(v[1][1] for v in cs.values()); U1 = max(v[1][2] for v in cs.values()); V1 = max(v[1][3] for v in cs.values())
    bo = (CP.effect_of(tr, d) or {}).get('bolt'); hpx = float(s.get('height') or 144)
    if bo and any(tips):
        pad = hpx * 0.12; P_ = [p for p in tips if p] + [q for pp in paths if pp for q in pp]
        U0, V0 = min(U0, min(p[0] for p in P_) - pad), min(V0, min(p[1] for p in P_) - pad); U1, V1 = max(U1, max(p[0] for p in P_) + pad), max(V1, max(p[1] for p in P_) + pad)
        if (CP.effect_of(tr, d) or {}).get('bolt', {}).get('ring', True):     # (room for a ring round the body: as far the other side of it as the tip reaches this side)
            xs_ = [p[0] for p in P_]; mid = (min(xs_) + max(xs_)) / 2; reach = (max(xs_) - min(xs_)) / 2 * 1.3 + pad
            U0, U1 = min(U0, mid - reach * 1.4), max(U1, mid + reach * 1.4)
    body = None
    if bo and (d / f'out/{name}.png').exists():                       # (the drawn body, frame by frame - a ring round it goes behind it there)
        bs = Image.open(d / f'out/{name}.png').convert('RGBA'); bw_ = bs.width // n; body = [np.asarray(bs.crop((i * bw_, 0, (i + 1) * bw_, bs.height)).getchannel('A')) for i in range(n)]
        bb_ = [np.nonzero(b > 40) for b in body]; bb_ = [(x.min(), y.min(), x.max(), y.max()) for y, x in bb_ if len(x)]
        if bb_ and any(tips):                                          # (room for the body's afterimage, and down to the ground for a strike)
            # (with room for the glow round the body - its halo and the afterimage's soft edge reach ~0.15 of the height past it: cut flat
            #  at the cell's top, the user: "the effect is cut off at the top")
            pad = hpx * 0.12; gpad = hpx * 0.16; U0, V0 = min(U0, min(b[0] for b in bb_) - gpad), min(V0, min(b[1] for b in bb_) - gpad)
            U1, V1 = max(U1, max(b[2] for b in bb_) + gpad), max(V1, max(b[3] for b in bb_) + pad * 0.5)
    tw, th = max(1, round(U1 - U0)), max(1, round(V1 - V0)); st = Image.new('RGBA', (tw * n * tx, th), (0, 0, 0, 0))
    for i, (im, (u0, v0, u1, v1)) in cs.items():
        c = im.resize((max(1, round(u1 - u0)), max(1, round(v1 - v0))), Image.LANCZOS); st.alpha_composite(c, (i * tw + round(u0 - U0), round(v0 - V0)))
    shutil.rmtree(d / f'out/{name}-trail-layers', ignore_errors=True)          # (layers of an effect cut before - none unless drawn again below)
    if bo and any(tips):
        # VARIANTS: each frame's bolt drawn `variants` times (3), its crackle and its falling sparks a little on in each - "per_frame" cells to a
        # body frame: a frame held (a cut's hit held still) shows them in turn, the lightning alive in the still picture (the user: "polish it")
        bd = bo if isinstance(bo, dict) else {}; V = max(1, int(bd.get('variants', 3))) if tx == 1 else 1; fps_ = float(s['actions'][name].get('fps') or 12)
        lys = [bolt_cells(st, tips, tw, th, round(U0), round(V0), hpx, bd, tr, paths, body, seed=11 + v, sub=v / V, fps=fps_) for v in range(V)]
        # the layers, by kind: "3d" (what the 3D let go - sparks and glints off the blade) and those drawn here; each a strip of its own, laid
        # together into the game's (out/<move>-trail-layers/<kind>.png: bodyedit.py turns a kind off on a frame - out/fx-off.json)
        order = ['3d'] + [k for k in ('after', 'glow', 'bolt', 'flash', 'ring', 'strike', 'sparks') if any(k in l for l in lys)]
        # its BRIGHTNESS PULSING too (the user: "a frame held after the move - the motion still, the effect's brightness changing"): variant v
        # at `"pulse"`[v] of its brightness (1, 0.6, 0.85) - a held hit flickers, bright, dim, bright again (the 3D's own sparks as they are)
        pu = [float(x) for x in (bd.get('pulse') or [1.0, 0.6, 0.85])]
        full = {}
        for k in order:
            S_ = Image.new('RGBA', (tw * n * tx * V, th), (0, 0, 0, 0))
            for i in range(n * tx):
                for v in range(V):
                    src = st if k == '3d' else lys[v].get(k)
                    if src is None: continue
                    cell = src.crop((i * tw, 0, (i + 1) * tw, th)); f_ = pu[v % len(pu)] if k != '3d' else 1.0
                    if f_ != 1.0: cell.putalpha(cell.getchannel('A').point(lambda a_, f_=f_: min(255, round(a_ * f_))))
                    S_.paste(cell, ((i * V + v) * tw, 0))
            full[k] = S_
        ld = d / f'out/{name}-trail-layers'; shutil.rmtree(ld, ignore_errors=True); ld.mkdir(parents=True)
        st = Image.new('RGBA', (tw * n * tx * V, th), (0, 0, 0, 0))
        for k in order: full[k].save(ld / f'{k}.png', optimize=True); st.alpha_composite(full[k])
        tips = [tp for tp in tips for _ in range(V)]; tx *= V
    st.save(d / f'out/{name}-trail.png', optimize=True)
    return {'file': f'{name}-trail.png', 'frame': [tw, th], 'offset': [round(U0), round(V0)], 'frames': n * tx, 'per_frame': tx, **({'tips': tips} if any(tips) else {})}


def cut_bullet(s, d, name):
    """THE GUN'S BULLET (the user: "the gun has no bullet - better to make one?" - "orange, like the muzzle flash"): a shot's effect style with a
    "bullet" (effects.json "muzzle") - a glowing tracer, its head white-hot, its tail orange and fading (out/<move>-bullet.png, 3 frames that
    flicker), and the burst where it lands (out/<move>-impact.png, 5 frames). Not in the body's sheet: a bullet crosses the screen, past any
    cell - the game sends it: creature.json "bullet" {file, frame, frames, fps, head (its point in the cell), dir, speed (px a second),
    fire: [{frame, at}] (the frames the flash is in, from the muzzle - bodyedit.bullet_at sets "at"), impact {...}}. → whether one was made"""
    from PIL import ImageDraw
    a = s['actions'][name]; bo = (CP.effect_of(a.get('trail'), d) or {}).get('bullet')
    if not bo: return False
    o = d / 'out'; cj = o / 'creature.json'; m = json.loads(cj.read_text()); tr = (m.get(name) or {}).get('trail')
    if not tr: return False
    hpx = float(s.get('height') or 144); col = tuple(int(str(bo.get('color', '#ff9a2a')).lstrip('#')[k:k + 2], 16) for k in (0, 2, 4))
    # (the user, showing real bullets: "a bullet looks like this" - a metal slug, its nose pointed, a copper jacket: drawn as one, a cylinder
    #  lit from above, a groove near its base, and behind it a faint streak of the flash's colour for its speed)
    Lb = max(6.0, hpx * float(bo.get('length', 0.06))); R_ = max(1.5, hpx * float(bo.get('thick', 0.018)) / 2); Ls = Lb * float(bo.get('streak', 1.6))
    metal = np.array([int(str(bo.get('metal', '#c8743a')).lstrip('#')[k:k + 2], 16) for k in (0, 2, 4)], float)
    T = R_; w, h = round(Ls + Lb + R_ * 3), max(6, round(R_ * 6)); hx, hy = w - R_ * 1.0, h / 2
    strip = Image.new('RGBA', (w * 3, h), (0, 0, 0, 0))
    SS = 4; W4, H4 = w * SS, h * SS; yy, xx = np.mgrid[0:H4, 0:W4]; X_ = (xx + 0.5) / SS; Y_ = (yy + 0.5) / SS
    u = (X_ - (hx - Lb)) / Lb; nose = 0.42                                              # (0 its base, 1 its point; the nose from halfway)
    un = np.clip((u - nose) / (1 - nose), 0, 1); rad = R_ * np.where(u < nose, 1.0, (1 - un ** 1.5) ** 0.85)
    v = (Y_ - hy) / np.maximum(rad, 1e-6); inside = (u >= 0) & (u <= 1) & (np.abs(v) <= 1)
    nz = np.sqrt(np.clip(1 - v * v, 0, 1)); lam = np.clip(0.3 + 0.7 * (nz * 0.75 - v * 0.45), 0, 1.2)   # (lit from above, a little toward us)
    spec = np.clip(1 - np.abs(v + 0.45) / 0.22, 0, 1) ** 2 * 0.9                         # a bright line along its top
    rgb = metal[None, None, :] * lam[..., None] + 255 * spec[..., None] * np.array([1.0, 0.92, 0.8])
    rgb = rgb * np.where((u > 0.16) & (u < 0.22), 0.55, 1.0)[..., None] * np.where(u < 0.05, 0.7, 1.0)[..., None]   # (the groove, the base's edge)
    body = np.zeros((H4, W4, 4)); body[..., :3] = np.clip(rgb, 0, 255); body[..., 3] = inside * 255.0
    body = Image.fromarray(body.astype(np.uint8)).resize((w, h), Image.LANCZOS)
    for f, ln in enumerate((1.0, 0.82, 0.92)):
        G = Image.new('RGBA', (w, h), (0, 0, 0, 0)); xb = hx - Lb; x0 = xb - Ls * ln
        M = Image.new('L', (w, h), 0); ImageDraw.Draw(M).polygon([(x0, hy), (xb + R_, hy - R_ * 0.9), (xb + R_, hy + R_ * 0.9)], fill=255)
        ramp = np.clip((np.arange(w) - x0) / max(1.0, xb - x0), 0, 1)[None, :] ** 1.5
        A = np.asarray(M.filter(ImageFilter.GaussianBlur(R_ * 0.7))).astype(float) * 0.6 * ramp
        S_ = Image.new('RGBA', (w, h), col + (0,)); S_.putalpha(Image.fromarray(A.clip(0, 255).astype(np.uint8))); G.alpha_composite(S_)
        G.alpha_composite(body); strip.paste(G, (f * w, 0))
    strip.save(o / f'{name}-bullet.png', optimize=True)
    S = max(12, round(hpx * float(bo.get('impact', 0.3)))); im = Image.new('RGBA', (S * 5, S), (0, 0, 0, 0)); c = S / 2
    fl = Image.open(HERE.parent / 'effects' / 'smooth' / 'flare.png').convert('RGBA'); fl = fl.crop((0, 0, fl.height, fl.height))
    star = Image.new('RGBA', fl.size, tuple(min(255, round(v * 0.6 + 255 * 0.4)) for v in col) + (0,)); star.putalpha(fl.getchannel('A')); import random; rnd = random.Random(5)
    rays = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.6, 1.0)) for _ in range(7)]
    for k in range(5):
        t_ = k / 4; F = Image.new('RGBA', (S, S), (0, 0, 0, 0)); g = ImageDraw.Draw(F); fade = (1 - t_) ** 1.2
        rr = S * (0.12 + 0.3 * t_); g.ellipse((c - rr, c - rr, c + rr, c + rr), outline=col + (round(220 * fade),), width=max(1, round(T * (1.2 - 0.8 * t_))))
        for an, sp_ in rays:
            r0, r1 = S * 0.42 * sp_ * (0.15 + 0.85 * t_), S * 0.42 * sp_ * min(1.0, 0.35 + t_)
            g.line([(c + math.cos(an) * r0, c + math.sin(an) * r0), (c + math.cos(an) * r1, c + math.sin(an) * r1)], fill=col + (round(255 * fade),), width=max(1, round(T * 0.7)))
        F = F.filter(ImageFilter.GaussianBlur(max(0.6, T * 0.4)))
        z = max(4, round(S * (0.7 - 0.35 * t_))); st_ = star.resize((z, z), Image.LANCZOS); st_.putalpha(st_.getchannel('A').point(lambda v: round(v * fade)))
        F.alpha_composite(st_, (round(c - z / 2), round(c - z / 2))); im.paste(F, (k * S, 0))
    im.save(o / f'{name}-impact.png', optimize=True)
    # the shot's frames: those its flash is in - the effect's brightest cells, each the first of a run
    src = o / f'{name}-trail-cut.png' if (o / f'{name}-trail-cut.png').exists() else o / tr['file']; fw, fh = (tr.get('base') or tr)['frame']; pf = int(tr.get('per_frame', 1))
    ts = np.asarray(Image.open(src).convert('RGBA'))[..., 3]; n = int(m[name]['n'])
    lit = [int((ts[:, i * pf * fw:(i * pf + 1) * fw] > 200).sum()) for i in range(n)]; top = max(lit) if lit else 0
    fire = [i for i in range(n) if top and lit[i] >= top * 0.3 and (i == 0 or lit[i - 1] < top * 0.3)] or [0]
    m[name]['bullet'] = {'file': f'{name}-bullet.png', 'frame': [w, h], 'frames': 3, 'fps': 24, 'head': [round(hx, 1), round(hy, 1)], 'dir': [1, 0],
                         'speed': round(hpx * float(bo.get('speed', 4.0))), 'fire': [{'frame': i, 'at': None} for i in fire],
                         'impact': {'file': f'{name}-impact.png', 'frame': [S, S], 'frames': 5, 'fps': 24, 'center': [c, c]}}
    cj.write_text(json.dumps(m, indent=1)); return True


def bolt_cells(st, tips, tw, th, U0, V0, hpx, bo, tr, paths=None, body=None, seed=11, sub=0.0, fps=12.0):
    """A LIGHTNING BOLT drawn in the game's px along the blade tip's path ("bolt" in the trail's style: effects.json "lightning") - over each
    effect cell, the tip's last `span` frames joined by a smooth curve, made jagged, two strands and a few branches, a glow round a white core,
    thin and faint at its tail. Drawn here, not in 3D: a band picture laid along a sprite-sized arc squeezed its bolt into a golden smear
    (the user: "the water is a pity in this move - lightning instead?"). And (the user, asking for more): a FLASH at the tip in the frame the
    blade moves fastest ("flash", 0.45 of the height) with a streak of light along the cut; the bolt FLICKERING out over the frames after a
    swing ends. Then (the user: "smooth the lightning too, and showier"): its jags eased, three thin strands round it, a soft crescent of its
    colour inside the arc ("band"), a wide glow, sparkles along it ("sparkles"); faint at the tail by its place ALONG the arc (by the chord, a
    nearly round crescent faded wrong)."""
    import random
    from PIL import ImageDraw
    rnd = random.Random(seed); span = int(bo.get('span', 3)); col = tuple(int((bo.get('color') or '#ffaa14').lstrip('#')[k:k + 2], 16) for k in (0, 2, 4))
    w = max(1.4, hpx * float(bo.get('width', 0.012)))
    def jag(pts, rough):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L) if L else (0, 0); k = max(1, int(L / (hpx * 0.035)))
            for q in range(1, k + 1):
                f = q / k; o = 0 if q == k else rnd.uniform(-1, 1) * hpx * rough
                out.append((a[0] + (b[0] - a[0]) * f + nx * o, a[1] + (b[1] - a[1]) * f + ny * o))
        return out
    def curve(P, per=6):
        if len(P) < 3: return P
        Q = [P[0]] + P + [P[-1]]; out = []
        for k in range(1, len(Q) - 2):
            p0, p1, p2, p3 = Q[k - 1], Q[k], Q[k + 1], Q[k + 2]
            for q in range(per):
                u = q / per; u2, u3 = u * u, u * u * u
                out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * u + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * u2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * u3) for c in (0, 1)))
        return out + [P[-1]]
    def arc(P, per=10):
        """the tip's points on ONE circle (a swing turns round the shoulder): fitted, and the arc between the first and last walked through the
        middle ones' side - round, where a curve through a few frames' points kinked at each (the user: "the trail goes zigzag - rounder?")"""
        if len(P) < 3: return None
        A = np.array([[x, y, 1.0] for x, y in P]); bb = np.array([-(x * x + y * y) for x, y in P])
        try: D_, E_, F_ = np.linalg.lstsq(A, bb, rcond=None)[0]
        except Exception: return None
        cx, cy = -D_ / 2, -E_ / 2; r2 = cx * cx + cy * cy - F_
        if r2 <= 0: return None
        r = math.sqrt(r2); res = max(abs(math.hypot(x - cx, y - cy) - r) for x, y in P)
        if r > hpx * 3 or res > r * 0.25: return None                 # (nearly straight, or not one turn: the curve instead)
        ang = [math.atan2(y - cy, x - cx) for x, y in P]; un = [ang[0]]
        for q in ang[1:]: un.append(un[-1] + (q - un[-1] + math.pi) % (2 * math.pi) - math.pi)
        a0, a1 = un[0], un[-1]; k = max(per, int(abs(a1 - a0) * r / (hpx * 0.02)))
        return [(cx + r * math.cos(a0 + (a1 - a0) * q / k), cy + r * math.sin(a0 + (a1 - a0) * q / k)) for q in range(k + 1)], (cx, cy)
    fl = Image.open(HERE.parent / 'effects' / 'smooth' / 'flare.png').convert('RGBA'); fl = fl.crop((0, 0, fl.height, fl.height))
    star = Image.new('RGBA', fl.size, (255, 246, 200, 0)); star.putalpha(fl.getchannel('A'))
    sp = [math.hypot(tips[i][0] - tips[i - 1][0], tips[i][1] - tips[i - 1][1]) if i and tips[i] and tips[i - 1] else 0.0 for i in range(len(tips))]
    LY = {}          # the effect drawn here, by kind (each its own strip, the cells as st's): "bolt", "flash", "ring", "sparks" - turned off apart in bodyedit.py
    def put(i, G, ly='bolt'):
        S_ = LY.setdefault(ly, Image.new('RGBA', st.size, (0, 0, 0, 0))); cell = S_.crop((i * tw, 0, (i + 1) * tw, th)); cell.alpha_composite(G); S_.paste(cell, (i * tw, 0))
    def faded(G, k): G = G.copy(); G.putalpha(G.getchannel('A').point(lambda v: round(v * k))); return G
    last = None; flat = {}; hits = set(); drawn = set()
    sk = Image.open(HERE.parent / 'effects' / 'smooth' / 'streak.png').convert('RGBA'); streak = Image.new('RGBA', sk.size, (255, 244, 190, 0)); streak.putalpha(sk.getchannel('A'))
    def hit(i, k, burst=True):
        hits.add(i) if burst else None
        x_, y_ = tips[i][0] - U0, tips[i][1] - V0; z = max(4, round(hpx * float(bo.get('flash', 0.45)) * (1.25 if burst else 0.8) * (1 + 0.12 * sub)))
        F = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); st_ = bo.get('star', True)
        if st_:                                                        # ("star": false - no star and streak at the tip, the burst alone)
            S_ = faded(star.resize((z, z), Image.LANCZOS), k); F.alpha_composite(S_, (round(x_ - z / 2), round(y_ - z / 2)))
            S2 = faded(S_.rotate(45 + 20 * sub), 0.5).resize((round(z * 0.7),) * 2); F.alpha_composite(S2, (round(x_ - z * 0.35), round(y_ - z * 0.35)))
        a_ = tips[i - 1] if i and tips[i - 1] else None
        if a_ and st_:                                                         # a long streak of light through it, along the cut
            Lz = round(hpx * (1.1 if burst else 0.7)); sw = faded(streak.resize((Lz, max(2, round(Lz * sk.height / sk.width)))), k)
            sw = sw.rotate(-math.degrees(math.atan2(tips[i][1] - a_[1], tips[i][0] - a_[0])), expand=True, resample=Image.BICUBIC); F.alpha_composite(sw, (round(x_ - sw.width / 2), round(y_ - sw.height / 2)))
        if burst and bo.get('burst', True):                            # short bolts flung out all round the tip
            B = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); g = ImageDraw.Draw(B); rays = []
            for q in range(7):
                an = 2 * math.pi * q / 7 + rnd.uniform(-0.3, 0.3); L = hpx * rnd.uniform(0.12, 0.26) * (1 + 0.25 * sub)
                rays.append(soft_(jag([(x_, y_), (x_ + math.cos(an) * L, y_ + math.sin(an) * L)], 0.025)))
            for r_ in rays: g.line(r_, fill=col + (255,), width=max(1, round(w * 2)), joint='curve')
            B = B.filter(ImageFilter.GaussianBlur(w * 1.3)); g = ImageDraw.Draw(B)
            for r_ in rays: g.line(r_, fill=(255, 250, 220, 255), width=max(1, round(w * 0.6)), joint='curve')
            F.alpha_composite(B)
        return F
    def soft_(pts): return [pts[0]] + [((pts[q - 1][0] + 2 * pts[q][0] + pts[q + 1][0]) / 4, (pts[q - 1][1] + 2 * pts[q][1] + pts[q + 1][1]) / 4) for q in range(1, len(pts) - 1)] + [pts[-1]]
    plen = lambda pp: sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pp, pp[1:])) if pp else 0.0
    # (how fast the tip goes in the newest frame of each window - its last third: a cut's own frames are fast, the rise and the return after it slow)
    Lw = [plen(paths[i][-(len(paths[i]) // 3 + 1):]) if paths and i < len(paths) and paths[i] else 0.0 for i in range(len(tips))]; Lmax = max(Lw) if Lw else 0.0
    def stroke(pp):
        """the newest stroke only: going back from now, the path cut where it turned sharply round (a cut's wind-up or the turn before it drawn
        on was a hook at the bolt's tail)"""
        if len(pp) < 6: return pp
        dirs = [(pp[q + 2][0] - pp[q][0], pp[q + 2][1] - pp[q][1]) for q in range(len(pp) - 2)]
        for q in range(len(dirs) - 1, 2, -1):
            a_, b_ = dirs[q], dirs[q - 3]; la, lb = math.hypot(*a_), math.hypot(*b_)
            if la > 1e-6 and lb > 1e-6 and (a_[0] * b_[0] + a_[1] * b_[1]) / (la * lb) < -0.1:
                rest = pp[q - 1:]
                return rest if plen(rest) >= plen(pp) * 0.3 else pp
        return pp
    for i in range(len(tips)):
        dense = paths[i] if bo.get('real_path', True) and paths and i < len(paths) and paths[i] else None
        if dense:                                                      # (the real path only for a SIDEWAYS cut - wide and flat; a cut up or down
            sd = stroke(dense); xs0, ys0 = [x for x, _ in sd], [y for _, y in sd]   #  keeps the circle fitted to its tips: its big round crescent,
            if not (max(xs0) - min(xs0) > hpx * 0.35 and max(ys0) - min(ys0) < (max(xs0) - min(xs0)) * 0.6): dense = None   #  the user: "why was it taken out?")
        if dense and Lw[i] < Lmax * float(bo.get('fast', 0.45)):       # (the slow return after a cut: not drawn, the bolt flickers out instead -
            dense = None; P = []                                       #  drawn along it, it traced the blade's loop back to the stance)
            if last is not None and 1 <= i - last[0] <= 3: put(i, faded(last[1], (0.7, 0.2, 0.45)[i - last[0] - 1]))
            continue
        P = [(p[0] - U0, p[1] - V0) for p in stroke(dense)] if dense else [(p[0] - U0, p[1] - V0) for p in tips[max(0, i - span):i + 1] if p]
        if len(P) < 2 or sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P, P[1:])) < hpx * 0.15:
            if last is not None and 1 <= i - last[0] <= 3: put(i, faded(last[1], (0.7, 0.2, 0.45)[i - last[0] - 1]))      # flickering out
            continue
        ac = None if dense else arc(P)
        if dense:                                                      # (the 3D's own path, densely: smoothed a little, as it is - a sweep's flat ellipse kept)
            C = list(P)
            for _ in range(3): C = [C[0]] + [((C[q - 1][0] + 2 * C[q][0] + C[q + 1][0]) / 4, (C[q - 1][1] + 2 * C[q][1] + C[q + 1][1]) / 4) for q in range(1, len(C) - 1)] + [C[-1]]
            ctr = (sum(x for x, _ in C) / len(C), sum(y for _, y in C) / len(C))
        elif ac: C, ctr = ac
        else:                                                          # (not one circle: the points' corners cut round, Chaikin's way, four times)
            C = list(P)
            for _ in range(4): C = [C[0]] + [q for a_, b_ in zip(C, C[1:]) for q in ((a_[0] * 0.75 + b_[0] * 0.25, a_[1] * 0.75 + b_[1] * 0.25), (a_[0] * 0.25 + b_[0] * 0.75, a_[1] * 0.25 + b_[1] * 0.75))] + [C[-1]]
            ctr = (sum(x for x, _ in C) / len(C), sum(y for _, y in C) / len(C))
        def soft(pts):                                                 # (the jags' corners eased: a crackle, not a saw - the user: "smooth the lightning too")
            return [pts[0]] + [((pts[q - 1][0] + 2 * pts[q][0] + pts[q + 1][0]) / 4, (pts[q - 1][1] + 2 * pts[q][1] + pts[q + 1][1]) / 4) for q in range(1, len(pts) - 1)] + [pts[-1]]
        jg = float(bo.get('jag', 0.008)); main = soft(jag(C, jg)); strands = [soft(jag(C, jg * 3)) for _ in range(int(bo.get('strands', 3)))]
        forks = []
        for _ in range(int(bo.get('forks', 2))):
            a = rnd.choice(main[len(main) // 3:]); ang = rnd.uniform(0, 2 * math.pi); L = hpx * rnd.uniform(0.08, 0.16)
            forks.append(soft(jag([a, (a[0] + math.cos(ang) * L, a[1] + math.sin(ang) * L)], 0.03)))
        nC = len(C); fq = [q / (nC - 1) for q in range(nC)]
        # the CRESCENT: a soft band of the glow's colour inside the arc, widening toward the blade ("band" 0.14 of the height; 0 none) - the cut's body
        xs_, ys_ = [x for x, _ in C], [y for _, y in C]; is_flat = max(xs_) - min(xs_) > hpx * 0.35 and max(ys_) - min(ys_) < (max(xs_) - min(xs_)) * 0.6
        # (a sideways cut's crescent lay across the body as a yellow haze - its ring, below, gives it its shape instead)
        band = 0.0 if is_flat and bo.get('ring', True) else float(bo.get('band', 0.14)); G = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        if band > 0:
            B = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); gb = ImageDraw.Draw(B)
            def inner(q):
                x, y = C[q]; vx, vy = ctr[0] - x, ctr[1] - y; L = math.hypot(vx, vy) or 1; d_ = hpx * band * fq[q] ** 0.8; return (x + vx / L * d_, y + vy / L * d_)
            for q in range(1, nC): gb.polygon([C[q - 1], C[q], inner(q), inner(q - 1)], fill=col + (round(150 * fq[q] ** 1.3),))
            G.alpha_composite(B.filter(ImageFilter.GaussianBlur(w * 1.0)))
        # the glow, wide and soft along the arc, then the strands, the forks, and the main bolt's white core
        H_ = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); g = ImageDraw.Draw(H_)
        g.line(C, fill=col + (200,), width=max(1, round(w * 6)), joint='curve')
        for pts, k in [(main, 1.0)] + [(s_, 0.45) for s_ in strands] + [(f, 0.45) for f in forks]: g.line(pts, fill=col + (255,), width=max(1, round(w * 3 * k)), joint='curve')
        G.alpha_composite(H_.filter(ImageFilter.GaussianBlur(w * 2.2)))
        Cc = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); c = ImageDraw.Draw(Cc)
        for pts, k in [(s_, 0.4) for s_ in strands] + [(f, 0.45) for f in forks] + [(main, 1.0)]:
            c.line(pts, fill=(255, 238, 150, 255), width=max(1, round(w * k)), joint='curve')
        c.line(main, fill=(255, 255, 250, 255), width=max(1, round(w * 0.5)))
        G.alpha_composite(Cc)
        # sparkles along the newer half of the arc
        for _ in range(int(bo.get('sparkles', 5))):
            q = rnd.randrange(nC // 2, nC); z = max(3, round(hpx * rnd.uniform(0.05, 0.1))); S_ = faded(star.resize((z, z), Image.LANCZOS), rnd.uniform(0.6, 1))
            G.alpha_composite(S_, (round(C[q][0] - z / 2 + rnd.uniform(-1, 1) * hpx * 0.04), round(C[q][1] - z / 2 + rnd.uniform(-1, 1) * hpx * 0.04)))
        # faint at the tail: each part of it as bright as its place along the arc (a wide soft mask drawn along it)
        M = Image.new('L', (tw, th), 0); gm = ImageDraw.Draw(M)
        for q in range(1, nC): gm.line([C[q - 1], C[q]], fill=round(50 + 205 * fq[q]), width=max(2, round(hpx * 0.45)))
        M = np.asarray(M.filter(ImageFilter.GaussianBlur(w * 3))).astype(float); M = np.clip(M / max(1.0, np.percentile(M[M > 0], 99) if (M > 0).any() else 255), 0, 1)   # (its newest part at full)
        G.putalpha(Image.fromarray((np.asarray(G.getchannel('A')).astype(float) * M).astype(np.uint8)))
        put(i, G); last = (i, G); drawn.add(i)
        if is_flat: flat[i] = C                                        # (a sideways cut, round the body)

    # THE HIT: the frame after the tip's fastest (where the blade has gone through and a game holds it - the user: "a heavier feel"; then
    # "polish the effects") - a flash and a burst of short bolts out from the tip, and the frame after it a smaller glint
    for i in range(len(tips)):
        k_ = i - 1
        if bo.get('flash', 0.45) and tips[i] and k_ >= 1 and tips[k_] and k_ in drawn and sp[k_] > hpx * 0.25 and sp[k_] >= sp[k_ - 1] and sp[k_] >= sp[i]: put(i, hit(i, 1.0), 'flash')      # (k_ drawn: a cut, not the fast return after it)
        elif bo.get('flash', 0.45) and tips[i] and i >= 2 and (i - 1) in hits: put(i, hit(i, 0.45, burst=False), 'flash')
    # THE RING: a sideways cut wraps the body in a ring of lightning at the blade's height (the user: "a horizontal cut - an effect round the
    # character, as the ring of fire round her before") - from the cut's first frame for four, spreading a little and fading; its far half
    # (the upper, seen from a little above) hidden where the drawn body is, the near half over it ("ring": false - none)
    if bo.get('ring', True) and flat and body:
        runs = [i for i in sorted(flat) if i - 1 not in flat]
        for r0 in runs:
            C = flat[r0]; b_ = body[min(r0, len(body) - 1)]; cols = np.nonzero((b_ > 40).any(0))[0]
            if not len(cols): continue
            wts = (b_ > 40).sum(0).astype(float); cx = float((np.arange(len(wts)) * wts).sum() / wts.sum()) - U0
            cy = sum(y for _, y in C) / len(C); rx = max(hpx * 0.35, max(abs(x - cx) for x, _ in C) * 1.05); ry = rx * float(bo.get('ring_flat', 0.25))
            for k_, (al, gr) in enumerate([(1.0, 1.0), (0.85, 1.08), (0.55, 1.15), (0.25, 1.2)]):
                i = r0 + k_
                if i >= len(tips): break
                E = [(cx + rx * gr * math.cos(2 * math.pi * q / 96), cy + ry * gr * math.sin(2 * math.pi * q / 96)) for q in range(97)]
                main = soft(jag(E, float(bo.get('jag', 0.008)))); s2 = soft(jag(E, float(bo.get('jag', 0.008)) * 3))
                Rg = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); g = ImageDraw.Draw(Rg)
                g.line(E, fill=col + (190,), width=max(1, round(w * 5)), joint='curve'); g.line(main, fill=col + (255,), width=max(1, round(w * 3)), joint='curve')
                Rg = Rg.filter(ImageFilter.GaussianBlur(w * 2)); c = ImageDraw.Draw(Rg)
                c.line(s2, fill=(255, 238, 150, 255), width=max(1, round(w * 0.4)), joint='curve'); c.line(main, fill=(255, 244, 170, 255), width=max(1, round(w)), joint='curve')
                c.line(main, fill=(255, 255, 250, 255), width=max(1, round(w * 0.5)))
                A = np.asarray(Rg.getchannel('A')).astype(float) * al
                # the far half behind the body: where it is above the ring's middle and the drawn body is there
                bb = body[min(i, len(body) - 1)]; hb, wb = bb.shape; yy, xx = np.mgrid[0:th, 0:tw]; fx_, fy_ = xx + U0, yy + V0
                inside = (fx_ >= 0) & (fx_ < wb) & (fy_ >= 0) & (fy_ < hb)
                behind = np.zeros_like(inside); behind[inside] = bb[fy_[inside], fx_[inside]] > 60
                A[(yy < cy) & behind] = 0
                Rg.putalpha(Image.fromarray(A.clip(0, 255).astype(np.uint8))); put(i, Rg, 'ring')

    # FALLING SPARKS: from each hit, a dozen sparks flung out along the cut and falling, each a short streak, gone in half a second - its weight
    # after the blow ("sparks": 12; 0 none). The same sparks in every variant, a third of a frame further on in each
    if int(bo.get('sparks', 12)) and hits:
        for i0 in sorted(hits):
            r2 = random.Random(1000 + i0); x0, y0 = tips[i0][0] - U0, tips[i0][1] - V0; a_ = tips[i0 - 1]
            base = math.atan2(tips[i0][1] - a_[1], tips[i0][0] - a_[0]) if a_ else 0.0
            P_ = [(base + r2.uniform(-1.3, 1.3), hpx * r2.uniform(0.9, 2.0), r2.uniform(0.3, 0.55)) for _ in range(int(bo.get('sparks', 12)))]
            for i in range(i0, len(tips)):
                tt = (i - i0 + sub) / fps
                if tt > 0.6: break
                Sx = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); g = ImageDraw.Draw(Sx); any_ = False
                for an, spd, life in P_:
                    if tt > life: continue
                    pos = lambda u: (x0 + math.cos(an) * spd * u, y0 + math.sin(an) * spd * u + 0.5 * hpx * 3.0 * u * u)
                    p1, p0 = pos(tt), pos(max(0.0, tt - 0.035)); al = round(255 * (1 - tt / life))
                    g.line([p0, p1], fill=col + (al,), width=max(1, round(w * 1.4))); any_ = True
                if not any_: continue
                Sg = Sx.filter(ImageFilter.GaussianBlur(w * 0.8)); g = ImageDraw.Draw(Sg)
                for an, spd, life in P_:
                    if tt > life: continue
                    pos = lambda u: (x0 + math.cos(an) * spd * u, y0 + math.sin(an) * spd * u + 0.5 * hpx * 3.0 * u * u)
                    g.line([pos(max(0.0, tt - 0.035)), pos(tt)], fill=(255, 250, 225, round(255 * (1 - tt / life))), width=max(1, round(w * 0.5)))
                put(i, Sg, 'sparks')

    # THE AFTERIMAGE (the user: "lightning round her too, besides the blade's trace" - "an afterimage, and a strike to the ground"): in a cut's
    # fast frames the body's last two poses left behind as a glowing silhouette of the bolt's colour, the nearer brighter - where the body is
    # now, nothing (it is laid over the body). "after": its strength (0.5; 0 none)
    ag = float(bo.get('after', 0.5))
    if ag and body:
        hb, wb = body[0].shape
        def at_cell(a):                                                # (a body frame's alpha, 0-1, in an effect cell's px)
            A = np.zeros((th, tw)); x0, y0 = -U0, -V0; xs, ys = max(0, x0), max(0, y0); xe, ye = min(tw, x0 + wb), min(th, y0 + hb)
            if xe > xs and ye > ys: A[ys:ye, xs:xe] = a[ys - y0:ye - y0, xs - x0:xe - x0] / 255.0
            return A
        fast = sorted(drawn | {i for i in range(1, len(tips)) if (i - 1) in drawn and sp[i] > hpx * 0.25})
        lite = (255, 246, 200)
        for i in fast:
            if i >= len(body): continue
            now = at_cell(body[i]); keep = np.clip(1 - now * 3, 0, 1); G = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
            for back, k in ((2, 0.4), (1, 0.75)):                      # (the older first, the newer over it)
                j = i - back
                if j < 0: continue
                A = at_cell(body[j])
                if (A > 0.15).sum() < 20: continue
                Ai = Image.fromarray((A * 255).astype(np.uint8)); bl = np.asarray(Ai.filter(ImageFilter.GaussianBlur(max(1.0, w * 1.2)))).astype(float) / 255
                rim = np.clip((bl - A * 0.55) * 2.2, 0, 1) + np.clip(A - np.asarray(Ai.filter(ImageFilter.MinFilter(3))).astype(float) / 255, 0, 1)   # (its outline glowing, not a filled shadow)
                gl = Image.new('RGBA', (tw, th), col + (0,)); gl.putalpha(Image.fromarray((np.asarray(Image.fromarray((np.clip(rim, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(1.0, w * 1.4)))).astype(float) * 1.3 * keep * ag * k).clip(0, 255).astype(np.uint8)))
                ln = Image.new('RGBA', (tw, th), lite + (0,)); ln.putalpha(Image.fromarray((np.clip(rim, 0, 1) * keep * 255 * ag * k).clip(0, 255).astype(np.uint8)))
                fi = Image.new('RGBA', (tw, th), lite + (0,)); fi.putalpha(Image.fromarray((A * keep * 70 * ag * k).astype(np.uint8)))
                G.alpha_composite(fi); G.alpha_composite(gl); G.alpha_composite(ln)
            put(i, G, 'after')

    # THE BODY ALIGHT (the user: "the character lit up, bright, in the middle of it"): at each hit the drawn body itself washed with light -
    # rising in the frame before, brightest at the hit, fading over two after - and a halo round it. Laid over the body (the effect is over
    # it), as strong as the hit (its speed against the fastest's). "glow": its brightness at the strongest (0.6; 0 none)
    gw = float(bo.get('glow', 0.6))
    if gw and hits and body:
        hb, wb = body[0].shape
        def cell_a(a):
            A = np.zeros((th, tw)); x0, y0 = -U0, -V0; xs, ys = max(0, x0), max(0, y0); xe, ye = min(tw, x0 + wb), min(th, y0 + hb)
            if xe > xs and ye > ys: A[ys:ye, xs:xe] = a[ys - y0:ye - y0, xs - x0:xe - x0] / 255.0
            return A
        pk_ = {i0: sp[i0 - 1] for i0 in hits if i0 >= 1}; top_ = max(pk_.values()) if pk_ else 0
        lv = {}
        for i0, v in pk_.items():
            for di, f in ((-1, 0.35), (0, 1.0), (1, 0.5), (2, 0.18)):
                i = i0 + di
                if 0 <= i < min(len(tips), len(body)): lv[i] = max(lv.get(i, 0), f * (0.5 + 0.5 * v / top_ if top_ else 1))
        for i, f in sorted(lv.items()):
            A = cell_a(body[i]); G = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
            Ai = Image.fromarray((A * 255).astype(np.uint8)); halo = np.asarray(Ai.filter(ImageFilter.GaussianBlur(hpx * 0.06))).astype(float) / 255
            h_ = Image.new('RGBA', (tw, th), col + (0,)); h_.putalpha(Image.fromarray((np.clip(halo * 1.8, 0, 1) * (1 - A) * 230 * f).clip(0, 255).astype(np.uint8)))
            wash = Image.new('RGBA', (tw, th), (255, 250, 225, 0)); wash.putalpha(Image.fromarray((A * 255 * gw * f).clip(0, 255).astype(np.uint8)))
            G.alpha_composite(h_); G.alpha_composite(wash); put(i, G, 'glow')

    # THE STRIKE: at a cut's strongest hits, a bolt from the blade's tip down into the ground, branching, and a splash of short bolts along
    # the ground where it lands - held three frames, crackling anew in each, fading. "strike": how strong a hit (its speed against the
    # fastest's) it takes (0.75; 0 none). The ground: the lowest the drawn body's feet ever reach
    sg = float(bo.get('strike', 0.75))
    if sg and hits and body:
        rows = [np.nonzero((b > 40).any(1))[0] for b in body]; fy = max(r.max() for r in rows if len(r)) - V0
        pk = {i0: sp[i0 - 1] for i0 in hits if i0 >= 1}; top = max(pk.values()) if pk else 0
        def zap(pts, G, wd):
            H_ = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); g = ImageDraw.Draw(H_)
            for p_, k in pts: g.line(p_, fill=col + (230,), width=max(1, round(wd * 5 * k)), joint='curve')
            G.alpha_composite(H_.filter(ImageFilter.GaussianBlur(wd * 2.4))); c = ImageDraw.Draw(G)
            for p_, k in pts: c.line(p_, fill=(255, 238, 150, 255), width=max(1, round(wd * 1.5 * k)), joint='curve')
            for p_, k in pts: c.line(p_, fill=(255, 255, 250, 255), width=max(1, round(wd * 0.6 * k)), joint='curve')
        for i0 in sorted(pk):
            if top <= 0 or pk[i0] < top * sg: continue
            for k_, al in enumerate((1.0, 0.6, 0.3)):
                i = i0 + k_
                if i >= len(tips) or not tips[i]: break
                x_, y_ = tips[i][0] - U0, tips[i][1] - V0; gx = x_ + rnd.uniform(-1, 1) * hpx * 0.06
                G = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); pts = []
                if fy - y_ > hpx * 0.08:                               # (down from the tip, a jagged bolt with two or three branches)
                    mid = [(x_ + (gx - x_) * q / 4 + rnd.uniform(-1, 1) * hpx * 0.05, y_ + (fy - y_) * q / 4) for q in range(5)]
                    main = soft_(jag(mid, 0.03)); pts.append((main, 1.6)); pts.append((soft_(jag(mid, 0.05)), 0.6))
                    for _ in range(rnd.randint(2, 3)):
                        a = main[rnd.randrange(len(main) // 4, max(len(main) // 4 + 1, len(main) * 3 // 4))]; an = math.radians(90 + rnd.choice((-1, 1)) * rnd.uniform(25, 60)); L = hpx * rnd.uniform(0.1, 0.22)
                        pts.append((soft_(jag([a, (a[0] + math.cos(an) * L, min(fy, a[1] + math.sin(an) * L))], 0.03)), 0.5))
                for _ in range(5):                                     # the splash along the ground
                    L = hpx * rnd.uniform(0.15, 0.4) * (1 + 0.3 * k_); sgn = rnd.choice((-1, 1))
                    pts.append((soft_(jag([(gx, fy), (gx + sgn * L * 0.5, fy + rnd.uniform(-1, 1) * hpx * 0.03), (gx + sgn * L, fy + rnd.uniform(-1, 0.5) * hpx * 0.04)], 0.018)), 0.45))
                zap(pts, G, w * (1.5 if k_ == 0 else 1.2))
                z = round(hpx * 0.55 * (1 + 0.2 * k_)); S_ = faded(star.resize((z, max(3, z // 3)), Image.LANCZOS), 0.9)   # (a flat glow where it lands)
                G.alpha_composite(S_, (round(gx - z / 2), round(fy - z / 6)))
                put(i, faded(G, al), 'strike')

    return LY

# ---- any other animation: four moments said in words ------------------------------------------------------------------------------------
def figures(im):
    """the drawn figures of a sheet, left to right: [x0, x1] of each run of columns with something in it"""
    m = CL.white_key(im); col = m.sum(0) > 2; out = []; x = 0
    while x < len(col):
        if col[x]:
            a = x
            while x < len(col) and col[x]: x += 1
            if out and a - out[-1][1] < 14: out[-1][1] = x
            else: out.append([a, x])
        x += 1
    return [b for b in out if b[1] - b[0] > 24], m


def sheet(s, d, root, args, kind):
    if kind not in s['sheets']: sys.exit(f'sheet: "{kind}" is not in the spec\'s "sheets" ({", ".join(s["sheets"]) or "none"})')
    out = d / f'{kind}-drawn.png'
    if out.exists() and not args.again: cut_sheet(s, d, kind); return print(f'sheet: {out} is there (--again to draw it anew); cut')
    if not (d / 'design.png').exists(): sys.exit('sheet: `design` first')
    if not CP.gate(args, f'sheet {kind}: one OpenAI picture, about $0.06'): return
    w = 'character' if s['person'] or s.get('noun') == 'character' else 'creature'            # ("noun": "character" - a person with no mannequin walk here: the game's own heroine, for a sheet of her struck)
    P = (f"Image 2 is a {w} of a side-scrolling game. Image 1 is the blank sheet to draw on. Draw the SAME {w} FOUR times in ONE ROW, side by side with clear white "
         f"space between them, read left to right - four moments of one animation: {s['sheets'][kind]['moments']} "
         f"It is the same {w} in all four: the same colours, the same face and markings, the same drawing style and line as image 2, the same size "
         "(only its shape changes as said), all four FACING RIGHT, their lowest points on one level line across the sheet. Each one whole, none touching another or the "
         "sheet's edge. Plain pure white background: no ground, no shadow, no lines, no numbers, no text.")
    (d / f'{kind}-prompt.txt').write_text(P); c = draw(f'sheet {kind}', P, [blank(d), d / 'design.png'], out, f'{SHEET[0]}x{SHEET[1]}'); print(f'sheet: {out}  ${c:.2f}'); cut_sheet(s, d, kind)


def sheet_parts(m):
    """a sheet's four figures as four masks, when their columns overlap but they do not touch: the four biggest pieces, left to right, and every smaller
    piece (a loose strand of hair, a drop) given to the figure nearest it. None when there are not four big pieces (figures that touch)"""
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    if n < 4: return None
    area = np.bincount(lab.ravel()); area[0] = 0; big = list(np.argsort(area)[::-1][:4])
    if area[big[3]] < 0.15 * area[big[0]]: return None
    big.sort(key=lambda b: np.nonzero(lab == b)[1].mean()); dist = [ndimage.distance_transform_edt(lab != b) for b in big]
    own = [lab == b for b in big]
    for r in range(1, n + 1):
        if r in big or not area[r]: continue
        px = lab == r; own[int(np.argmin([dd[px].min() for dd in dist]))] |= px
    return own


def cut_sheet(s, d, kind):
    """a sheet's four figures cut apart and scaled by ONE number (a squashed frame stays squashed), each stood on the bottom of its cell and centred on its own middle.
    The number is the sheet's own: its FIRST figure made "height" px tall (the sheet's, or the walk's - its first moment standing as the walk's first frame does).
    Each picture's figures are drawn at their own size - a person 430 px tall in a walk's cell, 700-900 px on a sheet - so the walk's scale made a sheet 1.6-2x too big"""
    o = s['sheets'][kind]; src = d / f'{kind}-drawn.png'; im = Image.open(src).convert('RGB'); bs, m = figures(im)
    h = o.get('height') or s['height']
    if not o.get('height') and not s['height_given'] and not s['mannequin']:
        sys.exit(f'cut: give "sheets"."{kind}"."height" (its first frame\'s height in the game, px), or the spec\'s "height"')
    own = None
    if len(bs) != 4:                                  # figures whose columns overlap but that do not touch (a long sword held out over the next one): each its own
        own = sheet_parts(m)                          # pieces - not a rectangle (the user, of the grand knight's hurt sheet: "the sword runs into the next frame";
        if own: bs = [[int(np.nonzero(o.any(0))[0].min()), int(np.nonzero(o.any(0))[0].max()) + 1] for o in own]      # "it can't be cut with rectangles")
    if len(bs) != 4:                                  # figures that touch, or one in pieces (a spray of drops, a patch of mist): cut where there is least between them
        ink = m.sum(0).astype(float); W = im.width; cutx = [0]
        for i in (1, 2, 3):                           # near each quarter line (a tenth of the sheet either way), the emptiest column - the middle of the widest empty run
            lo, hi = round(W * (i / 4 - 0.1)), round(W * (i / 4 + 0.1)); seg = ink[lo:hi]; low = seg <= seg.min() + 1; lab, cnt = ndimage.label(low)
            best = max(range(1, cnt + 1), key=lambda r: (lab == r).sum()); xs = np.nonzero(lab == best)[0]; cutx.append(lo + int(xs.mean()))
        print(f'cut: {len(bs)} figures found, not 4 - cut at the emptiest columns near the quarter lines {cutx[1:]}; LOOK at out/{kind}.png'); bs = [[cutx[i], (cutx + [W])[i + 1]] for i in range(4)]
    fr = []
    for i, (x0, x1) in enumerate(bs):
        c = im.crop((x0, 0, x1, im.height)); kk = key(c, lambda: ai_mask(src, im, (x0, 0, x1, im.height)))
        if own: kk = kk & ndimage.binary_dilation(own[i], iterations=2)[:, x0:x1]          # (only this figure's own pieces: the next one's sword tip left out)
        f = cut_out(c, kk); bb = f.getbbox()
        if bb is None: sys.exit(f'cut: figure {i + 1} of {kind}-drawn.png (columns {x0}-{x1}) is empty - the drawing has fewer than four. Look at it; draw it again with '
                                f'`sheet {kind} --again` (PAID)')
        fr.append(f.crop(bb))
    k = h / fr[0].height
    fr = [f.resize((max(1, round(f.width * k)), max(1, round(f.height * k))), Image.LANCZOS) for f in fr]; hang = bool(o.get('hang'))
    cw = max(f.width for f in fr) + 4; ch = max(f.height for f in fr) + 4; strip = Image.new('RGBA', (cw * 4, ch), (0, 0, 0, 0))
    for i, f in enumerate(fr): strip.alpha_composite(f, (i * cw + (cw - f.width) // 2, 2 if hang else ch - 2 - f.height))
    strip.save(d / f'out/{kind}.png', optimize=True); note(d, kind, {'cell': [cw, ch], 'n': 4, 'align': 'top' if hang else 'bottom'})
    print(f'cut: {d / f"out/{kind}.png"}  cell {cw}x{ch}, frames {[f.size for f in fr]}')


def cut_stand(s, d):
    """out/stand.png: the design itself cut out, as tall as the walk's first frame - what stands still between walks (it is drawn in the walk's own view)"""
    src = d / 'design.png'; im = Image.open(src).convert('RGB'); f = cut_out(im, key(im, lambda: ai_mask(src, im, (0, 0) + im.size))); bb = f.getbbox()
    if bb is None: sys.exit(f'cut: {src} is empty - nothing on its white')
    f = f.crop(bb); k = s['height'] / f.height
    f = f.resize((max(1, round(f.width * k)), s['height']), Image.LANCZOS); f.save(d / 'out/stand.png', optimize=True); meta = {'size': list(f.size), 'align': 'bottom'}
    idle = d / f'mannequin/render/idle-{design_facing(s)}.png'
    if s['person'] and not s['above'] and idle.exists():       # its anchor: as far from the feet as the mannequin's root is from its feet, standing so
        def feet(m):
            ys, xs = np.nonzero(m); lo = xs[ys >= ys.max() - 0.04 * (ys.max() - ys.min())]; return (lo.min() + lo.max()) / 2, ys.max() - ys.min()
        im_ = Image.open(idle).convert('RGBA'); (fi, hi), (fs, _) = feet(np.asarray(im_)[..., 3] > 128), feet(np.asarray(f)[..., 3] > 128)
        meta['anchor'] = [round(fs - (fi - im_.width / 2) * f.height / hi, 1), f.height]
    note(d, 'stand', meta)
    print(f'cut: {d / "out/stand.png"}  {f.size[0]}x{f.size[1]}')


def note(d, kind, meta):
    p = d / 'out/creature.json'; j = json.loads(p.read_text()) if p.exists() else {}; j[kind] = meta; p.write_text(json.dumps(j, indent=1))
    if (d / 'scale.txt').exists(): (d / 'scale.txt').unlink()      # (the one scale every picture once shared: each has its own now)


def cut(s, d, root, args):
    if s['above'] or s['pixel']:
        if (d / 'walk-guide.json').exists(): cut_grid(s, d)
    else:
        if (d / 'walk-drawn.png').exists(): cut_walk(s, d)
        if s['person'] and (d / 'design.png').exists(): cut_stand(s, d)
    for kind in s['sheets']:
        if (d / f'{kind}-drawn.png').exists(): cut_sheet(s, d, kind)
    for name in s['actions'] if s['pixel'] or s['above'] else cut_order(s):
        if s['above']:
            if (d / f'{name}-guide.json').exists() and any(act_drawn(d, name, x, 0).exists() for x in s['drawn']): cut_action_above(s, d, name)
        elif s['pixel']:
            if (d / f'{name}-guide.json').exists() and px_drawn(d, name, 'east', 0).exists(): cut_action_pixel(s, d, name)
        elif (d / f'{name}-drawn.png').exists(): cut_action(s, d, name)
    if s['sit'] and (d / 'sit-guide.json').exists() and (d / 'sit-drawn-0.png').exists(): cut_sit(s, d)
    game_json(s, d)


# ---- seen from above: an action in every facing, and the seated views --------------------------------------------------------------------
# (the user: the main character on the mannequin too - "the protagonist should be able to use the mannequin". The mannequin is rendered by charpipe.py
# in all eight facings, its actions and its seated pose too; what a character made over its own 3D model gets from them is drawn here on the mannequin:
# each facing's action as its walk is drawn, the seated views as charpipe.py's `sit --draw`, sized by the walk - and seat.py puts them on a chair)
FACES = {'south': "faces the viewer - a FRONT view: we see its face and its front",
         'south-east': "faces the LOWER RIGHT of the picture - a three-quarter FRONT view: we see its front and its right side",
         'east': "faces RIGHT - seen from its right side",
         'north-east': "faces the UPPER RIGHT, AWAY from the viewer - a three-quarter BACK view: we see its back and its right side, the back of its head",
         'north': "faces AWAY from the viewer - a BACK view: we see its back and the back of its head",
         'north-west': "faces the UPPER LEFT, AWAY from the viewer - a three-quarter BACK view: we see its back and its left side, the back of its head",
         'west': "faces LEFT - seen from its left side",
         'south-west': "faces the LOWER LEFT of the picture - a three-quarter FRONT view: we see its front and its left side"}


def act_guide(d, name, x, g):
    return d / f'{name}-guide-{x}-{g}.png'


def act_drawn(d, name, x, g):
    return d / f'{name}-drawn-{x}-{g}.png'


def walk_scale(d):
    """the walk's size, as cut from above (assemble): (game px a px of the mannequin's renders, how many times the bald mannequin's height the drawing is) - or stop"""
    j = json.loads((d / 'out/creature.json').read_text()) if (d / 'out/creature.json').exists() else {}
    m = j.get('mannequin')
    if not m: sys.exit('cut: the walk first - an action or a seated view seen from above is sized by the walk (`walk`, then this again)')
    return m['scale'], m['ratio']


def lay_out_action_above(s, d, name):
    """FREE: an action seen from above, a guide for each facing drawn - <name>-guide-<facing>-<sheet>.png, its moments at ONE scale for every facing, the ground under
    the figure at one point of every cell (as the walk's guides: lay_out_grid) -> <name>-guide.json"""
    a_ = s['actions'][name]; n = a_['frames']; SH = split_sheets(n, a_.get('per_sheet', s['per_sheet']))
    fr = {x: [Image.open(d / f'mannequin/render/{name}-{x}-{k}.png').convert('RGBA') for k in range(n)] for x in s['drawn']}
    W, H = next(iter(fr.values()))[0].size; ax, ay = anchor_of(d, (W, H)); bb = [f.getbbox() for v in fr.values() for f in v]
    half = max(max(ax - b[0], b[2] - ax) for b in bb); up = max(ay - b[1] for b in bb); dn = max(0.0, max(b[3] - ay for b in bb))
    _, _, cw, ch = cells(len(SH[0]))[0]; k = min((cw - 60) / (2 * half), (ch - 60) / (up + dn)); gx, gy = cw / 2, ch - 30 - dn * k
    for old in d.glob(f'{name}-guide-*-[0-9].png'): old.unlink()
    for x, frs in fr.items():
        for gi, idx in enumerate(SH):
            g = Image.new('RGB', SHEET, 'white')
            for j, (cx, cy, _, _) in zip(idx, cells(len(idx))):
                f = frs[j]; b = f.getbbox(); c = f.crop(b); c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS)
                g.paste(c, (cx + round(gx + (b[0] - ax) * k), cy + round(gy + (b[1] - ay) * k)), c)
            g.save(act_guide(d, name, x, gi))
    (d / f'{name}-guide.json').write_text(json.dumps({'n': n, 'view': 'above', 'per': len(SH[0]), 'sheets': SH, 'k': k, 'anchor': [gx, gy], 'drawn': s['drawn'],
                                                       'sword': (s['sword'] or {}).get('size')}))
    print(f'mannequin: action "{name}" - {d}/{name}-guide-<facing>-*.png: {n} moments in {len(fr)} facings. LOOK at them, then `action {name}`')


def above_action_prompt(s, d, name, x, idx, walk_ref, first=None, refs=None):
    """an action of ONE facing seen from above, drawn on its guide (image 1) as the design (image 2) - `walk_ref`: this facing's walk already drawn (image 3);
    `first`: the image number of this facing's first sheet of the action, already drawn (a move on two sheets)"""
    a_ = s['actions'][name]; n = len(idx); c_, r_ = GRID[n]; who = WHO[s['mannequin']]
    rows = f"in {r_} row{'s' if r_ > 1 else ''} of {c_} - {n} moments of one move: {a_['words']} - read left to right{', top row first' if r_ > 1 else ''}" + (f", the last {c_ * r_ - n} place{'s' if c_ * r_ - n > 1 else ''} left EMPTY - leave it white" if c_ * r_ > n else '')
    fw = ' '.join(f'FRAME {idx.index(int(k) - 1) + 1} (row {idx.index(int(k) - 1) // c_ + 1}, column {idx.index(int(k) - 1) % c_ + 1}): {w}'
                  for k, w in sorted((a_.get('frame_words') or {}).items(), key=lambda q: int(q[0])) if int(k) - 1 in idx)
    return (f"Image 1 is a POSE SHEET: a plain bald MANNEQUIN of a {who} shown {n} times, {rows}. It has no hair and no clothes - it shows only the pose and the VIEW; {EYES}. "
            f"It is seen by a game's camera from ABOVE, looking about {s['pitch']} degrees down - the top of the head and the shoulders show, the legs a little shortened. "
            f"As the move begins it {FACES[x]}; it turns only where the mannequin turns - each one faces exactly as its own mannequin faces, its face where that mannequin's "
            f"eyes are. Its {LIMBS_P}; the rest of it is grey. " + held_words(s, a_) +
            (refs_words(refs) if refs else "Image 2 is a character of a game, drawn standing - it shows WHO it is, not the view. ")
            + (f"Image {walk_ref} is this same character already drawn from THIS SAME VIEW, walking: how it looks from this side - its face or the back of its head, the back of "
               "its clothes and hair where they show - exactly so here. " if walk_ref else '') +
            f"Draw the character {n} times - one in place of each mannequin, at that mannequin's place and size on the sheet, in exactly that mannequin's pose AND seen "
            "exactly as the mannequin is seen: from the same height above, turned the same way. " + pose_words(s) +
            "On it, the character of image 2 with its own head and face, hair, clothes and everything it wears, turned to this view"
            + ('. ' + STILL_CLOTH if legs_still(d, name) else '; hair and loose cloth swing with the move. ') +
            f"It is the same character in all {n}: the same face, hair, clothes and colours, the same drawing style and line as image 2, the same size. NOTHING of the "
            f"mannequin shows: none of its {MARKS}, no bald head, no bare body (its black dots become the character's own eyes, as image 2 has them). Each one whole, none "
            "touching another or the sheet's edge. Plain pure white background: no ground, no shadow, no lines, no numbers, no text."
            + (f" Image {first} is the FIRST sheet of this same move in this same view, already drawn: the character exactly as it must look - the same face, hair, clothes "
               f"and colours, the same size. The mannequins on THIS sheet are OTHER moments of the move, in between image {first}'s: draw them in THIS sheet's poses (image 1)." if first else '')
            + (' ' + fw if fw else ''))


def action_above(s, d, root, args, name):
    """PAID (~$0.07 a sheet): an action seen from above, each facing drawn on its guide - the design's facing first; `--only south-east,east` for some -> out/<name>-<facing>.png"""
    gj, ds = d / f'{name}-guide.json', d / 'design.png'
    info = json.loads(gj.read_text()) if gj.exists() else {}
    if info.get('view') != 'above': sys.exit(f'action: `mannequin` first - it renders "{name}" on the mannequin in every facing and lays out its guides')
    if info['n'] != s['actions'][name]['frames'] or not set(s['drawn']) <= set(info['drawn']) or info.get('sword') != (s['sword'] or {}).get('size'):
        sys.exit(f'action: {name}\'s guides were laid out for {info["n"]} frames of {", ".join(info["drawn"])} - run `mannequin` again (free) for the spec as it is')
    if not ds.exists(): sys.exit('action: `design` first')
    only = args.only.split(',') if args.only else s['drawn']; bad = [x for x in only if x not in s['drawn']]
    if bad: sys.exit(f'action: --only {",".join(bad)} - the facings drawn here are {", ".join(s["drawn"])}')
    front = design_facing(s); only = sorted(only, key=lambda x: x != front)
    SH = info['sheets']; jobs = [(x, g) for x in only for g in range(len(SH)) if args.again or not act_drawn(d, name, x, g).exists()]
    if not jobs: cut_action_above(s, d, name); return game_json(s, d)
    if not CP.gate(args, f'action {name}: {len(jobs)} OpenAI picture{"s" if len(jobs) > 1 else ""}, about ${sum(0.07 + 0.02 * (g > 0) for _, g in jobs):.2f} - '
                         + ', '.join(x + (f' sheet {g + 1}' if len(SH) > 1 else '') for x, g in jobs)): return
    spent = 0.0
    for x, g in jobs:
        wr = drawn_path(s, d, x, 0) if drawn_path(s, d, x, 0).exists() else None; refs = refs_for(s, d, x) if turn_views(d) else None
        imgs = [act_guide(d, name, x, g)] + ([f for f, _ in refs] if refs else [ds]) + ([wr] if wr else []); wi = len(imgs) if wr else None
        if g: imgs.append(act_drawn(d, name, x, 0))
        P = above_action_prompt(s, d, name, x, SH[g], wi, len(imgs) if g else None, refs); out = act_drawn(d, name, x, g)
        out.with_name(out.stem.replace('drawn', 'prompt') + '.txt').write_text(P); c = draw(f'action {name} {x}', P, imgs, out, f'{SHEET[0]}x{SHEET[1]}'); spent += c
        print(f'action: {out}  ${c:.2f}')
    print(f'action: ${spent:.2f} spent'); cut_action_above(s, d, name); game_json(s, d)


def even_heads_move(frames, arms, gms, k, chin=None):
    """even_heads for a move, only where the head can be measured: a frame whose mannequin holds an arm up by its head (a guard's stance, a punch, a
    fist by the face - the guide's red or blue in the top fifth of the figure) keeps its head as drawn - measured there, the fist was taken for more
    head and the head made 0.9 times as big; with the arms taken out instead, the head lost its sides and came out 1.25. At most 8 % either way"""
    near = []
    for am, gm in zip(arms, gms):
        ys = np.nonzero(gm.any(1))[0]; P = (am.shape[0] - gm.shape[0]) // 2; top = P + ys[0]; band = am[max(0, top - 4):top + round(0.2 * np.ptp(ys))]
        near.append(bool(band.any()))
    fs, hk = even_heads(frames, k, chin)
    hk = [1.0 if nr else float(np.clip(c, 0.92, 1.08)) for c, nr in zip(hk, near)]
    return [CL.rescale_head(f, c, NECK, chin=chin) if abs(c - 1) >= 0.004 else f for f, c in zip(frames, hk)], hk


def cut_action_above(s, d, name):
    """FREE: each facing's drawn action cut by its guide's cells, a person's frame moved across to put its head over the mannequin's (its feet, in a move whose legs
    stand still), down to put its lowest point on the mannequin's (at most 4 % of its height); each sheet's figures brought to the WALK's size (each picture is drawn
    at a size of its own: measured against the mannequin in it); a person's heads evened over the move and over the facings; every facing on ONE cell, the ground
    under the mannequin's root its anchor -> out/<name>-<facing>.png, creature.json[name]"""
    info = json.loads((d / f'{name}-guide.json').read_text()); n = info['n']; SH = info['sheets']; gx, gy = info['anchor']; ka = info['k']; P = HEAD_MAX; a_ = s['actions'][name]
    M, R = walk_scale(d); still = bool(s['person'] and legs_still(d, name))
    got = [x for x in s['drawn'] if all(act_drawn(d, name, x, g).exists() for g in range(len(SH)))]
    if not got: return print(f'cut: action "{name}" - no facing drawn yet (`action {name}`)')
    front = design_facing(s) if design_facing(s) in got else got[0]; got = [front] + [x for x in got if x != front]
    out, T, OV, gms_, ARMS = {}, {}, {}, {}, {}
    for x in got:
        fs, t, ov, gms, hc, arms = [None] * n, [None] * n, [None] * n, [None] * n, [], [None] * n
        for gi, idx in enumerate(SH):
            src = act_drawn(d, name, x, gi); im = Image.open(src).convert('RGB'); im = im if im.size == SHEET else im.resize(SHEET, Image.LANCZOS)
            guide = Image.open(act_guide(d, name, x, gi)).convert('RGB'); rr = []
            for i, (cx, cy, cw, ch) in enumerate(cells(len(idx))):
                j = idx[i]; c, m = figure_in_cell(src, im, (cx, cy, cw, ch), i, len(idx), f'`action {name} --only {x} --again`'); gq = np.asarray(guide.crop((cx, cy, cx + cw, cy + ch))); gm = gq.min(2) < 245
                dx = (feet_dx(gm, m, P) if still else head_dx(gm, m, P)) if s['person'] else 0
                gys, mys = np.nonzero(gm.any(1))[0], np.nonzero(m.any(1))[0]; dy = int(np.clip(gys.max() - mys.max(), -0.04 * np.ptp(gys), 0.04 * np.ptp(gys)))
                w = Image.new('RGBA', (cw + 2 * P, ch + 2 * P), (0, 0, 0, 0)); w.paste(cut_out(c, m), (P + dx, P + dy)); fs[j] = w; gms[j] = gm
                m2 = np.asarray(w)[P:P + ch, P:P + cw, 3] > 128; ov[j] = round(float((m2 & gm).sum() / max(1, (m2 | gm).sum())), 2)
                gi_ = gq.astype(int); am = np.zeros((ch + 2 * P, cw + 2 * P), bool)          # (its arms - red and blue - where the mannequin has them)
                am[P:P + ch, P:P + cw] = ((gi_[..., 0] > gi_[..., 1] + 60) & (gi_[..., 0] > gi_[..., 2] + 60)) | ((gi_[..., 2] > gi_[..., 0] + 60) & (gi_[..., 2] > gi_[..., 1] + 25)); arms[j] = am
                if s['sword'] and a_.get('hold', True) is True: hc.append(held_cover(gq, m2, max(2, round(0.012 * np.ptp(gys)))))
                rr.append(np.ptp(mys) / max(1, np.ptp(gys)))
            r = float(np.median(rr))          # (this picture's own size against the mannequin in it - each sheet its own)
            for j in idx: t[j] = M * R / (r * ka)
        out[x] = [(f, (gx + P, gy + P)) for f in fs]; T[x] = t; OV[x] = ov; gms_[x] = gms; ARMS[x] = arms
        low_overlap(s, f'{name} {x}', ov, f'`action {name} --only {x} --again`')
        if hc: say_held(f'{name} {x}', hc, f'`action {name} --only {x} --again`')
    if s['person']:
        # the neck under the chin, the chin's height measured on THIS move's frames (a walk's soles are lower mid-stride than a standing pose's)
        CHIN.clear(); CHIN.update(CL.chin_shares({x: [f for f, _ in fl] for x, fl in out.items()}))
        for x in out:
            fs, hk = even_heads_move([f for f, _ in out[x]], ARMS[x], gms_[x], [v / T[x][0] for v in T[x]], CHIN.get(x)); out[x] = [(f, (gx + P, gy + P)) for f in fs]
            if max(hk) - min(hk) > 0.02: print(f'  {name} {x}: heads evened - each made {[round(float(c), 2) for c in hk]} times as big')
    if s['person'] and len(out) > 1: heads_over_facings(s, d, info, out, gms_)
    tk = a_.get('take')          # ("take": [k, ...] - only those of the drawn frames kept, in that order)
    keep = [int(i) for i in tk if 0 <= int(i) < n] if tk else list(range(n))
    L = {}
    for x, fl in out.items():
        L[x] = []
        for i in keep:
            img, (ax, ay) = fl[i]; tt = T[x][i]; img = img.resize((max(1, round(img.width * tt)), max(1, round(img.height * tt))), Image.LANCZOS); ax, ay = ax * tt, ay * tt
            b = img.getbbox(); L[x].append((img.crop(b), ax - b[0], ay - b[1]))
    half = max(max(ax, c.width - ax) for v in L.values() for c, ax, _ in v); up = max(ay for v in L.values() for _, _, ay in v)
    dn = max(c.height - ay for v in L.values() for c, _, ay in v); cw, ch = int(np.ceil(2 * half)) + 4, int(np.ceil(up + dn)) + 4; A = (cw / 2, up + 2); files = {}
    for x in s['dirs']:
        src = x if x in L else CP.PAIR.get(x) if x in s['mirrored'] and CP.PAIR.get(x) in L else None
        if src is None: continue
        strip = Image.new('RGBA', (cw * len(keep), ch), (0, 0, 0, 0))
        for i, (c, ax, ay) in enumerate(L[src]):
            if src != x: c = c.transpose(Image.FLIP_LEFT_RIGHT); ax = c.width - ax
            strip.alpha_composite(c, (i * cw + round(A[0] - ax), round(A[1] - ay)))
        strip.save(d / f'out/{name}-{x}.png', optimize=True)
        files[x] = {'file': f'{name}-{x}.png', 'render_scale': [round(float(ka * T[src][i]), 6) for i in keep], 'render_frames': keep, **({'flipped_from': src} if src != x else {})}
    note(d, name, {'cell': [cw, ch], 'n': len(keep), 'align': 'anchor', 'anchor': [round(A[0], 1), round(A[1], 1)], 'fps': a_['fps'], 'loop': a_['loop'],
                   'facings': files, 'overlap': OV})
    print(f'cut: {d}/out/{name}-<facing>.png  cell {cw}x{ch}, {len(keep)} frames, {len(files)} facings' + (f' (frames {[i + 1 for i in keep]} of {n})' if tk else ''))


def sit_render(s, d, spec):
    """FREE: the mannequin bent into sitting in all eight facings (charpipe.py sit: render/sit-<facing>.png, its 3D shadow, each pixel's height, sit.json - the
    seat's point and height), then laid out as the sheets the seated views are drawn on: four facings a sheet -> sit-guide-<sheet>.png, sit-guide.json"""
    R = d / 'mannequin/render'; rj = R / 'render.json'; sj = R / 'sit.json'
    if not sj.exists() or sj.stat().st_mtime < rj.stat().st_mtime:          # (rendered again with the mannequin)
        r = subprocess.run([sys.executable, str(HERE / 'charpipe.py'), 'sit', str(spec)], capture_output=True, text=True)
        if r.returncode: sys.exit('mannequin: the seated renders (charpipe.py sit) failed:\n' + (r.stdout + r.stderr)[-600:])
        j = json.loads(sj.read_text()); j['_']['height_m'] = HEIGHT_M[s['mannequin']]; sj.write_text(json.dumps(j, indent=1))          # (seat.py's standing height)
    xs = s['drawn']; groups = [xs[i:i + 4] for i in range(0, len(xs), 4)]
    fr = {x: Image.open(R / f'sit-{x}.png').convert('RGBA') for x in xs}; bb = [f.getbbox() for f in fr.values()]
    x0, y0, x1, y1 = min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb)
    _, _, cw, ch = cells(4)[0]; k = min((cw - 40) / (x1 - x0), (ch - 120) / (y1 - y0)); off = [(cw - round((x1 - x0) * k)) // 2, ch - 60 - round((y1 - y0) * k)]
    for old in d.glob('sit-guide-*.png'): old.unlink()
    for gi, grp in enumerate(groups):
        g = Image.new('RGB', SHEET, 'white')
        for (cx, cy, _, _), x in zip(cells(4), grp):
            c = fr[x].crop((x0, y0, x1, y1)); c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS); g.paste(c, (cx + off[0], cy + off[1]), c)
        g.save(d / f'sit-guide-{gi}.png')
    (d / 'sit-guide.json').write_text(json.dumps({'groups': groups, 'k': k, 'box': [x0, y0, x1, y1], 'off': off, 'size': list(fr[xs[0]].size)}))
    print(f'mannequin: seated - {d}/sit-guide-*.png ({len(groups)} sheet{"s" if len(groups) > 1 else ""} of the mannequin sitting on nothing, four facings a sheet). '
          'After the walk: `sit` (PAID) draws them')


# WHICH WAY EACH SEATED HEAD LOOKS, said in the picture's own directions: given the south-east walk beside it, the south-west sitter came back with his
# body and knees to the lower left and his face turned to the right (the user: "where is he looking? the head is strange")
SIT_HEAD = {'south': "the face straight toward the viewer",
            'south-east': "the face turned to the LOWER RIGHT, the way the knees point - a three-quarter view of the face, NOT turned to the left",
            'east': "the face in profile looking RIGHT, the way the knees point",
            'north-east': "the BACK of the head and the hair - NO face; the head turned to the UPPER RIGHT with the body",
            'north': "the BACK of the head and the hair - NO face",
            'north-west': "the BACK of the head and the hair - NO face; the head turned to the UPPER LEFT with the body",
            'west': "the face in profile looking LEFT, the way the knees point",
            'south-west': "the face turned to the LOWER LEFT, the way the knees point - a three-quarter view of the face, NOT turned to the right"}


def sit_prompt(s, grp, walk_ref, first=None, turn=False, face=False):
    who = WHO[s['mannequin']]; places = '; '.join(f'place {i + 1}: it {FACES[x]}' for i, x in enumerate(grp))
    heads = '; '.join(f'place {i + 1}: {SIT_HEAD[x]}' for i, x in enumerate(grp))
    return (f"Image 1 is a SHEET of 4 places side by side. In {'each' if len(grp) == 4 else f'the first {len(grp)}'} a plain bald MANNEQUIN of a {who} is SITTING - as on a chair "
            f"or a bench that is not drawn (it will be the game's own) - each turned another way, seen by a game's camera from ABOVE, looking about {s['pitch']} degrees down: "
            f"{places}." + (f" The other place{'s are' if 4 - len(grp) > 1 else ' is'} EMPTY - leave {'them' if 4 - len(grp) > 1 else 'it'} white." if len(grp) < 4 else '') +
            f" It has no hair and no clothes - it shows only the pose and the view; {EYES}. Its {LIMBS_P}; the rest of it is grey. "
            + ("Images 2, 3 and 4 are the character standing, seen by the same camera from the FRONT, from its SIDE and from BEHIND: WHO it is and how it looks from "
               "each side - NOT the pose, NOT which way anyone here faces. " + ("Image 5 is its FACE close up - the face exactly so. " if face else '') if turn else
               "Image 2 is a character of a game, drawn standing - it shows WHO it is, not the view or the pose. "
               + ("Image 3 is this same character already drawn in the game, walking: exactly the same person - it shows WHO only, NOT which way anyone here "
                  "faces. " if walk_ref else '')) +
            "Draw the character in place of each mannequin, at that mannequin's place and size, SITTING in exactly that mannequin's pose AND seen exactly as the mannequin "
            "is seen: from the same height above, turned the same way - the thighs level, the knees bent, the feet where the mannequin's feet are, the head, the shoulders and "
            "the hips where its are; the hands resting on the thighs or the lap, relaxed (where the mannequin holds a hand in the air, bring it down onto the thigh). The body "
            "under the clothes IS the mannequin's. On it, the character of image 2 with its own head and face, hair, clothes and everything it wears, turned to this view; a "
            "skirt or a coat lies over the thighs and hangs at the seat's edge as cloth does on someone sitting. NO chair, NO seat, NO bench, nothing under or behind them. "
            f"The same character in all {len(grp)}: the same face, hair, clothes and colours, the same drawing style and line as image 2, the same size. NOTHING of the "
            f"mannequin shows: none of its {MARKS}, no bald head, no bare body. Each one whole, none touching another or the sheet's edge. Plain pure white background: no "
            "ground, no shadow, no lines, no numbers, no text. THE HEADS - each turned the SAME way as its mannequin's head and knees, as its black dot eyes "
            f"show, never the other way: {heads}."
            + (f" Image {first} is this same character's other seated views, already drawn: exactly the same person (each place here faces its own way)." if first else ''))


def sit(s, d, root, args):
    """PAID (~$0.08 a sheet of four facings): the seated views drawn on the mannequin sitting -> frames/sit-<facing>.png (on the seated render's canvas, as seat.py
    reads them), out/sit-<facing>.png and "sit" in out/character.json"""
    if not s['sit']: sys.exit('sit: the spec has no "sit" - add "sit": true (a person seen from above), run `mannequin` again (free), then `sit`')
    gj, ds = d / 'sit-guide.json', d / 'design.png'
    if not gj.exists(): sys.exit('sit: `mannequin` first - it renders the mannequin sitting and lays out sit-guide-*.png')
    if not ds.exists(): sys.exit('sit: `design` first')
    info = json.loads(gj.read_text())
    if info['groups'] != [s['drawn'][i:i + 4] for i in range(0, len(s['drawn']), 4)]: sys.exit('sit: the seated guides were laid out for other facings - run `mannequin` again (free)')
    jobs = [g for g in range(len(info['groups'])) if args.again or not (d / f'sit-drawn-{g}.png').exists()]
    if not jobs: cut_sit(s, d); return game_json(s, d)
    if not CP.gate(args, f'sit: {len(jobs)} OpenAI picture{"s" if len(jobs) > 1 else ""} of four seated facings, about ${0.08 * len(jobs):.2f}'): return
    wr = drawn_path(s, d, design_facing(s), 0); wr = wr if wr.exists() else None; spent = 0.0
    for g in jobs:
        prev = g and (d / 'sit-drawn-0.png').exists(); T = turn_views(d)
        if T: imgs = [d / f'sit-guide-{g}.png'] + [T[v] for v in TURN] + ([Path(s['face'])] if s.get('face') else [])          # (the turnaround's three views)
        else: imgs = [d / f'sit-guide-{g}.png', ds] + ([wr] if wr else [])
        imgs += [d / 'sit-drawn-0.png'] if prev else []
        P = sit_prompt(s, info['groups'][g], wr, len(imgs) if prev else None, bool(T), bool(s.get('face'))); out = d / f'sit-drawn-{g}.png'
        (d / f'sit-prompt-{g}.txt').write_text(P); c = draw('sit', P, imgs, out, f'{SHEET[0]}x{SHEET[1]}'); spent += c; print(f'sit: {out}  ${c:.2f}')
    print(f'sit: ${spent:.2f} spent'); cut_sit(s, d); game_json(s, d)


def cut_sit(s, d):
    """FREE: each seated view cut from its cell, its head over the mannequin's and its feet on the mannequin's, made the walk's size about the seat - the drawing's height
    the seated mannequin's plus what the walk's drawing adds to the bald mannequin standing (hair, a hat) - and put back on the seated render's canvas:
    frames/sit-<facing>.png, as seat.py reads them (a facing flipped from its pair: the pair's, flipped - the mannequin's renders of the two are each other's mirror)"""
    info = json.loads((d / 'sit-guide.json').read_text()); k = info['k']; x0, y0 = info['box'][:2]; ox, oy = info['off']; S = info['size']; P = HEAD_MAX
    M, R = walk_scale(d); Rd = d / 'mannequin/render'; seats = json.loads((Rd / 'sit.json').read_text())
    ib = Image.open(Rd / f'idle-{design_facing(s)}.png').getbbox(); Hs = ib[3] - ib[1]          # (the mannequin standing, render px)
    (d / 'frames').mkdir(exist_ok=True); done = {}
    for gi, grp in enumerate(info['groups']):
        src = d / f'sit-drawn-{gi}.png'
        if not src.exists(): continue
        im = Image.open(src).convert('RGB'); im = im if im.size == SHEET else im.resize(SHEET, Image.LANCZOS); guide = Image.open(d / f'sit-guide-{gi}.png').convert('RGB'); cut, rr = {}, []
        for i, ((cx, cy, cw, ch), x) in enumerate(zip(cells(4), grp)):
            c, m = figure_in_cell(src, im, (cx, cy, cw, ch), i, 4, '`sit --again`'); gm = np.asarray(guide.crop((cx, cy, cx + cw, cy + ch))).min(2) < 245
            dx = head_dx(gm, m, P); gys, mys = np.nonzero(gm.any(1))[0], np.nonzero(m.any(1))[0]; dy = int(np.clip(gys.max() - mys.max(), -0.04 * np.ptp(gys), 0.04 * np.ptp(gys)))
            w = Image.new('RGBA', (cw + 2 * P, ch + 2 * P), (0, 0, 0, 0)); w.paste(cut_out(c, m), (P + dx, P + dy))
            m2 = np.asarray(w)[P:P + ch, P:P + cw, 3] > 128; iou = round(float((m2 & gm).sum() / max(1, (m2 | gm).sum())), 2)
            cut[x] = (w, iou, np.ptp(gys) / k); rr.append(np.ptp(mys) / max(1, np.ptp(gys)))
        r = float(np.median(rr))          # (this sheet's own size against the mannequin in it)
        for x, (w, iou, hsit) in cut.items():
            z = (hsit + (R - 1) * Hs) / (r * hsit) / k          # px of the cut -> render px: the drawing the seated mannequin's height plus the walk's hair and clothes
            sx, sy = seats[x]['seat'][0] * S[0], seats[x]['seat'][1] * S[1]; ws = (P + ox + (sx - x0) * k, P + oy + (sy - y0) * k)          # the seat: on the render, on the cut
            w2 = w.resize((max(1, round(w.width * z)), max(1, round(w.height * z))), Image.LANCZOS); f = Image.new('RGBA', tuple(S), (0, 0, 0, 0))
            f.paste(w2, (round(sx - ws[0] * z), round(sy - ws[1] * z)), w2); f.save(d / f'frames/sit-{x}.png'); done[x] = iou
    for x in s['mirrored']:
        p = CP.PAIR.get(x)
        if p in done: Image.open(d / f'frames/sit-{p}.png').transpose(Image.FLIP_LEFT_RIGHT).save(d / f'frames/sit-{x}.png'); done[x] = done[p]
    if not done: return print('cut: seated - nothing drawn yet (`sit`)')
    low = [x for x, v in done.items() if v < s['redo_below']]
    print(f'cut: seated - {d}/frames/sit-<facing>.png, overlap with the mannequin {done}' + (f' - LOW: {", ".join(low)}: LOOK; `sit --again` (PAID)' if low else ''))


# ---- what charpipe.py's `finish` does for a character drawn over its own 3D model, done for one drawn on the mannequin ---------------------------
# (the user: "what else does the 3D get that the mannequin does not?" - its shadows, the engines' files for every view, the held thing checked
# against the 3D, the heads alike over the facings)

def cast(mask, a, b, gy, sub=2):
    """every pixel of `mask` thrown onto the ground: as high above the ground line `gy` as it is (picture px), its shadow `a` times that across
    and `b` times that up the picture -> a mask of the same size"""
    ys, xs = np.nonzero(mask); H, W = mask.shape; out = np.zeros((H, W), bool); off = np.linspace(-0.5, 0.5, sub) if sub > 1 else [0.0]
    for dy in off:
        for dx in off:
            h = gy - (ys + dy); tx = np.round(xs + dx + a * h).astype(int); ty = np.round(gy - b * h).astype(int); ok = (tx >= 0) & (tx < W) & (ty >= 0) & (ty < H)
            out[ty[ok], tx[ok]] = True
    return out


def shadow_fit(d, x):
    """THE LIGHT, READ OFF THE MANNEQUIN: how its 3D shadow (charpipe.py's render, walk-<facing>-<k>-s.png) lies against it - each point's shadow
    `a` times its height above the ground across the picture and `b` times up it - fitted on four of its walk's frames (the shadows' overlap,
    the body left out of both). A drawn frame is then cast the same way: a shadow of the drawing's own shape (the coat, the hair, the umbrella),
    falling as the 3D light falls. (The mannequin's own shadow is of a bald grey figure; the rain girl's fitted cast covered her 3D shadow
    0.62 - the legs' shadows part in 3D, not in a silhouette.) Kept in mannequin/render/shadow-fit.json -> [a, b, overlap] or None"""
    R = d / 'mannequin/render'; cf = R / 'shadow-fit.json'; c = json.loads(cf.read_text()) if cf.exists() else {}
    if c and (R / 'render.json').exists() and (R / 'render.json').stat().st_mtime > cf.stat().st_mtime: c = {}     # (read again after the mannequin is rendered anew: another pitch, another light - a review, 2026-11-29)
    if x in c: return c[x]
    ks = [k for k in (0, 2, 4, 6) if (R / f'walk-{x}-{k}.png').exists() and (R / f'walk-{x}-{k}-s.png').exists()]
    if not ks: return None
    r = json.loads((R / 'render.json').read_text()); data = []
    for k in ks:
        M = np.asarray(Image.open(R / f'walk-{x}-{k}.png').convert('RGBA'))[..., 3] > 128; S = np.asarray(Image.open(R / f'walk-{x}-{k}-s.png').convert('RGBA'))[..., 3] > 100
        gy = M.shape[0] / 2 + (r['footY'] - 0.5) * (r.get('px') or M.shape[0]); data.append((M[::4, ::4], (S & ~M)[::4, ::4], gy / 4))
    def score(a_, b_):
        return float(np.mean([((cast(M, a_, b_, gy, 1) & ~M) & S).sum() / max(1, ((cast(M, a_, b_, gy, 1) & ~M) | S).sum()) for M, S, gy in data]))
    best = max((score(a_, b_), a_, b_) for a_ in np.arange(-2.5, 2.51, 0.1) for b_ in np.arange(-1.2, 1.21, 0.1))
    best = max((score(a_, b_), a_, b_) for a_ in np.arange(best[1] - 0.1, best[1] + 0.101, 0.025) for b_ in np.arange(best[2] - 0.1, best[2] + 0.101, 0.025))
    # (no light to read - a side view's camera at the ground's level, whose 3D shadow is no more than a line at the feet, as charpipe.py casts none there:
    # its fit came out at the end of the search with nothing matched, and threw a long shadow up behind the rain girl)
    c[x] = [round(float(best[1]), 3), round(float(best[2]), 3), round(float(best[0]), 3)] if best[0] >= 0.25 else None
    cf.write_text(json.dumps(c)); return c[x]


SUN_DISC = 4.5                                # seen from above: the sun's radius (degrees; a sun 9 degrees across) the mannequin's 3D shadow is rendered from - the figure's shadow
                                              # (the user: "render the mannequin's shadow with a bigger light, and use that" - 4.5; the real sun is 0.27)
SHADOW_SOFT = 0.04                            # the light's size the drawing's shadow is cast from (cast_soft): 0 a hard edge, 0.12 a blur at its far end (the user: "too big")


def cast_soft(mask, a, b, gy, k, n=24):
    """`cast` from a BIG light (the user: "a bigger light, the shadow spreading - would it not look natural?"): the light's direction moved over a
    disc `k` wide (a sunflower of n points) and the casts averaged - sharp where the shadow leaves the feet, spreading the higher what casts it,
    as a light with a size does (render_char.html's 3D shadow does the same with its sun disc and the sky). -> a float mask 0..1"""
    g = np.pi * (3 - np.sqrt(5)); acc = np.zeros(mask.shape, float)
    for i in range(n):
        r = np.sqrt((i + 0.5) / n); acc += cast(mask, a + k * r * np.cos(i * g), b + k * r * np.sin(i * g), gy, 1)
    return acc / n


def frame_shadow(img, anchor, fit, crisp, soft=SHADOW_SOFT, ren=None):
    """the shadow under a drawn frame, its feet on the anchor's ground -> (an RGBA picture, its offset from the frame's top-left) or None.
    THE MANNEQUIN'S OWN 3D SHADOW (`ren`: (its shadow picture, the ground's height in that picture, frame px a render px) - rendered from a sun
    `"sun_disc"` in radius, 4.5 degrees): laid under the drawing by the cut's own scale, its ground on the anchor. From the big sun it is sharp at
    the feet and spreads soft further out, and a cloak or the hair, not on the bald mannequin, sit inside its softness (the user: "render the
    mannequin's shadow with a bigger light and use that"). Without one (no 3D shadow rendered for that facing), the drawing
    cast as the light falls (`fit`, cast_soft) - a facing flipped from its pair uses its own facing's 3D shadow, rendered with the other seven. Pixel art's cut at half: crisp"""
    A = np.asarray(img.convert('RGBA'))[..., 3] > 128
    if not A.any(): return None
    H, W = A.shape; top = np.nonzero(A.any(1))[0][0]; h = max(1.0, anchor[1] - top)
    if ren is not None:
        sh, gy_r, k = ren; w_, h_ = max(1, round(sh.width * k)), max(1, round(sh.height * k)); r_ = sh.resize((w_, h_), Image.BOX if crisp else Image.LANCZOS)
        S = np.asarray(r_)[..., 3] / 255.0; ox, oy = round(anchor[0] - sh.width / 2 * k), round(anchor[1] - gy_r * k)
    else:
        if not fit: return None
        a_, b_ = fit[0], fit[1]; m = int(np.ceil((max(abs(a_), abs(b_), 0.3) + soft) * h)) + 6; big = np.zeros((H + 2 * m, W + 2 * m), bool); big[m:m + H, m:m + W] = A
        S = cast_soft(big, a_, b_, anchor[1] + m, soft) if soft else ndimage.binary_closing(cast(big, a_, b_, anchor[1] + m, 3), iterations=1).astype(float); ox = oy = -m
    if crisp:          # (cut at half, and the specks of a soft shadow's faint edge left by that - 1-3 sprite px off by the feet - taken away)
        S = S >= 0.5; lab, n_ = ndimage.label(S)
        if n_: sz = ndimage.sum(np.ones_like(lab), lab, range(1, n_ + 1)); keep = np.zeros(n_ + 1, bool); keep[1:] = sz >= 4; S = keep[lab]
        S = S.astype(float)
    ys, xs = np.nonzero(S > 0.03)
    if not len(ys): return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; al = Image.fromarray((np.clip(S[y0:y1, x0:x1], 0, 1) * 255).astype(np.uint8))
    out = Image.new('RGBA', al.size, (0, 0, 0, 0)); out.putalpha(al); return out, [int(x0 + ox), int(y0 + oy)]


def held_cover(guide, drawn, tol):
    """THE HELD THING WHERE THE 3D HAS IT (charpipe.py's held_cover, on the mannequin): of the magenta stick in the guide (its part off the body),
    the share the drawing covers - `guide` an RGB array, `drawn` a mask, both in the same place and scale; `tol` px of slack (a thin thing drawn a few
    degrees off misses the stick's pixels though it is right; one pointing the same way within 25 degrees from the same side of the body counts).
    1.0 when too little of the stick shows off the body to judge"""
    g = guide.astype(int); stick = (g[..., 0] > 150) & (g[..., 2] > 150) & (g[..., 1] < 110); body = (g.min(2) < 245) & ~stick
    B = ndimage.binary_dilation(body, iterations=max(1, tol)); out = stick & ~B
    if out.sum() < max(12, 6 * tol): return 1.0
    # (the drawing a little off the stick's place counts: within 6 % of the figure's height either way - a knight's sword longer than the stick,
    # the hand drawn a few px aside of the mannequin's, every frame of the rain girl's cuts was named though each pointed as the 3D's)
    D = ndimage.binary_dilation(drawn, iterations=max(1, tol)); ys, xs = np.nonzero(out); H, W = D.shape
    bh = np.nonzero((body | stick).any(1))[0]; S = max(1, round(0.06 * (bh[-1] - bh[0]))); st = max(1, S // 6); cov = 0.0
    for dy in range(-S, S + 1, st):
        for dx in range(-S, S + 1, st):
            y, x = ys + dy, xs + dx; ok = (y >= 0) & (y < H) & (x >= 0) & (x < W); cov = max(cov, float(D[y[ok], x[ok]].sum() / len(ys)))
    if cov < 0.5:
        off = drawn & ~ndimage.binary_dilation(body, iterations=2 * max(1, tol)); lab, n_ = ndimage.label(off)
        if n_:
            big = lab == (1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n_ + 1)))))
            if big.sum() >= 0.4 * out.sum():
                def axis(m):
                    ys, xs = np.nonzero(m); c = np.array([xs.mean(), ys.mean()]); u = np.linalg.svd(np.stack([xs - c[0], ys - c[1]]), full_matrices=False)[0][:, 0]; return c, u
                (cr, vr), (cd, vd) = axis(out), axis(big); ys, xs = np.nonzero(body); bc = np.array([xs.mean(), ys.mean()])
                if abs(float(vr @ vd)) > np.cos(np.radians(25)) and float((cr - bc) @ (cd - bc)) > 0: cov = max(cov, 0.5)
    return round(cov, 2)


def say_held(what, covs, again):
    """the held thing's check, said: the frames drawing it away from where the 3D has it"""
    bad = [i + 1 for i, c in enumerate(covs) if c < 0.5]
    print(f'  {what}: the held thing where the 3D has it - {covs}' + (f' - NOT in frame{"s" if len(bad) > 1 else ""} {bad}: LOOK; {again} (PAID)' if bad else ''))


def heads_over_facings(s, d, info, out_frames, guides):
    """A PERSON'S HEAD ONE SIZE IN EVERY FACING (charpipe.py's even_heads, on the mannequin): each facing's head against the mannequin's in the same
    frames (the square root of the area in the band under the crown, heights matched - hair makes it more than the bald mannequin's in every facing
    alike), brought to the facings' middle, at most 10 %. -> {facing: factor} applied"""
    def area(m):          # (from the crown - CL._figure leaves out what stands up off the head: bunny ears, a hat's crown - as the bald mannequin has none)
        t, H = CL._figure(np.dstack([np.zeros(m.shape + (3,)), m * 255.0])); return m[t:t + int(0.13 * H)].sum(), H
    r = {}
    for x, fl in out_frames.items():
        v = []
        for (f, _), gm in zip(fl, guides[x]):
            am, hm = area(np.asarray(f)[..., 3] > 100); ag, hg = area(gm); v.append(np.sqrt(am / max(ag, 1)) * hg / max(hm, 1))
        r[x] = float(np.median(v))
    if len(r) < 2: return {}
    mid = float(np.median(list(r.values()))); fix = {x: float(np.clip(mid / v, 0.9, 1.1)) for x, v in r.items() if abs(mid / v - 1) > 0.02}
    for x, c in fix.items(): out_frames[x] = [(CL.rescale_head(f, c, NECK, chin=CHIN.get(x)), a_) for f, a_ in out_frames[x]]
    if fix: print('  heads to one size over the facings: ' + ', '.join(f'{x} x{c:.2f}' for x, c in fix.items()))
    return fix


def idle_from_action(s, o, meta):
    """THE STANDING STILL, DRAWN (seen from above): the walk's paused frame has a foot up - the user: "the standing pose is not used when she stands".
    With an action named as the spec's "idle_from" (default "stand": both feet down, arms at the sides - `"actions": {"stand": {"between": ["idle",
    "idle"], "frames": 3, "words": "standing still, relaxed, both feet on the ground, arms at the sides"}}`), its middle frame is laid on the walk's
    cell by the anchors -> out/idle-<facing>.png, the idle (and its shadow) in character.json. Made again on every export, so bodyedit.py's save (which
    runs this) no longer drops it. bodyedit.py lists each as a move of its own ("idle-<facing>", its changes in out/idle-<facing>-edits.json); and a
    change of shape made on the facing's walk for every frame (a box, a polygon, the whole size - not an erasing, which is a frame's own) is laid on
    its standing picture too, unless the change says "idle": false"""
    import bodyedit as BE
    name = s.get('idle_from', 'stand'); a = (meta.get('actions') or {}).get(name)
    if not a or 'frame' not in meta: return
    W, H = meta['frame']; ax, ay = meta['anchor']; w, h = a['frame']; sx, sy = a['anchor']; mid = a['frames'] // 2
    dx, dy = round(ax * W - sx * w), round(ay * H - sy * h); done = []
    for x, f in a['strips'].items():
        c = Image.open(o / f).convert('RGBA').crop((mid * w, 0, (mid + 1) * w, h)); im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.paste(c, (dx, dy), c)
        if (o / f'walk-{x}-edits.json').exists():
            for op in BE.load_ops(o.parent, f'walk-{x}'):
                if op.get('frame', 'all') == 'all' and not op.get('erase') and op.get('idle', True): im = BE.apply_op(im, op, ay * H, None, ax * W)
        im.save(o / f'idle-{x}.png', optimize=True); note(o.parent, f'idle-{x}', {'cell': [W, H], 'n': 1, 'align': 'anchor', 'anchor': [round(ax * W, 1), round(ay * H, 1)]})
        (o / f'idle-{x}-cut.png').unlink(missing_ok=True); BE.apply_edits(o.parent, f'idle-{x}')
        meta.setdefault('idle', {})[x] = f'idle-{x}.png'; done.append(x)
        sh = (a.get('shadows') or {}).get(x)
        if sh: e = dict(sh[min(mid, len(sh) - 1)]); e['offset'] = [e['offset'][0] + dx, e['offset'][1] + dy]; meta['shadows'].setdefault('idle', {})[x] = e
    if done: print(f'  idle: the "{name}" action\'s frame {mid + 1} in {len(done)} facings (out/idle-<facing>.png) - standing, both feet down')


def game_json(s, d):
    """out/character.json: the set as charpipe.py's `finish` writes a character's - so export.py packs it for Godot, Phaser, Unity and Aseprite as it
    packs one made over a 3D model (`python export.py <name>/out`) - for every set drawn on the mannequin: a side view (painted or pixel art, a person
    or a creature: east as cut and west its mirror, every cell made even about its anchor), or seen from above (every facing as cut, on one cell).
    With each frame's SHADOW cast as the mannequin's 3D light falls (shadow_fit, frame_shadow). Played at the spec's "fps"""
    o = d / 'out'; j = json.loads((o / 'creature.json').read_text()) if (o / 'creature.json').exists() else {}
    meta = {'fps': float(s.get('fps', 8)), 'shadows': {'walk': {}, 'idle': {}}, 'shadow_alpha': 0.35, 'made_by': 'creature.py (drawn on a mannequin)'}
    crisp = bool(s['pixel']); (o / 'shadows').mkdir(exist_ok=True); shp = []
    R = d / 'mannequin/render'; rj = json.loads((R / 'render.json').read_text()) if (R / 'render.json').exists() else {}
    def rens(x, ks, scales, name='walk'):          # each frame's 3D shadow from the mannequin's render: (its picture, the ground's height in it, frame px a render px)
        out = []
        for k_, sc in zip(ks, scales or []):
            f = R / f'{name}-{x}-{k_}-s.png'
            if not (f.exists() and sc and rj.get('footY')): return None
            im = Image.open(f).convert('RGBA'); out.append((im, im.height / 2 + (rj['footY'] - 0.5) * (rj.get('px') or im.height), sc))
        return out
    def shadows(strip, cell, anchor, n, fit, key, rr=None):
        out = []
        for i in range(n):
            r = frame_shadow(strip.crop((i * cell[0], 0, (i + 1) * cell[0], cell[1])), anchor, fit, crisp, float(s.get('shadow_soft', SHADOW_SOFT)), (rr or [None] * n)[i])
            if r is None: return None
            f = f'shadows/{key}-{i}.png'; r[0].save(o / f, optimize=True); out.append({'file': f, 'offset': r[1]}); shp.append(f)
        return out
    if s['above']:
        fits = {}
        for x in s['dirs']:
            w, st = j.get(f'walk-{x}'), j.get(f'pause-{x}')
            if not (w and (o / f'walk-{x}.png').exists()): continue
            src = w.get('flipped_from'); fit = fits.setdefault(src or x, shadow_fit(d, src or x))          # (the light is the world's: a facing flipped from its
            # pair casts its flipped drawing the same way on the picture as its pair does)
            meta['walk'] = {**meta.get('walk', {}), x: f'walk-{x}.png'}; meta['frame'] = w['cell']; meta['anchor'] = [round(w['anchor'][0] / w['cell'][0], 4), round(w['anchor'][1] / w['cell'][1], 4)]
            rr = rens(x, range(w['n']), w.get('render_scale'))          # (a facing flipped from its pair too: the mannequin is rendered in all eight - with its
            # own 3D shadow it gets the same big-sun shadow as its pair, where the cast one was a different kind - a review, 2026-11-29)
            sh = shadows(Image.open(o / f'walk-{x}.png').convert('RGBA'), w['cell'], w['anchor'], w['n'], fit, f'walk-{x}', rr)
            if sh: meta['shadows']['walk'][x] = sh
            if st and st.get('from_frame') is not None and st.get('size') == w['cell'] and st.get('anchor') == w['anchor']:
                # (the walk paused IS one of its frames: taken from the strip as it is now, so what was changed on that frame by hand - bodyedit.py,
                #  headedit.py's head - shows standing too; cut from the frames before the changes, the standing head stayed the old size)
                k_ = int(st['from_frame']); cw_, ch_ = w['cell']
                Image.open(o / f'walk-{x}.png').convert('RGBA').crop((k_ * cw_, 0, (k_ + 1) * cw_, ch_)).save(o / f'pause-{x}.png', optimize=True)
            if st and (o / f'pause-{x}.png').exists():
                ri = None if st.get('render_scale') is None else rens(x, [st.get('from_frame', 0)], [st['render_scale']])
                meta['idle'] = {**meta.get('idle', {}), x: f'pause-{x}.png'}; sh = shadows(Image.open(o / f'pause-{x}.png').convert('RGBA'), st['size'], st['anchor'], 1, fit, f'idle-{x}', ri)
                if sh: meta['shadows']['idle'][x] = sh[0]
        # EACH ACTION IN EVERY FACING (cut_action_above), on a cell of its own, the mannequin's 3D shadow under each frame as under the walk's
        for name in s['actions']:
            a = j.get(name)
            if not a or not a.get('facings'): continue
            pl_ = (json.loads((o / 'plays.json').read_text()).get(name) if (o / 'plays.json').exists() else None) or list(range(a['n'])); pl_ = [i for i in pl_ if 0 <= i < a['n']] or list(range(a['n']))
            v = {'frame': a['cell'], 'anchor': [round(a['anchor'][0] / a['cell'][0], 4), round(a['anchor'][1] / a['cell'][1], 4)], 'frames': len(pl_), 'loop': bool(a.get('loop', False)),
                 'fps': a['fps'], 'strips': {}, 'shadows': {}}
            for x, e in a['facings'].items():
                if not (o / e['file']).exists(): continue
                im = Image.open(o / e['file']).convert('RGBA'); cw_, ch_ = a['cell']
                if pl_ != list(range(a['n'])):          # (the frames played, picked in bodyedit.py: out/plays.json - the cut keeps them all)
                    st_ = Image.new('RGBA', (cw_ * len(pl_), ch_), (0, 0, 0, 0))
                    for q, i in enumerate(pl_): st_.alpha_composite(im.crop((i * cw_, 0, (i + 1) * cw_, ch_)), (q * cw_, 0))
                    im = st_; st_.save(o / f'{name}-{x}-played.png', optimize=True); v['strips'][x] = f'{name}-{x}-played.png'
                else: v['strips'][x] = e['file']
                src = e.get('flipped_from') or x; fit = fits.setdefault(src, shadow_fit(d, src))
                rr = rens(x, [e['render_frames'][i] for i in pl_], [e['render_scale'][i] for i in pl_], name)
                sh = shadows(im, a['cell'], a['anchor'], len(pl_), fit, f'{name}-{x}', rr)
                if sh: v['shadows'][x] = sh
            if v['strips']: meta.setdefault('actions', {})[name] = v
        idle_from_action(s, o, meta)
        # THE SEATED VIEWS (cut_sit): one frame a facing at the walk's scale, in a box of their own, the seat's point on each - put that on the chair's seat
        # (charpipe.py's "sit", so export.py packs it); under each the seated mannequin's 3D shadow
        sits = [x for x in s['dirs'] if (d / f'frames/sit-{x}.png').exists()]
        if sits and j.get('mannequin') and (R / 'sit.json').exists():
            Ms = j['mannequin']['scale']; seats = json.loads((R / 'sit.json').read_text()); bs = [Image.open(d / f'frames/sit-{x}.png').getbbox() for x in sits]
            sb = [min(b[0] for b in bs) - 4, min(b[1] for b in bs) - 4, max(b[2] for b in bs) + 4, max(b[3] for b in bs) + 4]; sw, shh = round((sb[2] - sb[0]) * Ms), round((sb[3] - sb[1]) * Ms)
            meta['sit'] = {'frame': [sw, shh]}
            for x in sits:
                f0 = Image.open(d / f'frames/sit-{x}.png').convert('RGBA'); W0, H0 = f0.size; im = f0.crop(sb).resize((sw, shh), Image.LANCZOS); im.save(o / f'sit-{x}.png', optimize=True)
                e = {'file': f'sit-{x}.png'}
                if x in seats:
                    sx, sy = seats[x]['seat']; e['seat'] = [round((sx * W0 - sb[0]) / (sb[2] - sb[0]), 4), round((sy * H0 - sb[1]) / (sb[3] - sb[1]), 4)]; e['seat_height'] = seats[x]['seatY']
                sp = R / f'sit-{x}-s.png'
                if sp.exists() and rj.get('footY'):
                    shi = Image.open(sp).convert('RGBA'); gy_r = shi.height / 2 + (rj['footY'] - 0.5) * (rj.get('px') or shi.height)
                    r_ = frame_shadow(im, ((shi.width / 2 - sb[0]) * Ms, (gy_r - sb[1]) * Ms), None, crisp, ren=(shi, gy_r, Ms))
                    if r_: r_[0].save(o / f'shadows/sit-{x}.png', optimize=True); e['shadow'] = {'file': f'shadows/sit-{x}.png', 'offset': r_[1]}; shp.append(f'shadows/sit-{x}.png')
                meta['sit'][x] = e
    else:
        w, st = j.get('walk'), j.get('stand')
        w = w if w and w.get('anchor') and (o / 'walk.png').exists() else None          # (none: a set of attacks alone - its actions go out all the same)
        st = st if w and st and st.get('anchor') and (o / 'stand.png').exists() else None; fit = shadow_fit(d, 'east'); fitw = fit          # (west: the mirror of east, under the same light)

        def even(src, cell, anchor, n, both=None, idx=None):
            """a strip's cells padded to be even about their anchor (and as big as `both` asks) -> (east, west, cell, anchor, left padding)"""
            L, R = max(anchor[0], cell[0] - anchor[0]), max(anchor[0], cell[0] - anchor[0]); T, B = anchor[1], cell[1] - anchor[1]
            if both: L = R = max(L, both[0]); T, B = max(T, both[1]), max(B, both[2])
            W, H = 2 * math.ceil(L), math.ceil(T) + math.ceil(B); ax, ay = W / 2, math.ceil(T); pl, pt = round(ax - anchor[0]), round(ay - anchor[1])
            idx = list(idx) if idx else list(range(n)); im = Image.open(src).convert('RGBA'); e = Image.new('RGBA', (W * len(idx), H), (0, 0, 0, 0)); wv = e.copy()
            for i, j in enumerate(idx):          # (`idx`: the frames played, picked in bodyedit.py - the cut keeps them all)
                c = im.crop((j * cell[0], 0, (j + 1) * cell[0], cell[1])); e.alpha_composite(c, (i * W + pl, pt))
                wv.alpha_composite(c.transpose(Image.FLIP_LEFT_RIGHT), (i * W + W - pl - cell[0], pt))
            return e, wv, [W, H], [ax, ay], (pl, pt)
        parts = ([(w['anchor'], w['cell'])] if w else []) + ([(st['anchor'], st['size'])] if st else [])
        need = (max(max(a_[0], c_[0] - a_[0]) for a_, c_ in parts), max(a_[1] for a_, _ in parts), max(c_[1] - a_[1] for a_, c_ in parts)) if parts else None
        for kind, src, cell, anc, n in ([('walk', o / 'walk.png', w['cell'], w['anchor'], w['n'])] if w else []) + ([('idle', o / 'stand.png', st['size'], st['anchor'], 1)] if st else []):
            e, wv, fr, an, _ = even(src, cell, anc, n, need); e.save(o / f'{kind}-east.png', optimize=True); wv.save(o / f'{kind}-west.png', optimize=True)
            meta[kind] = {'east': f'{kind}-east.png', 'west': f'{kind}-west.png'}; meta['frame'] = fr; meta['anchor'] = [0.5, round(an[1] / fr[1], 4)]
            for x, im, f_ in (('east', e, fit), ('west', wv, fitw)):
                sh = shadows(im, fr, an, n, f_, f'{kind}-{x}')
                if sh: meta['shadows'][kind][x] = sh if kind == 'walk' else sh[0]
        for name in s['actions']:
            a = j.get(name)
            if not a or not (o / f'{name}.png').exists(): continue
            # (the frames played: picked in bodyedit.py, out/plays.json {move: [frame, ...]} - the rest left out of the game's strips, kept in the cut)
            pl_ = (json.loads((o / 'plays.json').read_text()).get(name) if (o / 'plays.json').exists() else None) or list(range(a['n'])); pl_ = [i for i in pl_ if 0 <= i < a['n']] or list(range(a['n']))
            e, wv, fr, an, (pl, pt) = even(o / f'{name}.png', a['cell'], a['anchor'], a['n'], idx=pl_); e.save(o / f'{name}-east.png', optimize=True); wv.save(o / f'{name}-west.png', optimize=True)
            v = {'frame': fr, 'anchor': [0.5, round(an[1] / fr[1], 4)], 'frames': len(pl_), 'loop': bool(a.get('loop', False)), 'fps': a['fps'],
                 'strips': {'east': f'{name}-east.png', 'west': f'{name}-west.png'}, 'shadows': {}}
            # ("move": how far across it carries the character over all its frames, facing east, px of the strip - set by hand in bodyedit.py,
            #  out/moves.json; the game moves the sprite that much as it plays, spread evenly. West: the other way)
            mv_ = json.loads((o / 'moves.json').read_text()).get(name) if (o / 'moves.json').exists() else None
            if mv_: v['move'] = round(float(mv_), 1)
            for x, im, f_ in (('east', e, fit), ('west', wv, fitw)):
                sh = shadows(im, fr, an, len(pl_), f_, f'{name}-{x}')
                if sh: v['shadows'][x] = sh
            tr = a.get('trail')
            if tr and (o / tr['file']).exists():
                # (the effect's cells laid in the frames' PLAY order, as the body's are - `per_frame` to each frame played, a frame held taking
                #  its cells again: in the order as drawn, a held hit ran the effect on ahead of the body)
                im = Image.open(o / tr['file']).convert('RGBA'); tw, th = tr['frame']; pf = int(tr.get('per_frame', 1))
                cells = [q for f_ in pl_ for q in range(f_ * pf, (f_ + 1) * pf) if q < tr['frames']]
                e_, m = Image.new('RGBA', (tw * len(cells), th), (0, 0, 0, 0)), Image.new('RGBA', (tw * len(cells), th), (0, 0, 0, 0))
                for k_, q in enumerate(cells):
                    c_ = im.crop((q * tw, 0, (q + 1) * tw, th)); e_.alpha_composite(c_, (k_ * tw, 0)); m.alpha_composite(c_.transpose(Image.FLIP_LEFT_RIGHT), (k_ * tw, 0))
                e_.save(o / f'{name}-east-trail.png', optimize=True); m.save(o / f'{name}-west-trail.png', optimize=True); ox, oy = tr['offset'][0] + pl, tr['offset'][1] + pt
                tr_ = {k: v_ for k, v_ in tr.items() if k not in ('tips', 'base')}; tr_.update(frames=len(cells))
                v['trail'] = {'east': dict(tr_, file=f'{name}-east-trail.png', offset=[ox, oy]), 'west': dict(tr_, file=f'{name}-west-trail.png', offset=[fr[0] - ox - tw, oy])}
            bu = a.get('bullet')
            if bu and (o / bu['file']).exists() and all(f_.get('at') for f_ in bu['fire']):
                # THE BULLET (a shot's - cut_bullet): its sprite facing east and its mirror, and the frames it leaves on - in the play order, the
                # first of each run of a frame it fires on - from the muzzle, px from the frame's corner as the strips are laid out
                bw, bh = bu['frame']; bim = Image.open(o / bu['file']).convert('RGBA'); bwv = Image.new('RGBA', bim.size, (0, 0, 0, 0))
                for k_ in range(bu['frames']): bwv.alpha_composite(bim.crop((k_ * bw, 0, (k_ + 1) * bw, bh)).transpose(Image.FLIP_LEFT_RIGHT), (k_ * bw, 0))
                bwv.save(o / f'{name}-west-bullet.png', optimize=True)
                at_ = {f_['frame']: f_['at'] for f_ in bu['fire']}
                fire = [(k_, at_[f_]) for k_, f_ in enumerate(pl_) if f_ in at_ and (k_ == 0 or pl_[k_ - 1] != f_)]
                base = {k: bu[k] for k in ('frames', 'fps', 'speed', 'impact')} | {'frame': [bw, bh]}
                v['bullet'] = {'east': dict(base, file=bu['file'], head=bu['head'], dir=[1, 0], fire=[{'frame': k_, 'at': [round(p[0] + pl, 1), round(p[1] + pt, 1)]} for k_, p in fire]),
                               'west': dict(base, file=f'{name}-west-bullet.png', head=[round(bw - bu['head'][0], 1), bu['head'][1]], dir=[-1, 0],
                                            fire=[{'frame': k_, 'at': [round(fr[0] - p[0] - pl, 1), round(p[1] + pt, 1)]} for k_, p in fire])}
            meta.setdefault('actions', {})[name] = v
    if 'walk' not in meta and not meta.get('actions'): return
    # "SOLE": the row of the soles, a share of the frame's height (the standing picture's lowest painted row + 3 px, from the front if there is one). "anchor"
    # is the 3D ground under the mannequin's middle - a few px ABOVE the soles; a face or a height measured to the anchor came out ~10 % off
    idle = meta.get('idle') or {}; f_ = idle.get('south') or next(iter(idle.values()), None)
    if f_ and 'frame' in meta and (o / f_).exists():
        ys = np.nonzero((np.asarray(Image.open(o / f_).convert('RGBA'))[..., 3] > 100).any(1))[0]
        if len(ys): meta['sole'] = round(min(ys[-1] + 3, meta['frame'][1]) / meta['frame'][1], 4)
    for f in (o / 'shadows').glob('*.png'):
        if f'shadows/{f.name}' not in shp: f.unlink()          # (the shadows of an earlier cut that this one has no frame for)
    (o / 'character.json').write_text(json.dumps(meta, indent=1))
    print(f'cut: {o / "character.json"} - `python export.py {o}` packs it for Godot, Phaser, Unity, Aseprite' + (f'; {len(shp)} shadows - the mannequin\'s 3D shadow under the drawing' if shp else ''))


def preview(s, d, root, args):
    """out/preview.gif: the walk moving at its own step over marked ground (do its paws slide?), then each sheet's four frames"""
    if s['above'] or s['pixel']: return preview_grid(s, d)
    j = {k: v for k, v in json.loads((d / 'out/creature.json').read_text()).items() if 'cell' in v} if (d / 'out/creature.json').exists() else {}
    if not j: sys.exit('preview: no strip cut yet - `walk`, `sheet` or `cut` first')
    W = max(m['cell'][0] for m in j.values()) + 260; H = max(m['cell'][1] for m in j.values()) + 34; frames = []
    def ground():
        f = Image.new('RGBA', (W, H), (126, 140, 150, 255)); f.paste((70, 80, 90, 255), (0, H - 26, W, H - 24))
        for gx in range(0, W, 28): f.paste((96, 108, 118, 255), (gx, H - 24, gx + 3, H))
        return f
    for kind, m in j.items():
        strip = Image.open(d / f'out/{kind}.png').convert('RGBA'); cw, ch = m['cell']
        for i in range(m['n'] * (3 if kind == 'walk' else 1)):
            f = ground(); x = 12 + (i * m['step'] / m['n'] if kind == 'walk' else 110)
            f.alpha_composite(strip.crop((i % m['n'] * cw, 0, i % m['n'] * cw + cw, ch)), (round(x), 4 if m['align'] == 'top' else H - 24 - ch)); frames.append((f.convert('RGB'), 110 if kind == 'walk' else 260))
    big = Image.new('RGB', (W, H * len(frames))); [big.paste(f, (0, i * H)) for i, (f, _) in enumerate(frames)]
    pal = big.quantize(255, method=Image.MEDIANCUT, dither=Image.NONE); q = [f.quantize(palette=pal, dither=Image.NONE) for f, _ in frames]
    q[0].save(d / 'out/preview.gif', save_all=True, append_images=q[1:], duration=[t for _, t in frames], loop=0); print(f'preview: {d / "out/preview.gif"}  ({", ".join(j)})')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('step', choices=['design', 'mannequin', 'pixeldesign', 'walk', 'action', 'sit', 'sheet', 'cut', 'preview']); ap.add_argument('spec'); ap.add_argument('kind', nargs='?')
    ap.add_argument('--yes', action='store_true'); ap.add_argument('--again', action='store_true'); ap.add_argument('--only', default=''); A = ap.parse_args(); S, D, ROOT = load(A.spec)
    if A.step == 'sheet':
        if not A.kind: sys.exit('sheet: which one? `creature.py sheet MON.json hurt`')
        sheet(S, D, ROOT, A, A.kind)
    elif A.step == 'action':
        if not A.kind: sys.exit('action: which one? `creature.py action MON.json downward`')
        action(S, D, ROOT, A, A.kind)
    else: {'design': design, 'mannequin': mannequin, 'pixeldesign': pixel_design, 'walk': walk, 'sit': sit, 'cut': cut, 'preview': preview}[A.step](S, D, ROOT, A)
