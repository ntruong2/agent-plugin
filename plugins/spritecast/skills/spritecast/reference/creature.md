# Creatures and people drawn straight in 2D on a mannequin's walk (`creature.py`)

A monster or an animal for a platformer or a side-view RPG, with no 3D model of it made: one design in the look of a picture of the
user's, then its animations drawn from that design. A four-legged one's **walk** is drawn on the poses of a plain **mannequin** - a
grey dog with no coat and no tail, its near legs red (fore) and yellow (hind), its far legs blue and green, a black dot on each side of its head for an
eye - that has first been given the design's own proportions. One whose legs stand out to the SIDES (a lizard, a newt, a crocodile) walks on a grey
**lizard** coloured the same way (`"mannequin": "lizard"`, [below](#a-lizard-mannequin-lizard)). Every other animation (struck, falling apart, a hop, a drift) is a **sheet of four moments said in words**.

Frames face right; a game flips them. `scripts/creature.py`, steps `design`, `mannequin`, `walk`, `sheet`, `cut`, `preview`.
The same walk can be seen from above in 8 facings for an isometric or top-down game (`"view": "above"`), and drawn as pixel art
(`"pixel": 96`) - see the sections below.

## The spec (`<name>.json`)
```json
{
  "name": "boar",
  "style": "hero.png",
  "what": "a stout wild BOAR - a heavy barrel-shaped body carried low on four short thick legs, a big wedge-shaped head held low ... Standing on its four legs.",
  "height": 82,
  "sheets": {
    "hurt": {"height": 84, "moments": "it is struck and falls apart into wet leaves. FIRST: struck from the right - ... SECOND: ... THIRD: ... FOURTH: a low heap of wet leaves on the ground, still."}
  }
}
```
| key | what |
|---|---|
| `style` | a picture drawn in the look the creature is to have - a finished character of the same game is best. Only `design` reads it; everything after follows `design.png`. A person's may be the look in WORDS instead ("a modern Japanese anime illustration: clean thin lineart, soft cel shading ..."): a picture sets the line, the shading and how real it is, and words asking for another look lose to it *(an anime heroine drawn on the rain girl's anime-film picture came out half real - "more anime")* |
| `style_words` | (optional) how that picture is drawn, in words, when the design drifts from it: "an anime film illustration with natural proportions: a thin fine dark line, smooth soft shading - not a cartoon mascot, no thick outline" took a first set of mascot-like monsters to the heroine's look |
| `what` | the creature, part by part, and how it stands. A walker: "standing on its four legs" |
| `front`, `face` | a person seen from above: the character's own picture standing whole from the front, in the look it is to have (it is then the style too - `style` only to bring it to another game's look), and its face close up (optional). `design` draws its turnaround on the mannequin from them - see Seen from above |
| `height` | how tall the walk's FIRST frame is in the game, px (the heroine beside it: 144) - and a sheet's first frame, when the sheet gives none |
| `frames` | the walk's frames, a step: 8 (default) - any from 4 to 32, from the side, from above and as pixel art (16 for a smoother step): more than a sheet holds are dealt round more sheets, the later ones drawn with the first as image 3 (~$0.08 each). A pixel-art walk laid out before keeps its sheets as they were. A four-legged walk in 4 frames is the same four leg shapes handed round the legs - it reads as flicker; use 8 or 16 |
| `per_sheet` | 8 (default: two rows of four on a sheet - easier on the wallet) or 4 (one row, each figure twice as tall, ~1.8 times the pictures): **4 for steadier moves** - truer to the mannequin, the frames more alike, the joins between moves truer; recommended for a main character with many moves, above all one that turns (the README's anime woman - walk, stop, turn, hello, wave - is drawn at 4). Seen from above, 8 is usually fine - if a facing's frames turn about between the sheet's two rows (a guard's lower row came out more side-on than his upper one), take 4: two sheets a facing. Pixel art lays out its own sheets (as many frames as fit, 4 if they can). A set laid out before keeps what it was laid out with |
| `feet_out`, `body_fix` | standing, the toes no more than so many degrees out (15); what `cut` sets right by itself - true, "feet" or false (see Actions and "Proportions by hand") |
| `mannequin` | `"dog"` (any animal on four legs, on straight legs under its body), `"lizard"` (legs out to the sides, a long tail), `"man"`, `"woman"`, `"boy"`, `"girl"` (about twelve, between the child and the grown-ups), `"child"` (a little one) - all come with SpriteCast - an animal's `.glb` of your own, or `false`: no walk of this kind - a blob, a cloud, a thing that hops: `sheets` only. **Left out, it is chosen from `what`**: the first of its words that names a man (or "he", "his"), a woman ("she", "her"), a boy or a girl (a lad, a schoolgirl ...), a child (a kid, a toddler, a little girl) or an animal on four legs (a wolf, a boar, a horse ...) or a lizard (a gecko, a newt, a crocodile ... - an animal named wins over "four-legged" or "paws"), and an age moves it - under 10 a child, 10 to 16 a boy or a girl, from 17 a man or a woman ("a girl of about ten": the girl; "a young woman of 15": the girl); `mannequin` prints which word chose it. Words that name none of them (a slime, a ghost) stop `mannequin`: give it |
| `sword` | a person: `"small"` (a short sword, 0.55 m), `"medium"` (0.9 m) or `"large"` (1.3 m), or `{"size": .., "length": m, "grip_len": m, "hand": "right", "grip": [x, y, z], "stand_grip": [x, y, z], "clear": false}` (an umbrella held as a sword: `"length": 0.75`) - see A sword in the hand |
| `actions` | a person (from the side, or from above - each facing drawn): `{"downward": {"fbx": "a Mixamo FBX", "frames": 8, "t0": .., "t1": .., "fps": .., "words": "what the move is"}}`; or `"glb": "rig.glb#clip"`, or `"between": [from, to]`; with `"loop"`, `"air"`, `"in_place"`, `"face": "away"`, `"hold": "back"` / `false`, `"trail"`, `"frame_words"` - see Actions on the mannequin |
| `view` | `"side"` (default: a side-scrolling game, frames facing right) or `"above"`: a game seen from above (`"pitch"` 30°), every facing drawn - see Seen from above |
| `facings` | with `"view": "above"`: 8 (default), 4 (the diagonals) or `"cardinal"`. `"mirror": true` flips west, north-west and south-west from their pairs instead of drawing them (a figure the same on both sides) |
| `sit` | a person seen from above: `true` (or charpipe.py's seat options `{"hip", "knee", "arm", "elbow"}`) - the mannequin sitting in every facing, drawn by `sit` for `seat.py` - see Seen from above |
| `redo_below` | a person: 0.5 *(the user's figure, a rough one)*; **an animal has none - look at it** *(the user)*: its overlap is printed and kept, but antlers, a mane, a tail or a snout are not on the plain fitted dog, by a different amount for every animal. A walk's frame whose outline overlaps the mannequin's less than this is named by `cut` (LOW - look; `walk --again`) and the overlaps are kept in `creature.json`. Lower than a character's 0.75 (charpipe.py: a drawing over its OWN render) because clothes, hair and a cloak are not on the bare mannequin: the guard from the side 0.61-0.75; from above, 64 frames in eight facings 0.54-0.78 - all in the pose, the lowest with the cloak flared out wide behind (0.6 named five of them); as pixel art 0.72-0.86. A walk drawn on another guide than its own (a stag's, the mannequin fitted again after the drawing): 0.33 |
| `pixel` | the figure's height in sprite pixels (64-192): the walk drawn as PIXEL ART - see Pixel art. `"colours"` (32): the colours of the whole set; `"pixel_words"`: how the pixel art is drawn, in words |
| `noun` | `"character"` when the sheets are of a person who has no mannequin walk here - the game's own heroine, her standing picture put at `<name>/design.png` with `"mannequin": false`: struck and thrown back, worn out and sitting down, each a sheet |
| `turn` | a person: degrees the body is turned toward the viewer as it walks sideways (45; 0 a flat profile) - as a side-view character's `"turn"` |
| `sheets` | name → `{"moments": "...", "height": px of ITS first frame (left out: the walk's `height` - give it when the first moment is not standing up as the walk does: a crouch, a heap), "hang": true for a floating thing (frames hung from their tops - its rain falls under it)}`. **Every picture has its own scale**, from its own first figure: the model draws a figure at a different size in each (a person ~430 px tall in a walk's cell, 700-900 px on a sheet - the walk's scale made a sheet 1.6-2x too big) |

Files go to `<the spec's folder>/<name>/`: `design.png`, `walk-guide.png`, `walk-drawn.png` (seen from above or as pixel art: one of each
a facing - and a sheet - `walk-guide-<facing>[-<sheet>].png`), `<sheet>-drawn.png`, and `out/walk.png`,
`out/<sheet>.png` (strips of equal cells), a person's `out/stand.png` (the design cut out at the walk's height: what stands between walks), `out/creature.json` (each strip's cell, frames, `align`, and the walk's `step`).
`<picture>-ai.png` beside a drawing is its AI cut-out, kept (see The cut-out).

## Steps
1. **`design`** (PAID, ~$0.06). Look at it: from the side, facing right, all four feet on the ground, white all round.
2. **`mannequin`** (free). Reads the design's build off its picture - leg length (belly to ground), body depth (back to belly), how
   high and how far forward the nose is, each as a ratio to the distance between the fore and the hind feet - stretches the mannequin
   to it, renders its walk and lays the frames out as `walk-guide.png`. **Look at the guide beside the design**: legs as long, body
   as deep? This is the cheap step; the walk follows the guide. It also measures the walk's step (In the game) into `walk-guide.json`.
3. **`walk`** (PAID, ~$0.06). The creature drawn in place of each mannequin. `cut` prints how far the frames' middles are from their
   cells' (the stone wolf: 0-3 px; over ~15 the drawing left the guide). It will not draw on a stale guide: for an animal it stops
   when `design.png` is newer than `walk-guide.png` (a `design --again` after `mannequin`: the guide was fitted to the old design - run
   `mannequin` again), and for anyone when the guide is of other `frames`, another `mannequin` or another `turn` than the spec's now.
   A person's design is drawn FROM the mannequin, so there it only warns when `walk-guide.png` is newer than `design.png` (the mannequin
   rendered again after the design: fine if nothing about it changed, else `design --again` first). A drawing turned down by OpenAI's
   safety check three times stops with that said, the old picture left as it was.
   Every piece of a cell's drawing is kept (a drop, a leaf, a wisp) except those at the cell's left or right edge - a neighbour's nose or
   tail come over it. A cell with no figure in it (the model drew 7) stops `cut` with which frame it is: `walk --again`.
4. **`sheet <kind>`** (PAID, ~$0.06 each). Four moments in one row.
5. **`preview`** (free): `out/preview.gif` - the walk moving at its own step over marked ground, then each sheet.

Run a paid step without `--yes` first: it prints the cost. Say the total and wait for a yes. `--again` draws a step anew.

## A lizard mannequin (`"lizard"`)
For what stands with its legs out to the sides of a low body - a lizard, a gecko, a newt, a salamander, a crocodile. The same steps as the dog:
`design` (PAID) → `mannequin` (free) → `walk` (PAID).
- **Fitted to the design.** `mannequin` measures the design and the plain lizard alike - the body is what is left when everything thinner than
  0.6 of its thickest part is peeled off (the legs, the tail's end), the piece round that thickest point - and gives the lizard the design's leg
  length (how high its belly is off the ground, to its whole length) and body depth. The mesh and the bones are moved in the rest pose and bound
  again, so the walk is made on the fitted figure. It prints `the design asks for {legs, body_y}` (a monitor lizard: legs x1.2, body x1.16) and
  `fitted` with `each_leg`, each leg's own factor; `mannequin/plain-build.json` keeps the plain lizard's measures - always measured from the SIDE, as
  the design is drawn, whatever the game's view. Look at `walk-guide.png` beside the design.
  - `legs` is the BELLY's height off the ground: each leg is made as long as puts its foot on one ground under a belly that high (measured on
    the trunk's middle two fifths, as on the picture: asked 0.5 / 1.2 / 2, it came out 0.53 / 1.20 / 1.93). `body_y` deepens the body about its
    OWN middle line, slice by slice along it, so the head and the tail stay where they are carried; no part of the body goes under the ground,
    and the figure stands on its feet. (Before 0.33.2: scaled about the whole body's middle, a deeper body sank its tail under its feet and a
    stockier lizard lay on its belly with its feet in the air; legs asked 2x came out 3.3x.)
- **Its walk** is made on its own bones (render_char.html `planPose`) - Tripo's walk preset folded its hind half. A trot: a fore leg with the
  hind leg of the other side, each swung about the vertical. The body bends in an S - the shoulders one way, the hips the other - so each
  girdle's turn adds to its legs' stride (swayed together, the hind paw went a third of the fore's), and each leg is swung by the angle that
  gives every foot one stride (a leg standing out farther needs less). The step is measured on the near feet in the frames they are down in.
- The prompt says the body plan (legs to the sides, bent at knee and elbow, a long tapering tail), the four colours, and that the
  mannequin has the creature's own proportions; the tail is drawn as the design has it, swaying as the mannequin's does.
- As pixel art, `"pixel"` is the lizard's LENGTH in sprite pixels (a person's is the height), read off its side (`idle-east`) from above too:
  64 long is three sheets of three frames.
- **Eight legs did not work.** A spider was tried the same way (fitted, a wave gait with six feet always down): the image model keeps no count
  of eight legs - from frame to frame feet came and went. A spider's movement is a sheet.

## A person (`"mannequin": "man" | "woman" | "boy" | "girl" | "child"`)
The mannequins are bald and plain: the right arm red and the right leg yellow, the left arm blue and the left leg green *(the user: with
an arm and a leg of one colour, an arm swung over the thigh of its side ran into it - "blue on blue")*. A guide made before is of the old
colours, its arm and leg one: `walk` stops and asks for `mannequin` again (free). An animal's the same way *(the user: seen from the front its
fore and hind leg of one side overlap)*: the fore legs red and blue, the hind legs yellow and green; its step is measured on the near
legs told apart by colour (by x on an old two-colour render). An animal is rendered straight from the side (`"turn": 0`): left to the side
view's 45° default it came out turned toward the viewer - the stag's step 203 px of the render where it walks 251. Drawn again on the four
colours: the stone wolf's legs on the mannequin's (overlap 0.51-0.55), the stag in the poses (0.34-0.41: its legs much thinner than the
mannequin's, and the antlers - why an animal is looked at, not held to a number). The steps are the same but **`mannequin` comes first**:
it renders the figure's walk (`walk-guide.png`) and its standing view (`mannequin/render/idle-east.png`; the mannequin is copied into
the folder as `mannequin-rig.glb`, and copied again - its standing clips with it - when the spec names another), and `design` then draws the
character standing as the mannequin stands and of its build. There is no fitting for people - the design is drawn to the mannequin,
so the body must be the nearest to the character (a child for a child: on an adult's legs a child's design would get them). Left out,
`"mannequin"` is chosen from `what` (*the user: a man on the man, a woman on the woman, a child, a boy or a girl on the child, an animal on
four legs on the dog*) - the first word in it that says which; check the line `mannequin` prints.
The shoulders are rendered as the mannequin is modelled (`shoulder_up` 0, `shoulder_wide` 1.0). `"shoulder_up"`, `"shoulder_wide"` and
`"hip_wide"` in the spec are handed to the mannequin's render (over the girl's own 0.88 / 1.12); a change renders the mannequin again (free).

