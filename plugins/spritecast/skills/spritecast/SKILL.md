---
name: spritecast
description: Make 2D game sprites at their real size and exact camera angle, in the user's art style, from a 3D guide that an image model redraws. Use when the user asks for an isometric or top-down prop, furniture or object sprite (painted or pixel art, from any side, with its shadow); a standing NPC from a description; a character walking in 8 or 4 facings from one illustration, or its run, jump, attack, throw or a Mixamo FBX clip; pixel-art sprites or a sprite sheet of a character; a seated or sitting character, or one put on a chair or bench; a character for a side-scrolling game or platformer; monsters, enemies, animals or townspeople drawn straight in 2D on a mannequin's walk with no 3D model each (side view, from above in 8 facings, or pixel art); a four-legged animal's or a lizard's walk; a swing's effect, a meadow ground, or files for Godot, Unity, Phaser or Aseprite; or fixing a sprite by hand - pixel sprites in a local editor, a cut-out, a halo or what covers what on a touch-up page.
license: MIT
compatibility: Claude Code (runs Python, Playwright and a local Chrome/Chromium on the user's machine; calls the OpenAI Images API with the user's own key)
---

# SpriteCast: game sprites at true size and angle, from a 3D guide

Asked for a game sprite, an image model draws it at a slightly wrong angle and size, and a walk that does not walk. SpriteCast gives
the model a guide it cannot misread - blocks at real size, a 3D model or a posed mannequin, rendered by the game's own camera - lets it
redraw only the look, and lays the answer back on the guide: cut out, fitted, with a baked shadow and an anchor.

Scripts are in `${CLAUDE_SKILL_DIR}/scripts/`; `PYTHON` below is the interpreter `doctor.py` prints. **Find the flow in the table
below and read its reference file before the first step** - this file says what to ask and in which order; the reference has the spec.

## Money: the rule for every flow
- A paid step run **without `--yes` prints its cost and spends nothing**. Say that cost - and the total when there are several - wait
  for a yes to THAT amount, then run it with `--yes`. One paid step at a time: never the next one because the last "looked fine".
- Show the free render (the guide) before the paid drawing. Everything after follows the guide: a problem seen there is fixed there.
- Never draw again (`--again`, `redraw`, `--redraw`) without asking. A drawing that came out wrong is usually the guide or the words.
- What the scripts' gates say (OpenAI at quality `high`; the bill is usually a little under):

| step | about |
|---|---|
| a prop's or a standing person's drawing (`isoprop.py draw`) | $0.08 the first view, $0.09 each further one |
| a character's turnaround | $0.09 |
| a sheet of 4 frames (`charpipe.py draw`, `redraw`, `sit --draw`) | $0.11 - a walk with its standing views is 18 sheets in eight facings (~$2), 9 in four (~$1), 3 in a side view (~$0.33) |
| one frame drawn alone (`charpipe.py frame`) | $0.08 |
| a pixel-art sheet (`pixelart.py`) | $0.075 - a walk is 2 sheets a facing (~$1.35 in eight); an action with something held 4 |
| a pixel prop's view (`proppixel.py`), a sheet of a prop's poses (`propanim.py`) | $0.08 |
| a creature's design, its walk, a sheet of four moments (`creature.py`) | $0.06 each (a walk seen from above: each facing; as pixel art: ~$0.07 a sheet, two a facing; a walk or action of more frames than a sheet holds (any from 4 to 32, from the side, from above or as pixel art): ~$0.08 each further sheet, and ~$0.02 more each when the move before it goes along; 8 frames a sheet by default; `"per_sheet": 4` for steadier moves - a main character's - about 1.8 times the sheets, from above two a facing) |
| Tripo | a character's model + rig + walk ~75 credits (~85 if it comes back uncoloured), each extra action ~10; an animal's model ~30 (~40); a prop's model 20-40 |

## Setup (once)
1. `python3 ${CLAUDE_SKILL_DIR}/scripts/doctor.py` (any Python 3.9+; `python` on Windows) lists what is there and what each thing is
   for; its last line `PYTHON=<path>` is the interpreter for every script. "not ready": say in a line what is missing and run it again
   with `--fix` (a venv in ~/.cache/spritecast/, ~10 s). No Chrome or Edge: ask first, then `--fix --browser` (Playwright's Chromium,
   ~150 MB). For characters and creatures add `--characters` (the 224 MB cut-out model, once).
