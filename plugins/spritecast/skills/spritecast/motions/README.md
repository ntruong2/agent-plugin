# Moves that come with SpriteCast

Free moves anyone may use (CC0), ready for `addclip.py` and `compose.py` - no download, no account.
Their bones are read as Mixamo's by `addclip.py`; carried onto any SpriteCast mannequin or rigged character.

## Quaternius - Universal Animation Library 1 and 2 (Standard)
By **Quaternius** - https://quaternius.com - CC0 1.0 (`quaternius/License.txt`). The full packs (more moves, the Blender source) are
on itch.io: https://quaternius.itch.io/universal-animation-library and https://quaternius.itch.io/universal-animation-library-2 .
Support the author: https://www.patreon.com/quaternius

- `quaternius/UAL1_Standard.glb` (42 clips), `quaternius/UAL2_Standard.glb` (42 clips) - in place
- `quaternius/UAL1_Standard_RM.glb`, `quaternius/UAL2_Standard_RM.glb` - the same clips with their root motion (`compose.py`'s `"travel"`)

UAL1: Crouch_Fwd_Loop, Crouch_Idle_Loop, Dance_Loop, Death01, Driving_Loop, Fixing_Kneeling, Hit_Chest, Hit_Head, Idle_Loop, Idle_Talking_Loop, Idle_Torch_Loop, Interact, Jog_Fwd_Loop, Jump_Land, Jump_Loop, Jump_Start, PickUp_Table, Pistol_Aim_Down, Pistol_Aim_Neutral, Pistol_Aim_Up, Pistol_Idle_Loop, Pistol_Reload, Pistol_Shoot, Punch_Cross, Punch_Jab, Push_Loop, Roll, Sitting_Enter, Sitting_Exit, Sitting_Idle_Loop, Sitting_Talking_Loop, Spell_Simple_Enter, Spell_Simple_Exit, Spell_Simple_Idle_Loop, Spell_Simple_Shoot, Sprint_Loop, Swim_Fwd_Loop, Swim_Idle_Loop, Sword_Attack, Sword_Idle, Walk_Formal_Loop, Walk_Loop

UAL2: Chest_Open, ClimbUp_1m, Consume, Farm_Harvest, Farm_PlantSeed, Farm_Watering, Hit_Knockback, Idle_FoldArms_Loop, Idle_Lantern_Loop, Idle_No_Loop, Idle_Rail_Call, Idle_Rail_Loop, Idle_Shield_Break, Idle_Shield_Loop, Idle_TalkingPhone_Loop, LayToIdle, Melee_Hook, Melee_Hook_Rec, NinjaJump_Idle_Loop, NinjaJump_Land, NinjaJump_Start, OverhandThrow, Shield_Dash, Shield_OneShot, Slide_Exit, Slide_Loop, Slide_Start, Sword_Block, Sword_Dash, Sword_Heavy_Combo, Sword_Regular_A, Sword_Regular_A_Rec, Sword_Regular_B, Sword_Regular_B_Rec, Sword_Regular_C, Sword_Regular_Combo, TreeChopping_Loop, Walk_Carry_Loop, Yes, Zombie_Idle_Loop, Zombie_Scratch, Zombie_Walk_Fwd_Loop

## RobotExpressive
Model and moves by **Tomás Laulhé** (Quaternius), CC0 1.0; converted to glTF by Don McCurdy for three.js's examples
(`robotexpressive/README.md`). Its Wave and ThumbsUp: take the ARMS only, on a person's standing body (`compose.py` `"arms"`).

RobotExpressive: Dance, Death, Idle, Jump, No, Punch, Running, Sitting, Standing, ThumbsUp, WalkJump, Walking, Wave, Yes

## An example
`greet-thumbsup.json` - the README's anime woman: her walk turning toward us as she stops, then a thumbs-up.
    python compose.py SPEC.json motions/greet-thumbsup.json greet --preview greet.mp4