Measured on two characters (a guard: cloak, buckled jerkin, pouch and keys, boots; a herbalist: braid, bodice, skirt, satchel):
every frame took the mannequin's pose - leg crossing, arm swing - and kept its details through all 8 frames; cloak and skirt swayed.
But the drawing sat 17-49 px to one side of the mannequin, a different amount each frame (the cloak behind pushes the body forward of
its cell's middle). `cut` therefore moves each frame across until its head is over the mannequin's head, and prints the moves. The
head is the rows 5-18 % of the figure's height under its crown - the crown being the first row 40 % as wide as the mannequin's bald head,
so the tip of a spear, a feather or a tuft of hair above it is not taken for it - and in each row the widest run (a staff beside the head
is a run of its own), the median of their middles. A move is at most 64 px, made on a canvas that much wider (nothing is cut off), and
moves spread over more than 40 px are pointed out - look at the strip. (It was the mean of the top 12.5 % of the figure: a spear or a
ponytail on top pulled it off, unclamped, and what was pushed past the cell's edge was lost.)
A village boy on the child (drawn with this script end to end): the same - poses followed, frames 19-26 px off before the move. His
head came out smaller than the child mannequin's big one, in the design and in the walk alike: the build is followed loosely, the
pose closely.

## The boy and the girl
*(the user: the rain girl drawn on the child came out with the child's big head; "make a boy and a girl between the child and the adults - at that age
the two shapes differ")* `boy.glb` was made as the others were (a turnaround of a bald plain figure about twelve, about six and a half heads tall;
Tripo, 75 credits). The girl is the same model with the shoulders narrower and the hips a little wider (`"shoulder_wide": 0.88`, `"hip_wide": 1.12`
in the mannequin's render - `hip_wide` is charpipe.py's, for any character): her own turnaround, a bare figure of a twelve-year-old girl, OpenAI's
safety check turned down twice, the body's words taken out or not. 1.55 m and 1.5 m. The rain girl's downward cut on the girl came out nearer her
design than on the child - a smaller head, longer arms and legs.

## A sword in the hand (`"sword"`)
*(the user: "add a sword to the mannequin - large, medium, small - a stick, like the mannequin")* The mannequin holds a plain MAGENTA STICK as long as
the sword, its fist round one end: like the mannequin it only says WHERE. What the sword looks like is the DESIGN's - the walk is drawn with the sword
the character holds in its design, along the stick (a guard's design with a curved sabre, brass guard and red tassel: the sabre in every frame of his
walk, at the stick's angle). Walking, it is carried point forward and down (small 25°, medium 40°, large 60° from the fingers' line - the longer, the
steeper, its point clear of the ground) and **never through the body** *(the user)*: over 24 moments of the walk its least distance from the body (not
the holding hand and forearm) is measured, and where it goes into a leg it is turned out from the hand, 5° at a time, the least turn that keeps it a
hundredth of the height clear (the medium 5°, the large 10°). The prompt says ONLY the holding hand holds it *(the user: where the other hand lay
over it, the image model put the grip there)*. Nothing magenta is drawn.
- **A grip of your own** (`"grip": [x, y, z]`, degrees about the hand; `"clear": false` keeps it as given, the search left out) and **another for
  standing** (`"stand_grip"`). The walk's arm swings and the standing arm hangs still, so one grip points two ways. A 1 m sword *(the user: "long,
  but not over to the left, not between the legs")*: the search turned it 45° out of the legs and it pointed at the viewer standing; pointed down
  and forward, a fifth to two fifths of it went behind the near leg in four frames of the walk (between the legs); turned in, it crossed the body.
  What worked: `"grip": [0, 45, -70]` for the walk (in front of the legs all the way: only the fist over it), `"stand_grip": [0, -10, -62]`
  standing (down and forward, its whole length) - the design is drawn on the standing pose, so the sword reads long in it. A grip given with
  the search on is measured too: `[0, 45, -70]` went 0.8 % of the height into the thigh (the user: "not through the body either"), and the search
  turned it to `[0, 60, -70]`, 1.6 % clear. The standing grip is measured and printed as well ("standing, the sword clear of the body by ...").
- The design's words say what the stick is (`"what"`: "a closed yellow umbrella ... held in her right hand") - an umbrella stays an umbrella.

## Actions on the mannequin (`"actions"`)
*(the user: "put it in", after the rain girl's downward cut drawn on the child mannequin)* A Mixamo FBX carried onto the mannequin's rig (addclip.py,
by direction: whatever the two bodies' proportions), rendered from the side with the stick in the hand held as a sword is, laid out as
`<name>-guide.png` by `mannequin` (free); `action SPEC <name>` (PAID ~$0.06) draws the character on its poses, the weapon of its design along the
stick -> `out/<name>.png`, scaled as the walk is (the mannequin as many game px tall), its frames in their places, its ground point (`anchor`). The rig
then carries Mixamo's motion: keep it out of a public repository (`mannequin` says so).
What a flat guide cannot say is said, frame by frame, from the renders - the image model misread each of these:
- **which way the held thing points** from the fist (8 ways; "its point ABOVE the fist") - the guard's last frame had the stick up from his fist and
  the sabre was drawn pointing down;
- **how much of it the body hides** (the stick alone against the stick as the picture shows it) - the umbrella passing behind the girl looked to go
  through her (it did not: in 3D it kept 11 % of her height away);
- **that the other hand holds nothing**, and **in the render the stick is turned over the other hand** where the two meet on the screen (3° at a
  time up to 30°, in the picture's plane about the fist) - the girl's left hand lay over the umbrella's far end in the picture (a third of her height
  away in 3D) and was drawn taking the grip, then the tip; with the stick 15° over it, her hand was drawn empty.
`charpipe.py` prints, for an action with a sword or an umbrella, its distance from the body in every frame (under 0: inside it), and where a frame
has it in the body it is turned about the fist out of it - across the blade, 3° at a time up to 30°, that frame alone (a spinning cut swung a 0.75 m
stick 0.9 % of the height into the leg in its fourth frame: turned 6°, 0.9 % clear). Side view only for now.
- **A move made elsewhere** (`"glb": "other-rig.glb#jump_cut"`): another rig's clip (its bones named as Mixamo's - a Tripo rig), carried by direction
  as an FBX is - a cut joined to the next, a cut made in the air. Only the motion comes over.
- **The poses between two moves** (`"between": ["idle", "downward"]`, `["backhand:end", "idle"]`: charpipe.py's, 3 frames by default): the wind-up,
  the recovery, the grab between a jump and a ladder. Made **part by part** *(the user: "the in-between takes each part's own vector")*: each bone
  turns its own way, the foot standing in both stays put while the other steps on a low arc, the head leads; with a held thing, the whole body is
  blended as before (that keeps it out of the body and measures it). An end may be a time of a move's clip: `"turn@0"` - a stop that ends where
  the turn's clip begins when the turn itself is drawn from 0.15 s (ended on the turn's first drawn frame, the stop held there and the turn came
  in two jumps).
- **Any number of frames**, 3-32 (`"frames"`), drawn `"per_sheet"` (8 by default; 4 for steadier moves - each figure twice as tall: closer to the mannequin, the
  joins between moves truer, ~1.8 times the pictures) - the frames dealt round the sheets, the later sheets drawn with the first as image 3. **Fewer frames for a
  quick move** *(the user: "the turn is better cut down - as the animation books say")*: a turn in 3 (`"frames": 3, "t0": 0.15, "t1": 0.55` -
  three-quarter, near front, front) reads better than in 12 - each in-between is drawn by itself and each brings its own drift. Fewer joins, too:
  walk → hello → wave reads better than walk → stop → turn → hello → wave. `"take": [1, 3, 5]` keeps only some of the drawn frames.
- **The rest calmer** (`"calm": {"except": ["right_arm"], "keep": 0.25}` - or `"parts": [...]`): every other part moves only a quarter of its way
  from its average pose over the move *(the user, of a wave: "all but the arm, a quarter")*. Parts: `right_arm`, `left_arm`, `legs`, `hips`,
  `head`, `body`.
- **Parts held still** (`"still": {"from": "turn:end", "parts": ["left_arm", "legs", "hips"]}`): those parts kept in that pose all through the move -
  the wave after a turn, its feet and left arm where the turn left them (render it at the turn's own facing: no `"face"` with `"hips"` held). A
  move "between" into it holds them too.
- **`"feet_out": 15`** (the spec): standing, toes no more than 15° out from the middle - Mixamo's turn ends in a duck's stance - each leg turned
  about its hip-ankle line so the knee bends over the toes, the sole set flat on the ground; the walk left as it is.
- **What the prompt says, from the 3D**: which way the mannequin faces, sheet by sheet (its renders: "faces right", "turns from right round to
  the viewer", "faces the viewer"), not "faces right" for every move; a move whose legs do not move (measured on the renders) has its clothes and
  hair hang the same in every frame and on every sheet; and **the move before it, as drawn** (the last frame of the move it starts from: a
  "between"'s first end, a "still"'s "from") goes with every sheet as one more picture (~$0.02 more), the face and clothes carried on from it -
  drawn from the design alone, a hello turned its head away from the turn before it.
- **What `cut` sets right** (`"body_fix"`, true by default; "feet", false - see "Proportions by hand" below): each frame's feet on the
  mannequin's; a still-legged move's feet kept in their place; the heads sized to the move next to them, the arms left out of the measure; the
  height kept.
- `"air": true` (off the ground: the clip's own height kept - a jump), `"in_place": true` (a climb not carried up), `"face": "away"` (seen from
  behind: a ladder - the prompt says so), `"loop": true`, `"hold": "back"` (the stick slung across the back, both hands free) or `false`,
  `"frame_words": {"1": "..."}` (a frame's own words), `"trail": "water"` (the swing's trail, rendered alone from the stick's path ->
  `out/<name>-trail.png`, `per_frame` cells to a frame, laid over the body at its `offset`), `"head_up"`, `"canvas"`.
- `cut` writes `out/character.json` for a person in the side view - the walk, the standing picture as "idle", each action, east as drawn and west
  its mirror, every cell even about its anchor (the ground under the mannequin's root) - so `python export.py <name>/out` packs it for Godot,
  Phaser, Unity and Aseprite as it packs a character made over a 3D model. The walk's `"fps"` is the spec's (n V / S keeps the feet from sliding).
- **One set of guides, any number of looks.** A second spec with the same mannequin, sword and actions lays out the same guides; only `"what"` and
  the design change (`"style"`: the first look's design, for the same face and line). Rain Girl's three looks - a raincoat and umbrella, a knight,
  a grander knight - are one set of guides drawn three times. Measured: the rain girl's downward cut (on the child, then the girl) and the guard's (on the man), 8 frames each, the same character and weapon in
every frame; overlap 0.53-0.69 (the guard's wide cloak 0.28-0.52).

## Moves from elsewhere, and moves made of moves (`compose.py`)
*(the user: "Mixamo moves can still be fetched, but most things now take the skill alone - the work goes faster")* A Mixamo FBX still works as
before. But most moves no longer need a download from a site with no API: free libraries are read as they are, joined into a new move on the
mannequin, and set right as they are carried - all free, all in the skill.

**Where moves come from** - `addclip.py` reads each one's bone names as Mixamo's by itself. The free ones are in `motions/` (its README lists every clip):

| source | what | licence | how it is read |
|---|---|---|---|
| **Quaternius Universal Animation Library 1 and 2** (Standard) - **bundled: `motions/quaternius/`** (the full packs on itch.io; support Quaternius on Patreon) | 43 + 43 clips on one humanoid rig: walk, formal walk, jog, sprint, crouch, idles (talking, phone, arms folded, no), jump, roll, sit, sword combos, block, shield, punches, pistol, spell, throw, climb, slide, farming, chopping, carrying, zombie walk, hit, death, nod (`Yes`: a thumbs-up). No wave | **CC0** - fit for a public example | `motions/quaternius/UAL1_Standard.glb#Walk_Formal_Loop`: Unreal's names (pelvis, spine_01, upperarm_l ...); `*_RM.glb` the same clips with their root motion |
| **RobotExpressive** (by Tomás Laulhé, three.js's examples) - **bundled: `motions/robotexpressive/`** | Wave, ThumbsUp, Yes, No, Dance, Walking, Running, Sitting ... | **CC0** | `motions/robotexpressive/RobotExpressive.glb#Wave`: Blender's ".L"/".R" names. A robot's legs (its feet move apart from them): take the ARMS only, on a person's standing body (`compose.py` `"arms"`) |
| **Mixamo** | the most moves, motion capture | free to use - **never in a public repository**, nor a rig carrying it | its FBX, as before |
| **BONES-SEED** (Hugging Face `bones-studio/seed`, 288 h of capture, 114 GB) | everything people do, each clip described in words | only for academics or a company under $1M a year; the files never shared (no public repository); "Motion Data by Bones Studio" in the credits | SOMA BVH (`--bvh_standard_tpose`): read as it is |
| **Kimodo** (NVIDIA: a move from words, run on your GPU; needs Meta's Llama 3 8B Instruct approved on Hugging Face) | anything said in words | NVIDIA Open Model licence | SOMA BVH. It works; the user found its moves unnatural - not recommended |

**The fixes laid on as a move is carried** (an action's keys, or `addclip.py --upright A,B --stance K --ground`):
- `"upright": [6, 10]` - the spine 6° and the neck and head 10° straighter. Quaternius's rig stoops (the torso 8-12° before the hips, the head
  17-20° more, walking or standing): the walk's lean 8.7° -> 4.6°. Likely of use for other moves too.
- `"ground": true` - the body kept on the ground by its posed skin's lowest point, smoothed over ~4 frames. Carried by direction, a planted
  foot rose 2-5 % of the height through each step (she climbed); pinned every frame instead, the body snapped up 2.4 % as each foot came down
  (she stamped). Likely of use for other moves too.
- `"support": "left"` - the other hand on the held thing (two-handed): see "A thing of its own in the hand".
- `"stance": 1.5` - the feet 1.5 hip-widths apart. Quaternius's idles stand 3.1 apart, legs spread on the woman mannequin - **that move's own,
  not for every move** (the user).

**`compose.py`: a new move from others** - `python compose.py SPEC.json PLAN.json NAME [--preview out.mp4]` carries every clip of the plan
onto the set's mannequin (with its fixes), plays them one after another with 0.25 s blended between, carries the body forward by each clip's
own root motion (`"travel"`: the clip with it - the feet do not slide), turns it as asked (`"turn"`: degrees toward the viewer, `[a, b]` eased -
a walk that turns as it stops: no turn clip needed), lays another clip on the arms alone (`"arms"`, `"arms_frames"`: a stretch of it looped),
keeps it on the ground, and bakes it all as ONE clip (the README's greeting: `motions/greet-thumbsup.json`) on the mannequin (`<set>/mannequin/compose/NAME.glb`). It prints each step's times: the
actions are cut from it by `"t0"` and `"t1"` (`"glb": "<it>#NAME"`), so they join. The plan's format is in compose.py's opening lines.
- In the side view turned toward the viewer (the person's: 45°), `"turn": 45` faces the viewer - a 90° turn went past it.
- A clip baked on the very mannequin it is drawn on is copied as it is by addclip.py, not carried again: carried twice, a thumb's twist and
  the finger tips were lost again (the thumbs-up's hand changed).
- Draw few frames *(the user: "many did not help before")*: the woman's turn in 4, her thumbs-up in 4 (rising, thumb up, held, lowering -
  `"t0"`/`"t1"` set where the hand is up: spread evenly over the whole clip, 1 of 4 had the thumb up), one sheet each, $0.12 together; the
  frames then picked and held in `bodyedit.py` (the turn 1-2-4, the thumbs-up 1,1,2,2,2,3,4,4).
- `bodyedit.py` plays the moves as the spec lists them in `"sequence": ["walk", "qturn", "qthumbs"]` - moves drawn apart, not one from another.

## A thing of its own in the hand, and effects for drawn sprites
**A held 3D model** *(the user: "make a pistol with Tripo, keep it as an asset, and have her hold it")* - an action's `"hold": {"kind": "pistol",
"model": "pistol.glb"}` puts that model in the hand in place of the shapes: `props/pistol.glb` comes with the skill (made by Tripo from words, a
generic handgun, 20 credits), any GLB beside the spec or in `props/` does too. It is scaled to its real length (a pistol 19 cm), turned into the
hand's frame (`"forward"`, where it points - Tripo's `+z`; `"down"`, toward its grip's end - `-y`), its grip found and put in the palm.
`<model>.json` beside it holds its own points: `"muzzle"` (where the bullet leaves it), `"forward"`, `"down"`.
- **Its muzzle by hand** - `propedit.py [props/pistol.glb]` (or the **Prop points** button in `bodyedit.py`, for a set whose moves hold a model):
  the model from the side, click where the bullet leaves it, the arrow keys nudge it, a shot's flash shown there; Save writes `<model>.json`.
- `"support": "left"` (an action's key, addclip.py `--support left`): both hands on it - the other arm bent by two-bone IK so its hand is against
  the holding hand, turned as it is (a pistol held two-handed "as in prayer", the user).
- `"hold_words"`: words of the action's own for the drawing - `"no umbrella anywhere: the handgun is the only thing she holds"` took away the
  umbrella the design carries, drawn at her waist beside the gun.
- Quaternius's `Pistol_Shoot` held its wrist bent up: `"hold": {"grip": [0, 0, -40]}` laid the barrel along the forearm.

**Effects for drawn (not pixel) sprites** - `"trail"` in an action, rendered from the held thing's own path, cut into `out/<name>-trail.png`
and laid over the body at its offset (charpipe.py, creature.py `cut`). Two styles for them (effects.json), their pictures in `effects/smooth/`
(Kenney's Particle Pack, CC0 - white on black, made into white with their brightness as their opacity; the slash bands made here):
- **`"muzzle"`** - a gun's shot: `"trail": {"style": "muzzle", "at": [0.13, 0.405]}` - a flash at the muzzle turned along the barrel, a glint,
  smoke and sparks let go at the shot. `"at"`: the seconds of the clip it fires; each shown on the frame NEAREST its moment (the frames fall at
  t0 + (t1 - t0) i / (n - 1): a 0.03 s flash between two of them was never seen).
- **`"slash"`** - a cut: a picture laid along the band between the blade's tip and its middle (`"band": "image"`, `"band_image"`), tinted
  `"color2"` (its tail) to `"color"` (now); `"width_band"` (0.75; 1.0 the whole blade), `"span"` (how far back, in frames), `"alpha"`.
  Rain Girl's: `{"style": "slash", "color": "#fff3a0", "color2": "#ff9800", "width_band": 1.0, "span": 2.2, "band_image": "smooth/slashband-bold.png"}`.
  The band's path is smoothed (`"smooth"`, 0.05 of its length; 0 none) - laid out evenly along it, each point averaged with its neighbours, its
  ends kept: as sampled it followed every wobble of the carried wrist and folded sharply where a combo's cut turned *(the user: "rounder?")*;
  averaged over time instead, a fast cut's sweep came out shorter. The style keeps the whole recent arc (`"one_stroke": false`): cut at each turn, as the swing styles are, a Quaternius combo's band was gone
  in 7 of 8 frames.
- **`"lightning"`** - a cut that leaves a bolt: `"trail": {"style": "lightning"}` - a jagged bolt drawn in the game's px along the blade tip's
  last frames, on ONE circle fitted to them (a swing turns round the shoulder: a curve through a few frames' points kinked - the user:
  "rounder?"), crackling only a little (`"bolt"`: `"span"` 3 frames, `"width"` 0.02 of the body's height, `"jag"` 0.012, `"forks"` 2, `"color"`), two strands and branches
  round a white core, thin at its tail, and electric sparks and glints from the blade (Kenney's arc and flare). And *(the user: "a flash at the
  tip as it cuts, a flicker as it fades")*: a star at the tip in the frame it moves fastest (`"flash"` 0.45 of the height, 0 none); the bolt
  flickering out over the three frames after a swing ends. Then *(the user: "smooth the lightning too, and showier")*: its jags eased (`"jag"` 0.008), three thin
  strands round it (`"strands"`), a soft crescent of its colour inside the arc, widening toward the blade (`"band"` 0.14 of the height; 0 none),
  a wide glow, `"sparkles"` (5) along it, a streak of light through the flash along the cut; faint at the tail by its place along the arc.
  A SIDEWAYS cut follows the blade's REAL path *(the user: "the first sideways cut - a horizontal arc?")* (a cut up or down keeps the circle
  fitted to its tips - its big round crescent, round the body in a leap: the user, "why was it taken out?"; `"real_path": false` - the circle for all): the 3D records the tip's path over each
  effect frame's last frames, densely (render.json "tip_paths"); with one point a frame, a sweep round the body - a flat ellipse from the side -
  came out a short curl. Only the current stroke is drawn (cut where the path turns sharply round), and only while the tip is fast in the
  newest frame (`"fast"`, 0.45 of its fastest): the rise and the return after a cut let the bolt flicker out instead of tracing a hook.
  A SIDEWAYS cut (its stroke wide and flat) wraps the body in a RING of lightning at the blade's height *(the user: "round the character, as
  the ring round her before")* - from the cut's first frame for four, spreading a little and fading, its far (upper) half hidden where the drawn
  body is, the near half over it (`"ring"`: false none; `"ring_flat"` 0.25, its height to its width); such a stroke has no crescent fill (it lay
  across the body as a haze).
  For WEIGHT *(the user: "the motion feels flippant - heavier?")*: the play order held where it matters (`out/plays.json`, bodyedit.py) - the
  wind-up three times as long, the swing quick, the HIT held three frames, the return slow (Rain Girl's slash `[0, 1,1,1, 2, 3,3,3, 4, 5,5,
  6,6, 7,7]`). And the lightning made for it *(the user: "polish the effects")*: the flash moves to the HIT - the frame after the tip's fastest,
  where a game holds the blade - a star and a long streak along the cut (`"burst"`: true adds short bolts flung out from the tip - off: the
  user, "the flash alone, no burst"), a small
  glint the frame after; a dozen sparks flung along the cut fall from it and go out in half a second (`"sparks"` 12); and every frame's bolt is
  drawn in `"variants"` (3) - "per_frame" cells to a body frame, the crackle and the sparks a little on in each: a frame held shows them in turn,
  the lightning alive in the still picture, its brightness pulsing as well (`"pulse"` [1, 0.6, 0.85] - the user: "the motion still,
  the effect's brightness changing"). Round the body too *(the user: "lightning round her, besides the blade's trace")*: an
  AFTERIMAGE in a cut's fast frames - the body's last two poses a glowing outline of the bolt's colour, nothing where the body is now
  (`"after"` 0.5; 0 none); the BODY ALIGHT at each hit *("the character lit up, bright")* - washed with light and a halo, rising the frame
  before, brightest at the hit, gone over two after, as strong as the hit (`"glow"` 0.6); and at the strongest hits a STRIKE from the
  tip down into the ground, branching, a splash of short bolts along it, three frames (`"strike"` 0.75 - a hit at least that fast against
  the fastest; 0 none). Each its own layer (after, glow, strike), turned off by frame in bodyedit.py. Drawn by `cut`, not in 3D: a
  bolt picture laid along a sprite-sized arc was squeezed into a golden smear *(the user: "the water is a pity in this move - lightning?")*.
- Blended normally on the clear effect layer (added, they left no opacity there - the game lays the layer over the sprite anyway).
- **The bullet** *(the user: "the gun has no bullet" - "orange, like the muzzle flash")* - the "muzzle" style's `"bullet"` (`"metal"`
  #c8743a, `"length"` 0.06 and `"thick"` 0.018 of the height, `"streak"` 1.6 its length, `"color"` #ff9a2a the streak's and the burst's,
  `"speed"` 4 heights a second, `"impact"` 0.3 the burst's size; `"bullet"`: null none): `cut` draws the bullet as a real one looks *(the user,
  showing real bullets: "a bullet looks like this" - a first glowing tracer read as a blob)* - a pointed copper slug, a cylinder lit from above
  with a groove near its base, a faint orange streak behind it - as `out/<move>-bullet.png` (3 frames, 24 fps, the streak changing)
  and the burst where it lands as `out/<move>-impact.png` (5 frames). Not in the body's sheet: a bullet crosses the screen. creature.json
  `"bullet"` {file, frame, frames, fps, head (its point in the cell), dir [1, 0] (east; mirrored with the sprite), speed (px a second),
  fire [{frame, at}] - the frames the flash is in, each first of a run; `at` the muzzle in the body frame's px, as marked in bodyedit.py
  (saved again with it) or the 3D's, impact {file, frame, frames, fps, center}}: the game spawns it at `at` on that frame and moves it.
  `character.json` carries it per facing, in the play order (west mirrored, flying left); `export.py` sends it in Godot, Phaser and Unity by itself
  (`fired(bullet)` / `onShot(bullet)` / SpriteCastShooter's `Fired`, then `hit()` / `Hit()` for the burst), and hands Aseprite its strips.
- **The muzzle on the DRAWN frames** *(the user: "the drawn gun is not quite where the 3D one is - mark it on the generated pictures")* -
  `bodyedit.py`'s **Muzzle** mode, for a move with an effect: the 3D muzzle shown on each drawn frame (`"tips"` in the trail, recorded at render),
  click where the drawn gun's muzzle is (the arrow keys nudge it 0.5 px, Shift 5), Save: `out/fx-points.json`, and each effect cell moved by that
  much in the game's strip (the effect as cut kept as `<name>-trail-cut.png`); a new `cut` lays it on again. When the strips are cut at another
  size, the points move with it (their distance from the 3D muzzle scaled).

**A fight that joins** *(the user: "the cuts should flow and end - back to a standing or ready pose between them")* - one move baked by
`compose.py` from a ready stance, the attacks and the stance again (`motions/sword-fight.json`: Sword_Idle -> Sword_Attack -> Sword_Idle -> A ->
B -> C -> Sword_Idle), and the actions cut from it: `ready` (the stance, 4 frames, looped), each attack WITH its return to the stance (the slash
8 frames, the combo 10). Drawn so, the moves meet where the stance is. In `compose.py`: `"blend"` (0.2 between the stance and an attack, 0.05
between cuts that start where the one before ends), a step's `"ground": false` for a leap (and the action `"air": true`).

**A lightning dash** *(the user: "an effect like a lightning-flash dashing cut - with what we have")* - `dashfx.py`, free, for a move drawn in place
that the game carries across in an instant (a lunge, a dashing cut: Quaternius's `Sword_Dash`, baked with its ready stance by `motions/dash-fight.json`):
`python dashfx.py hero.json dash --distance 700 --cross 2,3 --land 4 --preview dash.mp4 --bg field.png`. The body crosses `--distance` px in
`--cross-time` (0.13 s) showing the `--cross` frames (the lunge held: its strides hidden by the speed), lands on `--land` and holds it `--hold` s;
left behind: a jagged bolt along the path at `--height` of the body (two strands and `--forks` branches, a glow of `--color` round a white core,
flickering out), `--ghosts` light afterimages where it passed, a flash where it left and a bigger one where it landed, sparks round the crouch
before and the landing after (Kenney's flare and arc, tinted). Written for the game: `out/<move>-dash.png` (a grid, laid in the WORLD at the dash's
start, not on the body) and `out/<move>-dash.json` - its offset from the start's anchor, 30 frames a second, a `"timeline"` of the body's frame and
its x for each effect frame, and `"strike"` (the frame it lands: the hit, the camera shake). The preview darkens the scene while the bolt is out:
on a bright meadow the bolt was lost (Rain Girl's, 288 px tall: drawn $0.07, the rest free).

## Seen from above (`"view": "above"`)
For an isometric or top-down game: the mannequin's walk rendered by a game camera 30° above (`"pitch"`), in all eight facings
(free, ~5 minutes; not rendered again while `mannequin.json` and the rig are the same), and each facing drawn on its own guide -
`walk-guide-<facing>.png`, one picture a facing (`walk --only south-east` for one; the gate names them and their cost). The prompt says
how the facing is seen ("toward the LOWER RIGHT - a three-quarter FRONT view"), and for the north facings that the character is seen
from BEHIND, the back of its hair and clothes drawn to belong to the design. The design can be drawn from the side as for a side
view - it shows WHO, not the view; a person's `design` is drawn to the mannequin standing in the south-east view.
- Every facing's guide has ONE scale, and the ground under the figure at one point of every cell: seen from above a step goes up and
  down the picture, so a frame is not stood on its lowest point. `cut` moves a person's frame across until its head is over the
  mannequin's and down until its nearer foot is on the mannequin's, brings each facing's figures to one size (the image model draws
  each picture at a size of its own: `cut` prints it when a facing is more than 3 % off), and makes the south-east facing's first frame
  `"height"` px tall.
- `out/walk-<facing>.png` - every facing on one cell size, with `"anchor"` in `creature.json`: the point of the cell that is the
  ground under the figure (where the game puts its position: the 3D ground under the mannequin's middle, a few px ABOVE the soles -
  `"sole"` in character.json is the soles' row, measure a height or a face to it) - and `out/pause-<facing>.png` (it was
  `stand-<facing>.png`), the walk's frame in which the feet pass each other: a foot is up in it. For a real standing pose add the
  action `"stand": {"between": ["idle", "idle"], "frames": 3, "words": "standing still, relaxed, both feet on the ground, arms at the
  sides"}` (~$0.07 a facing; `"idle_from"` names another): its middle frame, laid on the walk's cell by the anchors, is the idle -
  `out/idle-<facing>.png` - made again on every export (bodyedit.py lists each, and lays a walk's every-frame change of shape on it too).
  `"mirror": true` flips west, north-west and south-west from their pairs instead of drawing them.
- What `cut` evens out on a person's walk, and prints: frames drawn SHORT-LEGGED or off the ground (the image model draws a frame or two
  of a facing - mostly its first - 5-9 % shorter, the head as big; or its soles well above the others': she floats as she walks) have
  the legs under the skirt's hem stretched back to the median height of the facing and its mirror, and are put down on the ground;
  each facing is brought to the mannequin's height measured from the CROWN (bunny ears or a hat left out - measured to their tips a side
  view, both ears in a row, came out shrunk); and the heads are scaled about a neck UNDER THE CHIN (face landmarks - `pip install
  mediapipe` - 1.3 or newer, Python 3.13 too; a facing whose face is not seen takes the chin's height from the others). Without mediapipe the neck is
  measured from the crown as before, and a tall hat can put it in the face: the face over it grown, the jaw under it only widened.
- White on the figure's edge - white fur, lace, a white collar against the paper - is kept: what the AI cut-out sees as the figure, joined
  to it, comes back where the white key took it for paper.
- `step` is `[across, down]` px of a whole step on the picture: measured on the east facing as a side view's is, and turned for each
  facing on the ground seen 30° from above (south-east `[86.9, 43.4]`: 2:1, as an isometric ground). `preview` walks every facing over
  dotted ground.

Measured (the guard: cloak, buckled jerkin, pouch and keys; his design drawn from the side; GPT Image 2.6, $0.06 a facing): all eight
facings the same man - hair, beard, cloak, buckles - in the mannequin's poses, the north ones from behind with the cloak's back and the
back of the head. Moved 1-56 px across (the cloak behind pushes the body forward, as from the side) and up to 31 px down; 1.03-1.06x
the mannequin's height. Overlap 0.54-0.78; the five frames under 0.6 had the cloak flared out wide (in the pose). Drawn again on the
four-colour mannequin (the arms and the legs each their own colour): 0.55-0.83, the north-west that had been lowest 0.58-0.83. Its step against its height came
out as the side view's: 0.71 of a standing height a step with the 30° view's shortening allowed for, 0.72 from the side with its 45°
turn allowed for.
An animal from above: the fitted dog renders in all eight facings with its step measured on its paws (the boar: legs x0.44, body
x1.76, 110 px of the render a step); none has been drawn from above yet - draw one facing first and look.

### A person from above: the turnaround first
`design` for a person seen from above draws a TURNAROUND on the mannequin (~$0.09), as the 3D way's `turnaround`: the mannequin standing seen
by the game's camera from the front, its right side and behind (`turn-guide.png`), the character drawn over the three with the
mannequin's build - from `"front"` (and `"face"`) or from the words and `"style"` → `design-front.png`, `design-side.png`,
`design-back.png` (`design.png` is the front). Look at the three and show them before `walk`: the same person, the back belonging to the front, and the clothes as the user's picture
or words have them - every facing is drawn from these, so a garment changed here is changed in every one (`design --again` draws them anew). Then each facing is drawn
from the view nearest it - south, south-east, south-west: the front (and the face); east, west: the side and the front; north,
north-east, north-west: the back and the front (its clothes' colours and details) - and no other facing's sheet (a south walk given the
south-east sheet, drawn first, came back turned toward it); each prompt says these show WHO, the pose and the way it faces come from the pose sheet alone (a
seated sitter given another facing's picture turned his face that way). Actions take the nearest view and their facing's walk; seated
views the three views (and the face). A set whose design was one picture (no `design-side.png`) is drawn as before.

### A main character from above: actions in every facing, and seated *(the user: "the protagonist on the mannequin too")*
What a character over its own 3D model gets from above, on the mannequin - charpipe.py renders the mannequin's actions and its seated
pose in all eight facings, free, as it renders a character's:
- **Actions** (`"actions"`, as from the side: `"glb"` - the bundled Quaternius moves -, `"fbx"`, `"between"`, `"hold"`, `"frame_words"`,
  `"take"`, `"per_sheet"`): `mannequin` lays out `<name>-guide-<facing>-<sheet>.png` for each facing drawn, every facing at one scale with
  the ground at one point of the cell. `action SPEC <name>` (PAID, ~$0.07 a facing, more for further sheets) draws the design's facing
  first; each facing's prompt has its walk from that side beside the design (image 3: the back of the clothes and hair as already drawn)
  and says which way the move begins facing. `--only south-east` draws one facing as a sample. `cut` puts a person's head over the
  mannequin's (its feet, when the legs stand still), its lowest point on the mannequin's, brings each sheet to the WALK's size (the
  walk's scale and how much bigger than the bald mannequin it is drawn, kept in `creature.json` "mannequin" - cut the walk first), evens
  the heads over the move and over the facings -> `out/<name>-<facing>.png` on one cell, `creature.json[name]` (`facings`, `anchor`),
  and in `character.json` "actions" with the mannequin's 3D shadow under each frame. Not yet from above: `"trail"`, `"still"`, a
  shot's bullet; pixel art from above is the character's own model.
- **Seated** (`"sit": true`): `mannequin` also runs `charpipe.py sit` on the mannequin (`mannequin/render/sit-*`, its shadow and height
  map, `sit.json` with the mannequin's height for seat.py) and lays out `sit-guide-<sheet>.png`, four facings a sheet. After the walk,
  `sit SPEC` (PAID, ~$0.08 a sheet: two in eight facings, one in four) draws them with the walk beside the design. `cut` puts each on the
  seated render's canvas (`frames/sit-<facing>.png`), its head over the mannequin's and its feet on its feet, at the walk's size about
  the seat - the seated mannequin's height plus what the walk's drawing adds to the bald mannequin (hair, a hat) - and writes
  `out/sit-<facing>.png` and `"sit"` in `character.json` as charpipe.py does. `seat.py PROP.json SPEC.json` then puts it on a chair
  (reference/sitting.md); a facing flipped by `"mirror"` is its pair's seated view flipped.

## Pixel art (`"pixel": 96`)
Recommend the character's own 3D model instead, from the side or from above ([below](#pixel-art-the-characters-own-3d-model)); this runs
when the user asks for it on the mannequin. The walk drawn as pixel art, as `pixelart.py` draws a character over its render: the mannequin's frames reduced to sprite pixels (the
figure standing `pixel` px tall), laid out as a few frames a sheet in squares of Z px (one sprite pixel), and the image model asked to
draw the design (an illustration - image 2: its face, hair, outfit and colours, not its style) as pixel art ON that grid; a second
sheet goes on from the first. Each facing has its own sheets: four frames a sheet where they fit, the squares made smaller down to 6 px
for that (8 at 96 px; an east stride is wide - at 8 px it was two frames a sheet, four sheets a facing). The answers are read back on
the grid they were drawn on (pixelgrid.py, pitch_of and read), the white shut in between the legs told from white things by the AI
cut-out, every sheet brought to the first one's size - measured by the figures' HEIGHT against the guide's, frame for its own frame - each
sprite laid where it covers the guide best; then one palette for the bodies
and one for the heads ("colours", 32: a third of it the heads' - with one palette for everything the guard's eyes and brows went), the
heads' rows not cleaned of lone pixels. Works with `"view": "side"` (out/walk.png, out/stand.png) and `"view": "above"`.

Measured (the guard, south-east, 96 px, two sheets $0.14): squares drawn 9.3-9.5 px for 8 asked, so the sprites are about 85 px tall;
overlap 0.72-0.86; the face, beard, cloak and boots read well, the buckles and keys lose some detail, and the second sheet - scaled
3.5 % to the first's size before reading - is a little softer. Drawn again on the four-colour mannequin: the two sheets' figures the same
height (747-766 px) but their squares read 8.09 and 8.59 px; sized by how the SHAPE fits (pixelart.py's way) the second came out 6 %
larger and was made smaller still - its sprites 84 px beside the first's 90-94. By height: 89-94 px, all eight. Other moves (`sheet`)
are still drawn as illustrations.

**The pixel design first (`pixeldesign`, PAID ~$0.07)** *(the user: "make the pixel art with GPT first and have it draw in that style")*: the
character drawn ONCE as pixel art, standing as the mannequin stands, at the walk's size and on its grid, from the design → `design-pixel.png`.
With it there, `walk` draws every sheet AS IT (image 2: "the same outline, colours, shading, face, hair and clothes") instead of reading the
illustration again on every sheet. The rain girl at 96 px: from the illustration, the second sheet had a face of its own and one frame a back
leg bent the wrong way; from her pixel design, the same face in all eight, each 91 px tall. `design` → `mannequin` → `pixeldesign` (look at
it) → `walk`.
It is used only while it is the current one: drawn before the design (`design --again`) or for another `"pixel"`, `walk` and `action` say so
and draw from the design until `pixeldesign --again`; `design-pixel.json` keeps the grid it was drawn on, and a sheet of other squares (a facing's
own, an action's) is given it redrawn on its own squares (`design-pixel-z<Z>.png`), the same sprite pixels. Seen from above, its prompt says the
view as it is (from the pitch, turned to the design's facing), not "from the side".

**Actions as pixel art**: with `"pixel"` and `"actions"` (side view), `mannequin` lays each action out in sprite pixels as the walk
(`<name>-guide-east-<sheet>.png`), `action SPEC <name>` draws its sheets as the pixel design (~$0.07 a sheet; the rain girl's downward cut: 3) and
cuts them at the walk's size and in the walk's palette (`pixel-palette.npz`, written by the walk's cut) -> `out/<name>.png`. An action's
frames are laid across where the whole shape covers the guide best (an umbrella overhead tops the head), down by the lowest point. The
swing's trail is not drawn in pixel art yet. An action's guides are checked against the spec (its `"pixel"`, its frames): laid out for
another, `action` and `cut` stop and say to run `mannequin` again.

A person's frames are laid by the HEAD and the GROUND - the head over the mannequin's head, the lowest point (a foot) on its ground line - not
where the whole shape covers the guide best: an umbrella held out ahead, drawn at another angle than the stick, pulled the rain girl's last
three frames 3-4 px forward and one 3 px off the ground (her walk lurched), while the mannequin's head kept within a pixel. Each sprite is
laid on the guide made the size it was drawn at (laid on it as it was, a sprite 1.24x the guide's size sat anywhere in the 24 %). When the
first sheet is drawn anew the size the others are brought to is its again (`pixel-state.json` was kept from the old drawing).

## In the game
- **The walk's frame is read off the distance walked**: `frame = floor(walked / step * n) % n`, `step` from `creature.json`. The paws
  then stay where they are set down whatever the creature's speed (a charge, a slow prowl).
- **How `step` is measured** (on the mannequin's renders, by `mannequin`): only in the frames in which a foot IS on the ground, its
  place against time fitted with a straight line. An animal: the near fore and hind paws, in the frames whose phase in the renderer's
  gait (render_char.html `legPose`: the near fore leg at `(k/n + 0.75) % 1`, the near hind at `+ 0.5`, down while under 0.62) has
  them down - one slope for both (they sweep 2-6 % differently: no one step holds both still, so it splits the slide). A person: the
  near foot's HEEL while the sole is flat on the ground (its lowest point on the figures' lowest line, its lowest band as wide as the
  foot); with fewer than two such frames (a 4-frame walk) every frame it is down in - the heel, or where the heel would be under the
  toe. Checked against a 24-frame render: the stag 251 px of the render from its 8 frames / 253 from 24, the guard 420 / 422; from 6
  frames within 3 %; from 4, an animal within 2 % and a person 6 % long. It used to be the foot's whole sweep over ALL frames / the
  share of the step it is down: the stag's least x came from a frame with the paw up (3 % long), a person's foot rolls heel to toe and
  its lowest point goes forward along it (people 7-11 % short), and 6 or 4 frames missed touch-down and lift-off. A `walk-guide.json`
  measured that way is measured again by `cut`, from the same renders, and `cut` says so.
- A sheet's four frames are the game's to time: struck → staggering while it is stunned, the last two when it is beaten.
- Strips stand on the bottom of their cells (`align: bottom`; 2 px of margin) or hang from the top (`top`).

## Proportions by hand (`bodyedit.py`)
The image model draws each sheet a little differently: a hello's legs a few px shorter than the wave after it, a head a little bigger. The
user sets that right by eye: `PYTHON bodyedit.py MON.json [--port 8798]` - a local page (a server on 127.0.0.1: run it in the background,
give the address; from another computer, forward the port) - in the browser's language (English, Korean, Japanese, Spanish, Portuguese, Chinese; picked at the top). Every change shows at once as a slider moves; **confirm** keeps it, **undo**
takes the last off; one frame, or every frame of the move.
**When a move's head or proportions differ from the sheet before it**: `cut` already evens the heads from move to move to a degree, but leaves
the body as drawn - when a head is still off, or the legs or the body (shoulders to waist) come out another length than the move it follows,
tell the user to set it right here, against that move's frame shown beside. It is not much work - a box
or two a move - and as the image model (GPT Image) gets new versions, its proportions will likely hold better from sheet to sheet.
- **a box over a part** (the legs under the skirt, the body from the shoulders to the waist): its height and width 70-130 %, and a **lean**
  of -20 to +20 degrees (a parallelogram: the box's bottom stays, its top goes right for +, left for -). Taller, shorter or leaned, the feet
  stay where they stood and everything over the box moves with it; wider or narrower, the box's width eases back to the rest's at its top and
  bottom edges.
- **a polygon** (click its corners; the first again, or "close"): made smaller or bigger about its middle, the change fading out round it over
  a width set by a slider ("이음 폭", 5-80 % of its size) - a head made smaller, the neck and the hair joined to it.
- **protect boxes** (red): what a change must leave alone - a hand waved beside the head. Nothing in them changes and nothing of them is
  carried elsewhere (a box change takes them out and puts them back; a polygon's change does not read from them). Kept until cleared, saved
  with each change made while they stand.
- **beside it, any move's frame** (the next move's first by default) on the same ground line, the box's lines carried across - lengths
  compared row by row; **above, the two moves played one into the other**, round and round, close up; **below, every move as they join**
  (the walk, then each move that starts from the one before).
- **how far a move carries the character across** over its frames (the walk: its step; the rest 0) - `"move"` in `character.json`, the
  game moving the sprite that much as it plays.
- **erasing** (apart from the shape): white left over - paper between the legs, a speck - taken out by a plain round **eraser** (1-40 px, dragged), by **magic** (click it: the patch of
  colours like it that touches the click, within a likeness set by a slider, or every such pixel of the frame; its light rim with it) or by a
  **polygon** - on the frame shown only (white left over sits in a different place in each). (Over a character's own 3D model the same is `touchup.py`; pixel art, `pixeledit.py`.)
- **zoom** 1-8x (the pixels sharp from 4x), to erase precisely; **a backdrop** to see white by - checker, dark, pink, green, blue, black or any colour (kept for next time).
- **which frames play, in what order**: the **play order** row under the frames. Each played frame has ◀ ▶ (move it), ⧉ (copy it - the copy goes right after, so a frame can hold or come back) and ✕ (take it out); **+ N** under a frame adds it at the end, **All in order** starts again. The long play and the close-up loop follow it at once; **Save** keeps it for the game (`out/plays.json`, any order and repeats; `character.json` and the strips made again). Nothing is redrawn or thrown away.
- **"before"** shows the cut as it was.

**Save** writes `out/<move>.png`; the cut is kept as `out/<move>-cut.png` and the changes as a list, `out/<move>-edits.json`, laid on
every new `cut` again (made with the room over the head the cut had - moved with it if that changes). The moves' carry: `out/moves.json`.

**`"body_fix"`** in the spec - what `cut` sets right by itself before that: `true` (default) the heads sized to the move next to them, the
height kept, and the feet of a move whose legs stand still kept in their place (the body below the head as drawn - lengthening it joint
to joint to the move before was taken out in 0.34.8: it looked worse than the drawing; set a length by hand in `bodyedit.py`);
`"feet"` only the feet of a move whose legs stand still (on the ground, in their place) - the rest left to `bodyedit.py`; `false` the cut
as drawn. A person's frames have 8 % of room over the head either way.

**`"take": [1, 3, 5]`** in an action: only those of its drawn frames kept (from 0), in that order - a stop drawn in 6 frames played in 3,
nothing drawn again.

**Effects in the editor** *(the user: "does the editor show the effects? turn them off and on frame by frame")* - a move's effect is drawn
over its frames in the thumbnails, the play order and both plays (its "per_frame" cells in turn, as a game shows them; **Effects** hides
them). Under each frame, **⚡ on / off** turns the effect off on that drawn frame - saved at once to `out/fx-off.json` {move: [frame, ...]},
those cells made empty in the game's strip (`out/<move>-trail-full.png` keeps it whole) and laid on again after every `cut`.
And by KIND *(the user: "by kind too")*: a lightning's effect is cut in layers - `out/<move>-trail-layers/`: `3d` (the sparks and glints the
3D lets go off the blade), `bolt` (the blade's bolt, its crescent and glow, flickering out), `flash` (the hit's star and streak), `ring`, `sparks`
(falling) - laid together into the game's strip. Under the thumbnails, each kind's checkbox for the frame being set, and for every frame;
`out/fx-off.json` {move: {"*": [frames] - all of it, "ring": [frames], ...}}.

## What `cut` finishes, as charpipe.py's `finish` does for a character over its own 3D model
- **The engines' files for every set**: `out/character.json` - a side view (painted or pixel art, a person or a creature: east as cut, west
  its mirror, every cell even about its anchor) or from above (every facing on one cell) - so `export.py <name>/out` packs it for Godot,
  Phaser, Unity and Aseprite. (It was a side-view painted person's only.)
- **Shadows from above** (`frame_shadow`): the mannequin's own 3D shadow (charpipe.py's render, `walk-<facing>-<k>-s.png`), rendered from a
  sun `"sun_disc"` in RADIUS - 4.5 degrees, a sun 9 degrees across (the real sun's radius, 0.27, gives a sharp edge; 64 points across a wide one, not 16, or it shows stripes) -
  and laid under each drawn frame by the cut's own scale (`render_scale` in creature.json), its ground on the anchor. From the big sun it is
  sharp at the feet and spreads soft further out, so a cloak or the hair, not on the bald mannequin, sit inside its softness *(the user:
  "render the mannequin's shadow with a bigger light and use that")*. Soft BECAUSE the character's shape is not the mannequin's: for a sharper
  shadow that follows the character exactly, recommend its own 3D model with Tripo from the start (charpipe.py) - while saying we are not
  sure a shadow matters that much *(the user)*. If the character's silhouette is close to the mannequin's (fitted clothes, short hair), a smaller sun is fine
  (`"sun_disc": 2`, or 0.27) and sharper - docs/shadow-sun-sizes.png shows one shadow at 0.27, 2, 4.5 and 8 degrees of radius. A facing flipped from its pair (`"mirror"`) gets its own facing's 3D
  shadow too - the mannequin is rendered in all eight; only where no 3D shadow was rendered is the drawing cast as the light falls (`shadow_fit`). Pixel art's cut at half: crisp. **A side view casts none**
  (its camera at the ground's level, as charpipe.py casts none there).
- **The held thing against the 3D** (charpipe.py's `held_cover`): the magenta stick's part off the body in the guide, and the share of it the
  drawing covers (a little slack, and the drawing may lie up to 6 % of the figure's height off the stick's place: a knight's sword longer
  than the stick, a hand drawn a few px aside - with no such slack every frame of the rain girl's cuts was named though each pointed as the
  3D's) - frame by frame, for the walk, each action and pixel art; a frame under 0.5 is named (`walk --again`, `action <name> --again`).
  It names the iso pixel umbrella hanging down in frames 6-8 (0.17, 0.08, 0.07) where the 3D swung it forward, and none of the castle
  game's 3 looks x 9 moves.
- **A person's heads evened**: over a walk's frames (CL.steady), over the rows of a sheet seen from above (each row's figures to the facing's
  size first) and over the facings (`heads_over_facings`: each facing's head against the mannequin's in the same frames, brought to their
  middle, at most 10 % - the guard's: south x0.90 ... west x1.03).

## Pixel art: the character's own 3D model
The mannequin is for painted sprites, from the side and from above. Pixel art - from the side or from above - is made over the character's
own 3D model (the user, 2026-11-29: "pixel style, all of it, with Tripo for now"). From above it broke: reduced to sprite pixels, the held thing is a line one pixel wide, and the image model does not follow its angle - the rain girl's
umbrella hung down in three frames of eight where the 3D swung it forward, drawn from the illustration or from her pixel design alike (a
painted guard from above followed his sword in every frame). From the side the walk's legs came out wrong in places, redrawn
before they held. For pixel art, make the character's own 3D model (`charpipe.py`) and draw it with `pixelart.py` - the Rain Girl game was
made that way. `mannequin` says so when a spec asks for `"pixel"` (`"pixel_ok": true` to go on quietly).

## What was measured (one game, GPT Image 2.6)
- **The mannequin is followed closely** (a guide of stick skeletons was built too and never drawn from): the stone wolf's 8 frames came out at the mannequin's
  places within 3 px, near legs light, far legs dark, the same wolf in every frame.
- **Without fitting, every creature gets a dog's legs.** Drawn on the dog as it is, a short-legged boar and a long-legged stag both
  came out with legs of a dog's length - the drawing puts each paw where the mannequin's paw is. With the mannequin fitted (boar: legs
  x0.44, body x1.76; stag: legs x2.32) each kept its own build. Always `mannequin` (it fits) before `walk`.
- **The mannequin's tail leaked**: a stag with a short scut got a wolf's brush. The mannequin is rendered without a tail.
- **One mannequin per way of standing.** The dog serves what stands on straight legs under its body (wolf, boar, stag). A salamander -
  low, its legs out to the sides - came out standing tall on straight dog legs, and its build cannot be read off the design either
  (the feet are not under the body). A sprawler needed its own mannequin AND its own gait: the lizard (0.33). A monitor lizard on it: four
  legs and its tail in all 8 frames, its overlap with the mannequin 0.75-0.82.
- **An unfitted mannequin's build is what gets drawn.** A tarantula with short thick legs drawn on the plain spider came out with the
  spider's long arched legs; a cave spider's pea of a body grew to the spider's belly. Fitted (legs x0.73, thicker x1.9), the tarantula
  kept its own.
- A head carried under the back's line (a boar's): the mannequin's neck is only made as low as it goes; the head is the design's.
- **The cut-out.** The paper's white joined to the picture's edge goes (so a spray of drops, a wisp of mist, scattered leaves stay - an AI
  cut-out alone drops loose pieces), and the paper SHUT IN between limbs goes too: it is the white where SpriteCast's AI cut-out (BiRefNet,
  as for a character's frames) sees no figure, so white clothes and pale coats stay. With the white key alone a herbalist stood with a white
  panel between her legs and a stag walked with one between its forelegs. The AI is run on each cell (a sheet's figure) alone, as it
  always was, but only on a cell with white of 12 px or more shut in - with none it could take nothing away - and what it gives is kept
  beside the drawing (`walk-drawn-ai.png`, `<sheet>-drawn-ai.png`, `design-ai.png`, each cell's box written in; made again when the
  drawing changes), so a second `cut` runs it on nothing. (Run once on a whole walk or sheet, 1536 px squeezed into its 1024, it took
  the pale of a mist for paper: 710 px of holes in the stag's misty sheet.) **onnxruntime is needed**: without it `cut` stops and says so, as a character's `finish`
  does (`doctor.py`); `SPRITECAST_KEY=white` cuts by pure paper white alone, on purpose. What is left of the paper at a gap's edge - a speck under 12 px, or the
  rim the AI's 3 px of grace kept - is peeled off too: near-white the AI sees no figure in and that touches what is not figure, three
  passes, then any near-white speck wholly outside the AI's figure *(the user: white pixels left on the new guard and herbalist - 14 and 37
  of them; after it 0 and 1, an eye's white)*. The AI is asked for whenever any near-white is shut in (it was only for 12 px or more).
- A long sword held out over the next figure (their columns overlap, but they do not touch): each figure is cut as its own pieces, not a
  rectangle - the four biggest, and every loose strand given to the nearest *(the user: "the sword runs into the next frame")*.
- A sheet's figures sometimes touch (a spray of drops reaching the next figure): the sheet is then cut at the emptiest columns near
  its quarter lines, and `cut` says so - look at the strip. Very pale things (mist) lose their faintest parts to the white.

## The mannequins, and making another
`mannequins/dog.glb` was made once: one picture ("a plain MANNEQUIN of a four-legged animal: a
featureless sculpted figure of a medium-sized dog of a wolf's build, all of one smooth matte light grey material ... NO fur, no eyes,
no nose, no mouth ... front, right side, back"), cut into views and given to Tripo's multiview model (30 credits). No rig is bought:
its skeleton is found from the mesh and it walks in SpriteCast's animal gait (character.md, Animals).
`man.glb`, `woman.glb`, `child.glb` the same way ("a featureless sculpted figure of an adult MAN ... COMPLETELY BALD ... a simple blank
face ... no clothes and no anatomy drawn: a smooth, plain, modest doll-like body", front / side / back in an A-pose), then Tripo's model
and rig with its walk and standing clip (75 credits each). `isoprop.py`'s standing person is the same figures, posed.
The builds after them (0.37: muscular, heavy, old, tall, idol and curvy men and women, a dwarf, a giant, a chibi, a toddler) the same way,
with API credits Tripo gave - the build's words in place of the man's, and plain close-fitting shorts of the same grey (a woman a sports
top too): Tripo turned down a bare muscular figure as against its content policy.

`lizard.glb`: a turnaround of a plain grey lizard ("a featureless sculpted figure ... an egg of a head", front and back only - a side view
drawn with them disagreed with the front), Tripo's multiview model (20 credits) and its quadruped rig (25 credits). Two stubs under the belly
that read as an extra hind leg were pressed into the body and the bones that held them taken off; no walk clip is kept - the walk is
made in render_char.html. (Tripo's own walk for it, 10 credits, folded its hind half.)

Another build that also stands on straight legs does not need another mannequin - fitting covers it. For your own: an animal project
(`"kind": "animal"`) whose turnaround is a plain figure like that one → `charpipe.py model` → `"mannequin": "path/to/model.glb"` in
the creature's spec. In a character spec, `"mannequin": true` renders an animal as the grey figure with coloured legs and no tail,
and `"fit": {"leg": .., "body": .., "nose_up": .., "nose_out": ..}` stretches it; `creature.py mannequin` writes both.

`headedit.py SPEC.json [--ref OTHER/out]` (a head's size and neck line per facing, frame by frame) reads a person drawn on the mannequin seen
from above too: each facing's walk as it is now (bodyedit.py's changes laid on), the neck line under the chin found in each frame (else at the
facing's soles-to-chin height), the walk playing beside another character - a Tripo-made one's out/ - at the same height. Save writes the heads as
bodyedit.py changes, one a frame (`{"frame": k, "head": c, "neck_y": row, "band": k}` in out/walk-<facing>-edits.json, so `cut` lays them on again with
the rest), makes the strip and the export again; out/pause-<facing>.png is the walk's own frame (`from_frame`), so it takes that frame's head.
Close bodyedit.py's page while headedit.py's is open: a save there writes the list it loaded, without the heads set since. A side view: a box over
the head in `bodyedit.py` makes one bigger or smaller.