2. Keys: `OPENAI_API_KEY` for every drawing (or `GEMINI_API_KEY` with `SPRITECAST_DRAW=nanobanana`: Google's Nano Banana 3 - only when the user asks for it; see reference/tips.md); `TRIPO_API_KEY` only for a 3D model - a walking character's model and rig, a prop's
   detailed model (not for props from blocks, standing people or `creature.py`). They come from the plugin's settings (`/plugin` →
   SpriteCast; a session-start hook hands them to the scripts), else from the environment. Missing: tell the user to put it in the
   plugin's settings and restart Claude Code. Never ask for a key in the chat, never write one into a file, never print one.
3. **No OpenAI key, or nothing to spend on drawing:** every drawing step can be done by hand in the ChatGPT app - `pixelart.py --manual`,
   any other script with `SPRITECAST_DRAW=manual` in its environment. Each picture becomes a job on a local page (127.0.0.1:8790) with
   what to attach and the prompt; the answer is taken from ~/Downloads. Read [reference/manual.md](reference/manual.md) and tell the
   user what to expect: the same character a little plainer than the API's, a frame may need drawing again, the app's own limits.
4. **A first-time user, or "try it" / "체험":** `PYTHON isoprop.py try [--out DIR]` - free, no key: an example's guide rendered on
   their computer and finished with the drawing that came with it → show `preview.png` and `render.png`, then offer their own prop.

## Which flow

| the user wants | script | read first | keys | what is paid |
|---|---|---|---|---|
| a prop, furniture, an object - isometric, top-down or front | `isoprop.py` | spec.md, tips.md | OpenAI | `draw`; `model` (Tripo) only for more detail |
| scenery for a side-scrolling game (a wall, a house front) | `isoprop.py`, `"camera": {"pitch": 6, "yaw": 90}`, over a Tripo model | tips.md "Scenery for a side-scrolling game" | OpenAI + Tripo | `model`, `draw` |
| a standing person in a pose (an NPC) | `isoprop.py`, a `character` spec | spec.md | OpenAI | `draw` |
| a character that walks in 8 or 4 facings; its run, jump, attack | `charpipe.py` | character.md | OpenAI + Tripo | `turnaround`, `3d`, `draw`, `redraw` |
| a four-legged animal walking in 8 facings | `charpipe.py`, `"kind": "animal"` | character.md "Animals" | OpenAI + Tripo | the same |
| a game's main character - many moves, a thing in the hand, from the side or from above (ask: "The main character" below) | `creature.py` on a mannequin, or `charpipe.py` over its own model | creature.md; character.md | OpenAI (+ Tripo for its own model) | `design`, `walk`, `action`, `sit` |
| monsters, animals, townspeople with no 3D model each - a side-scrolling game's, or walking in 8 facings seen from above (painted; pixel art: `charpipe.py` + `pixelart.py`) | `creature.py` | creature.md | OpenAI | `design`, `walk`, `sheet` |
| pixel art of a character; of a prop | `pixelart.py`; `proppixel.py` | pixel.md | OpenAI (Tripo for a prop seen from several sides) | the sheets |
| an isometric prop that moves (a ghost's arms); see-through; wind; a lamp's light; where it blocks | `proprig.py` + `propanim.py`; spec keys; `propshade.py`, `lightedit.py` | pixel.md | OpenAI for `propanim.py` only | `propanim.py`'s sheets |
| a character sitting, or put on the user's chair | `charpipe.py sit` or `creature.py sit`, `seat.py` | sitting.md | OpenAI | `sit --draw`; `sit` |
| the ground of a map | `ground.py` | ground.md | - | nothing |
| hits, splashes, fire round the sprites | `fxpack.py` | pixel.md "Effects from the pack" | - | nothing |
| a lightning dash (drawn sprites): the body across in an instant, a bolt, afterimages, flashes | `dashfx.py` | creature.md "A lightning dash" | - | nothing |
| a move from elsewhere on the rig (Mixamo FBX, Quaternius / RobotExpressive GLB - CC0, SOMA BVH); a move made of moves; attacks that join into a combo | `addclip.py`, `compose.py`, `motion.py` | character.md "Moves that join" | - | nothing |
| files for Godot, Unity, Phaser, Aseprite | `export.py` | below | - | nothing |
| fixing by hand | `touchup.py`; `pixeledit.py`; `bodyedit.py` (a drawn character's proportions and moves, white left over erased, the play order, an effect's muzzle on the drawn frames, the effect shown and turned off frame by frame and kind by kind, a frame's whole size about the feet - laid on a hi-res copy, so a change keeps the cut's sharpness); `propedit.py` (a held model's muzzle); `headedit.py` (a person's head size per facing - 3D-guided or on the mannequin seen from above, walk and standing apart, and the neck line it is scaled about, frame by frame, beside another character) | touchup.md; character.md "Head size by hand"; pixel.md "Fixing by hand"; creature.md "Proportions by hand" | - | nothing |

Two flows are called a creature: a monster for a SIDE view, drawn in 2D with no 3D model of it, is `creature.py`; an ISOMETRIC prop
whose parts move (a ghost) is `proprig.py` + `propanim.py`.

## A prop (`isoprop.py`: `render`, `draw`, `finish`, `preview`)
1. **Ask only what is missing**: what it is, its real size if it matters, which way it faces, the game's view (`camera`: 2:1 isometric
   by default, true isometric, 3/4 top-down, front, or their own angle), whether it must turn (`views`), and the art style (`cozy`,
   or their own reference picture: one finished prop in the look they want, on a flat background).
2. **Write the spec** (`<name>.json` in their asset folder): footprint in metres, the blocks at real size, a `description` of the
   finished object (materials, colours, details), `facing`. Look real sizes up if unsure (a chair's seat ~45 cm, a door 2.0-2.1 m).
3. **`render <spec>` (free).** Look at `render.png` and `render-shadow.png` yourself, then show `render.png`. Fix the blocks until
   shape, proportions and facing are right.
4. **`draw <spec>` (paid).** With `views`, the first is drawn first and the others follow it - for a new design, check the first
   before drawing the rest.
5. **`finish <spec>`, `preview <spec>`.** If `finish` warns (`sprite.json` `fit.ok` false) the model drew another angle or shape and
   it was NOT squeezed to fit: tell the user, say why (often an angled style picture), fix the description, ask before drawing again.
   Look at `preview.png` and show it. Parts added or moved: say in the description what must NOT be there.
6. Hand over `sprite.png`, `shadow.png`, `sprite.json` (anchor, footprint corners, px per metre, shadow offset): the sprite's anchor
   goes on the footprint's front corner; shadows are drawn under all sprites.

**More detail than blocks give** (curves, carving) and the user has a Tripo key: once the blocks are right, `model <spec>` (Tripo;
~2 min) makes a model from the description at the blocks' HEIGHT in its own proportions (blocks → `blocks_draft`), then `yaws <spec>`
(free): set `model.yaw` to the turn whose front faces where the blocks' did; render, show, draw as usual. Blocks alone are right when
the arrangement and exact sizes matter more than surface detail. From several sides in pixel art the guide must be a model.

## A standing person (`isoprop.py`, a `character` spec)
One of SpriteCast's mannequins (`"body"`: `"man"`, `"woman"`, `"child"` - bald, plain, a real figure) at their real height, put in the
pose, one view a facing, the first drawn first and the rest from it. The body is chosen from the description when `"body"` is left
out (a man, a woman, a child - a boy or a girl); ask the height, the build, what they wear, and the
facings (4 diagonals unless their game uses 8; the 4 cardinals for a game that moves up, down, left, right). Poses: stand, wave,
point, hold, arms-crossed, walk (one mid-stride picture) - say the pose in the description too. Anything else: write the angles
(spec.md "Custom poses"), render, look, adjust, and only then draw. A palm can be turned (`"palm"`); limbs that overlap are pushed
apart, and `render` warns when a pose could not be freed. **Look at every facing yourself before showing them**: the outline check
cannot see a body turned the wrong way inside a right outline (a back view with the front of the clothes) - redraw that one with
`draw <spec> --yes --again --only <facing>` (ask first). Shadows are cast from the finished drawing. These are single pictures: an
animation is `creature.py` on the same mannequins (side view or from above), or `charpipe.py` over the character's own 3D model.

## The main character: on a mannequin or on its own 3D model - ask
Both make a game's main character. **From the side, offer the mannequin first; from above (an iso view), recommend its own 3D model** *(the user:
"마네킹은 사이드 뷰에서 문제되는경우는 적다 … 아이소뷰는 TRIPO")* - and say what each costs:
- **On a mannequin (`creature.py`, below)** - about $0.6 for the design and a walk in 8 facings (~$0.35 in 4; ~$0.75 from above, with its turnaround), ~$0.07-0.09 a sheet after; no Tripo.
  From the side: the walk, actions with a thing in the hand, effects and a shot's bullet, a level-up in other clothes on the same moves
  (the README's Rain Girl). From above: the walk in 8 or 4 facings, every action drawn in each facing, and the seated views for `seat.py`.
- **On its own 3D model (`charpipe.py`)** - about $2 and ~75 Tripo credits. Recommend it for one of these, and say which:
  pixel art (always its own model - the user's call); a shadow that must follow a big outline sharply (a long skirt, a cloak, big hair:
  the mannequin's shadow is soft); a game whose other outfits of this character are already 3D models (keep one way - its seats, rides
  and secondary motion read that model); `"draw": false` (the renders as the frames). **And whenever the user wants it photoreal, more
  accurate or more immersive** *(the user)*: on the mannequin the image model imagines the character's body anew in every frame - legs a
  frame shorter, a facing taller, the head a size off - and a photoreal look shows each of those; over the character's own model one body
  holds the build, the proportions and the clothes the same in every facing and frame, and its moves join without the height or the face
  jumping. Those drifts show mostly from above, where each facing is drawn on its own: from the side the mannequin rarely has them, and a
  main character is most likely fine on it. From above, the mannequin is for light work: townspeople, monsters, pixel drafts, a quick look
  (and `headedit.py` evens its heads).

## A walking character (`charpipe.py`) - [reference/character.md](reference/character.md)
**Ask first:**
- **Eight facings or four.** `"facings": 4` draws only the diagonals - about half the drawing; most isometric games use only these.
  `"facings": "cardinal"` draws south, east, north, west for a game that moves that way. The exported character still answers all
  eight directions with the nearest facing drawn. Offer four whenever cost matters.
- **The illustration**: one finished picture of the character facing front, standing straight, arms down. If theirs is posed, draw a
  neutral one from it first and show it.
- **How tall on screen**: 512, 256 (default), 128 or 64 as `"frame_px"`; another size later is `pack --px` (free).
- **The game's view** as `pitch`, not `camera`: 30 (2:1, default), 35.26 true isometric, 50 3/4 top-down, 12 front.

Three paid steps, a yes before each: **`turnaround`** (show it: both sides the same, nothing over the arms) → **`3d`** (Tripo: model,
rig, walk, then the free renders - show the front and a side: the face, not the back of the head) → **`draw`** (every facing; then
`finish` and `preview` run by themselves - show `out/sheet.png` and a GIF). `"modeler": "meshy"` with MESHY_API_KEY makes the model
with Meshy; the user's own rigged GLB is `rig_glb`.

- **A four-legged animal**: `"kind": "animal"`. `3d` makes only the model - no rig is bought, the skeleton is found from the mesh and
  walked in a cat's gait. The turnaround on all four legs, each leg clear, the tail out behind; only snug clothes. Check the renders
  before `draw`: four legs, the head forward, the tail behind.
- **Cheaper, softer**: `"draw": false` - the 3D renders are the frames (the turnaround is still drawn unless they bring a rigged GLB).
  Offer it for prototypes and background walkers; say it is softer.
- **Every facing is drawn by default.** A flipped facing swaps whatever is not the same on both sides (hair over one shoulder, a bag).
  `"mirror": true` saves ~$0.66 on a design that is the same on both sides - only when the user asks.
- **After `draw`**: `finish` names the sheets with a frame under `redo_below` (0.75). Show `out/walk-all.mp4` (every facing at once):
  a head that grows and shrinks or a jumping frame shows there, not in the numbers. Look at the back views yourself for things worn
  on the head. Drawing sheets again is a round the user agrees to each time - the procedure, and when a facing is mixed with its
  mirror, is in character.md "After `draw`".
- **Shadows** are per frame (`out/shadows/`), drawn under the sprites at `character.json`'s `shadow_alpha` (0.56). `"shadow_strength"`
  makes them deeper or paler (painted sets 1, pixel sets 1.5; the same number for the game's props) - `pack` again is free.

**A side-scrolling game: `"view": "side"`.** One facing is drawn (east) and west is its mirror: a walk and the standing view are 3
sheets. The body is turned 45° toward the viewer by default (`"turn": 45`: both eyes show, and a swing across the body is not hidden);
`"turn": 0` is a flat profile - offer it for a game drawn in strict profile, and show the free renders at both angles if they are not
sure. No shadow in this view; no sitting yet (`sit --draw` stops); pixel art draws east only. For what a side-view game needs MANY of -
monsters, townspeople - use `creature.py` below, not a 3D model each.

**More actions** (`"actions": ["run", "jump", {"name": "slash", "hold": "umbrella"}]`, before `3d` or `rig --again`):
- **Which source - say it when they ask for an action.** Tripo to save time: one step, and moves with empty hands (walk, run, jump)
  come out fine (presets: run, jump, slash, shoot, dive, climb, fall, hurt, turn; three at most). **Mixamo when the result matters,
  attacks above all** - motion capture, free, and one set's attacks share a stance so they join into combos. Mixamo has no API: give
  the search link `https://www.mixamo.com/#/?page=1&query=<words+joined+by+plus>&type=Motion%2CMotionPack`, the download settings (FBX
  Binary, 30 fps, Without Skin, no keyframe reduction), then `addclip.py CHAR.json Move.fbx name` (free). **Never put a Mixamo file,
  or a rig carrying its motion, in a public repository.**
- **On the mannequin (`creature.py`), most moves need no download** *(the user)*: Quaternius's Universal Animation Library 1 and 2 and
  RobotExpressive (CC0) come with the skill (`motions/`, credited in README) and are read as they are, joined into a new move by `compose.py`, straightened and kept on the ground as they are carried
  - creature.md "Moves from elsewhere". Mixamo still works; offer it when no free move fits.
- **Weapons and effects on the mannequin**: a held 3D model (`"hold": {"kind": "pistol", "model": "pistol.glb"}` - `props/`; a sword:
  `"hold": {"kind": "sword", "model": "short-sword.glb", "length": 0.5}` - and `dagger`, `long-sword`, `katana`, `axe`, `club`, `spear`: Quaternius's
  CC0 weapons in `props/` (props/README.md: their lengths), the fist found on the grip), both hands
  on it (`"support"`), and effects for drawn sprites (`"trail"`: `"muzzle"` for a shot - with its bullet, a sprite of its own the exported
  character fires; `"slash"` for a cut; `"lightning"` - a bolt drawn at sprite size, a ring on a sideways cut, an afterimage, the body lit at
  the hit, a strike into the ground, each a kind turned off by frame in `bodyedit.py`) - creature.md "A thing of its own in the hand"; a
  lightning dash: `dashfx.py`. An effect frame that looks wrong (a bolt doubling back as a V): offer to turn that kind off on that frame.
- `render` renders each action in every facing, `draw` draws them after the walk (2 sheets a facing), `finish` packs →
  `out/<name>-<facing>.png` and `"actions"` in `character.json`. Show the renders first; a clip with a long still tail takes
  `"t0"` / `"t1"`.
- **Something in the hand**: `"hold"` builds it on the hand (`umbrella`, `pistol`, `watergun`, or its own shape), so it is in every
  render. **Open `render/hand-<name>.png` and read the line `render` prints before any paid sheet** (character.md "the hand closes on
  it"), and describe the thing part by part (character.md "A held thing: say it part by part").
- **Joining two animations**: `{"name": "ready", "between": ["walk", "slash"], "frames": 3}`; see them joined with
  `charpipe.py loop SPEC --only walk,ready,slash --facing <f>` (free) → `out/loop-<f>.gif`.
- **One frame wrong**: `"frame_words": {"5@south-east": "..."}`, then `charpipe.py frame SPEC --only <action> --facing <f> --frame <n>`.
- **A swing's effect**: `"trail": "water"` (also `plain`, `wind`, `drops`, `fire`, `flames`, `leaves`, `greenleaves`, `petals`,
  `snow`, `sparkle`) - free, nothing drawn: read off the held thing's path on the rig, a sprite of its own over the body. Offer it for
  a slash.
- The head in an action, what `redraw` does with a held thing, and what the prompt says: character.md "Actions: the head, `redraw`,
  the prompt".

## Monsters, animals and people on a mannequin's walk (`creature.py`) - [reference/creature.md](reference/creature.md)
For what a game needs many of, no 3D model of each is made. A spec with `"style"` (a finished character of the game),
`"what"`, `"height"` (px in the game) and `"sheets"`. **A person goes in another order than an animal - decide which first.**
- **A four-legged one on straight legs** (wolf, boar, deer): `design` (PAID - one picture from the side, in the style picture's look;
  show it) → `mannequin` (free: SpriteCast's plain dog is given the design's leg length, body depth and neck, and its walk laid out as
  `walk-guide.png` - **look at it beside the design before paying**: on a mannequin that was not fitted every creature came out with
  a dog's legs) → `walk` (PAID: 8 frames on those poses).
- **One with its legs out to the sides** (a lizard, a gecko, a newt, a crocodile; `"mannequin": "lizard"`): the same steps on the grey
  lizard - fitted to the design's leg length and body depth, walking in a trot with its body bending in an S.
- **A person** (`"mannequin": "man" | "woman" | "boy" | "girl" | "child" | "toddler"`, a build of a man or a woman - `"muscular_man"`, `"heavy_woman"`, `"old_man"`, `"tall_woman"`, `"idol_man"`, `"curvy_woman"` ... - or `"dwarf"`, `"giant"`, `"chibi"`: creature.py PEOPLE, all 20 in docs/mannequins.gif; the builds wear plain fitted shorts of their own grey): `mannequin` FIRST (free: the bald figure walking, and standing in the view
  the design is drawn in) → `design` (PAID: the character drawn standing as the mannequin stands, of its build) → `walk` (PAID). No
  fitting for people. **Seen from above, ask for their pictures**: `"front"` - the character standing, whole, from the front, in the look it
  is to have (then no `"style"`, unless it must match another game's look) - and `"face"` (optional, close up). `design` then draws its
  TURNAROUND on the mannequin (~$0.09: front, side, back from the game's camera - show the three before `walk`: every facing follows them, so the clothes must be the user's), and every facing is drawn with the view
  nearest it (the south ones the front and the face, east and west the side, the north ones the back and the front) - no other facing's
  sheet beside it: about $0.75 for the turnaround and a walk in 8 facings. Words alone still work (`"style"` + `"what"`). Every mannequin has EYES - two black dots on a person's face, one on each side of an animal's head - and each action's prompt
  says, frame by frame from the 3D, where it turns its back or bows its head: on a bald round head the image model could not tell its back from
  its face (a recovery from a spinning cut, her back to the viewer, came back drawn face up). Left out, `"mannequin"` is chosen from `"what"` - a man, a woman, a boy or a girl (about twelve), a child (a little
  one), a toddler, a dwarf, a giant (an ogre, a troll), a chibi, an animal on four legs (the dog), an age moving it (60 and over: old), a build said of
  the man or the woman (stout, old, muscular, curvy, idol, tall) moving it onto that build; `mannequin` prints the word that chose it.
- **Walking with a weapon** (`"sword": "small" | "medium" | "large"`, or `{"length": m}`): the mannequin holds a magenta stick; the walk is
  drawn with the weapon of the DESIGN along it (draw the design holding it). Kept out of the body; only the holding hand holds it. A long one:
  `"grip"` for the walk, `"stand_grip"` for the standing picture, `"clear": false` (reference/creature.md, A sword in the hand).
- **Another look, the same moves** (a level-up: other armour, another weapon): a second spec, the same mannequin, sword and actions - the same
  guides - with another `"what"` and its first look's design as `"style"`; only the drawings are paid again.
- **An attack or any Mixamo move** (`"actions": {name: {"fbx": .., "frames", "t0", "t1", "words"}}`): `mannequin` (free) carries
  it onto the mannequin and lays out `<name>-guide.png` - look at it - then `action SPEC <name>` (PAID ~$0.06). The rig then has Mixamo's
  motion: never into a public repository. Also `"glb": "rig.glb#clip"`, `"between": [from, to]` (3 frames), `"air"`, `"in_place"`,
  `"face": "away"`, `"hold": "back"`, `"trail": "water"`. `cut` writes `out/character.json`: `export.py <name>/out` packs it for the engines.
- **Seen from above** (`"view": "above"`, an isometric or top-down game): the walk in 8 facings (`"facings"`: 4, `"cardinal"`), ONE
  PAID picture a facing (~$0.06 each; `walk --only south-east` first, show it, then the rest), the design may be the side view's.
  `out/walk-<facing>.png`, `out/pause-<facing>.png`, an `anchor` (the ground under the figure) and a `[across, down]` step each; a
  `"stand"` action (`between` idle and idle) makes the standing idle (creature.md).
- **Pixel art - from the side or from above: the character's own 3D model** (Tripo: `charpipe.py` + `pixelart.py`, as the Rain Girl game
  was made), not the mannequin - the user's call: the mannequin is for painted sprites. Several characters for one game: the same
  `pixelart.py --body N` for each (sized by the neck bone - a hat does not shrink the body as it does by `--px`). Shrunk to sprite pixels it leaves the image model
  too little to follow (a held umbrella a line one pixel wide hung down in three frames of eight where the 3D swung it forward; a walk's
  legs came out wrong). `"pixel": 96` still runs on the mannequin (`pixeldesign` first, two PAID sheets a facing ~$0.07 each, actions in
  the side view ~3 sheets; `mannequin` prints a NOTE) - only when the user asks for it after hearing this.
- **What `cut` gives as the 3D route's `finish` does**: `out/character.json` for every set (side or from above, painted or pixel, a
  person or a creature: `export.py` packs it); from above, each frame's **shadow**: the mannequin's own 3D shadow rendered from a bigger sun
  (`"sun_disc"`, the sun's radius, 4.5 degrees: sharp at the feet, soft further out) laid under the drawing - soft because the character's shape is not the
  mannequin's; a sharper one that follows the character: its own Tripo model from the start, though a shadow may not matter that much (say
  so if asked); a character whose silhouette is close to the mannequin's (fitted clothes, short hair) can take a smaller, sharper sun
  (`"sun_disc": 2`); none in a side view, as charpipe.py casts none; the **held thing** checked against the 3D frame by frame (a frame drawing it
  elsewhere is named: look, `--again`); a person's heads evened over the frames, the rows of a sheet and the facings.
- `cut` names a person's walk frame overlapping the mannequin under `"redo_below"` (0.5): look at it; `walk --again` (`--only` a
  facing). An animal has no threshold: ALWAYS look at its strip and `preview.gif` yourself, and show them.
- **Anything else it does** - struck, falling apart, a hop, a drift: `sheet <spec> <kind>` (PAID each), four moments said in words
  (FIRST ... FOURTH). A creature with no such walk (a blob, a cloud; `"mannequin": false`) is sheets only - then give each sheet its
  own `"height"`. What stands another way (a spider, a snake, a bird) has no mannequin: its movement is a sheet.
- `preview` (free) → `out/preview.gif`. Hand over `out/` (`export.py <name>/out` for the engines) and say: show
  the walk's frame for the DISTANCE walked (`step` px a whole step), so the feet do not slide.
- **Actions seen from above** (`"view": "above"`): `mannequin` renders each in every facing and lays out `<name>-guide-<facing>-*.png`;
  `action SPEC <name>` (PAID ~$0.07 a facing, the design's facing first - `--only south-east` for a sample) draws each facing with its
  walk from that side beside it, sized by the walk (cut the walk first) → `out/<name>-<facing>.png`. No `"trail"` or `"still"` from
  above yet; pixel art from above is its own model.
- **Seated, from above** (`"sit": true`, a person): `mannequin` renders the mannequin sitting in every facing (`sit-guide-*.png`); after
  the walk, `sit SPEC` (PAID ~$0.08 a sheet of four facings) → `frames/sit-<facing>.png`, `out/sit-<facing>.png`, `"sit"` in
  `character.json`; `seat.py PROP.json SPEC.json` puts it on a chair as it does a 3D-model character.

## Pixel art - [reference/pixel.md](reference/pixel.md)
Not a filter over the illustrated frames: the 3D renders are pixelized into a guide, the image model redraws the guide as pixel art,
and the answer is read back onto the grid it was drawn on. It needs the character's renders only (`charpipe.py render`).

**A character: `PYTHON pixelart.py CHAR.json`** prints the plan and the cost and spends nothing; `--yes` draws.
- Offer **96 px** (`--px`; 128 comes out about 104 - say so). **64 only for a character designed small** (about three heads tall, its
  own 3D model: pixel.md "Sizes"); `--px 32` draws at 64 and makes the 32 set from it.
- **One facing of one animation first**, as the sample: show `out-pixel96/preview.gif`, then the rest. It draws the spec's facings; a
  side view draws east only (the game flips it).
- Every run ends with its review (`REVIEW: N of M frames to look at`): show `review.png`, each marked frame beside its guide.
  `--redraw` says what drawing those sheets again would cost; `--again <sheet>` redraws one.
- Fewer colours or the game's own palette: `--colours N`, `--palette NAME|FILE` (free; `--palette list`).
- **By hand, for what is left**: `PYTHON pixeledit.py CHAR.json` - a local page (every editor's page in the browser's language: English, Korean, Japanese, Spanish, Portuguese or Chinese) (a server: run it in the background, give the
  address) to erase, draw or copy a good face into another frame; edits are kept across later runs. `--join walk,ready,slash
  --facing south-east` shows animations a game plays one after another as one.
- Something thrown (`"hold"` with `"until": "auto"`), an animation the rig lacks (`addclip.py`), attacks that join
  (`motion.py`: `ground`, `plant`, `link`, `blade`, `layer`, `join`, `preset`), a swing's water reaching further (`"trail_reach"`),
  and the standing loop: pixel.md and character.md "Moves that join". No moves come with SpriteCast - only the changes made to them.

**A prop: `PYTHON proppixel.py PROP.json`** - the prop's guide pixelized and redrawn the same way, at the pixel character's pixels per
metre (`--ppm` = its `figure_px` / its `height_m`) so they stand on one floor. One view of a simple thing works from blocks; **from
several sides the guide must be a 3D model** (`isoprop.py model`: say the cost and wait). Show `out-pixel/preview.png` beside the
renders. With a model, all of this is free and baked from it (pixel.md "Props as pixel art"):
- **Shadow**: `out-pixel/preview-shadow.png`; `--shadow overcast` for a grey scene; `--shadow-strength` (1.5 by default in pixel art;
  1 on a light floor, 1.6-2 on dark ground). Indoors: `propshade.py PROP.json --lamp x,y,z --lamp-size r`, or `lightedit.py PROP.json`
  (a local page where the user drags a lamp and sees the shadow and the floor's light).
- **Wind**: `"sway": "leaves"` for a tree or a bush, `"caps"` for small things - show `preview-sway.gif`.
- **The game's rules**: `solid-<side>.png` (where a walker cannot stand), `"collide": {"cover": [0.55]}` (what stops a thing flying
  at that height), and how to darken a character in its shade.
- **See-through** (a flame, a ghost, water): `"translucent": "fire" | "ghost" | "water"`. **Parts that move** (a ghost's tail):
  `proprig.py PROP.json` (free: bones from the mesh, show `rig/poses.gif`) then `propanim.py PROP.json` (paid sheets).
- **Into the engine**: `export.py PROP/out-pixel` → Godot and Phaser. Unity and Aseprite: not for props yet - say so.

**Effects round the sprites** (`fxpack.py`, free): 253 pixel effects of PVFX Foundry (CC0) come with SpriteCast - `list --search water`,
`preview ID`, `export ID --out assets/fx --as hit [--scale 2] [--palette CHAR.json]`, or a set (`--set water-swing`, `--set fire-swing`).
Say where an effect came from (effects/pvfx/LICENSE.txt).

## One angle for everything, and the ground
Pickups and anything lying in the world (a heart, a potion) are props too - made at the game's camera with their shadow, never
front-on icons beside an isometric character; only what is fixed to the screen (a HUD) may be front-on. Suggest it when a user brings
flat icons into an isometric game (reference/tips.md). **The ground** (free, [reference/ground.md](reference/ground.md)):
`ground.py meadow GROUND.json` - one picture of the whole map's ground, 3D grass and flowers planted over it, lit by the props' sun,
with strips so the grass hides feet; `terrain`, `puddles`, `grass2d`. Never a repeated square tile.

## Sitting (people) - [reference/sitting.md](reference/sitting.md)
Offer it once a character walks (not in a side view). `charpipe.py sit CHAR.json` (free): the rig seated in its facings, on nothing -
show the renders. `sit CHAR.json --draw` (two sheets in eight facings, one in four): drawn and finished → `out/sit-<facing>.png` and
`"sit"` in `character.json`. On a mannequin: `"sit": true` in the creature spec, `creature.py mannequin` (free) then `creature.py sit`. On one of their props: `seat.py PROP.json CHAR.json --height <m>` (free; ask the character's height) →
`<view>/seat/<char>-<facing>/` with the prop's front piece for that sitter. Show the preview.

## Into the user's engine
A finished character, and the user names their engine: `export.py <name>/out` (free) → `out/export/godot/` (a scene for Godot 4),
`phaser/` (an ES module for Phaser 3), `aseprite/` (one file an action, a tag a facing), `unity/` (copy into `Assets/`: the prefab and
clips build themselves). A swing's effect goes along as a third sprite, in the play order picked in `bodyedit.py`; a shot's bullet goes
too - Godot, Phaser and Unity fire it on its frame (`fired(bullet)` / `onShot(bullet)` / SpriteCastShooter's `Fired`, `hit()` for the
burst), Aseprite gets its strips. `creature.py`'s sets too (its `cut` writes `character.json`, shadows and all - a set of attacks alone too). Not read yet: a character's pixel set from `pixelart.py` (give the numbers in `pixel.json`).

## Touching up by hand - [reference/touchup.md](reference/touchup.md)
`touchup.py SPEC.json` (free) is a local page where the user paints fixes: red clears (paper between limbs, a halo), green brings
pixels back (a white shirt the cut-out took for paper), blue paints a prop's front piece, a polygon, and dragging a seated character
into place. **It is a server: start it in the background**, give the address, stop it when they are done; then `touchup.py SPEC.json
--apply`. Offer it whenever a cut-out, a front piece or a seat looks off - painting by hand is the most accurate step. Never paint for
them without asking.
`headedit.py CHAR.json [--ref OTHER/out]` (free) is the same kind of local page for a person's head - 3D-guided, or drawn on the mannequin
seen from above (creature.md "Proportions by hand": the heads saved as bodyedit.py changes, the strip and the export made again): each facing's
standing view and walk frames with the neck line found under the chin, sliders for the head (walk, standing), the neck line, the taper,
a line dragged per frame, the walk playing beside another character at the same height; Save writes `head_fit` and `neck_offsets` and
runs `charpipe.py headfit` (free). Offer it when the user says a head looks too big or too small, or jumps from frame to frame.

## Rules
- Money: the rule at the top. Spend only what the user agreed to; show the free render first.
- Keep everything in the user's project folder; do not touch other files.
- Real brands, logos, and characters from existing games or films stay out of descriptions (write "no logos").
- Mixamo files and rigs carrying Mixamo motion never go into a public repository.
- The output is the user's; the bundled `cozy` style picture may be used freely (MIT).
