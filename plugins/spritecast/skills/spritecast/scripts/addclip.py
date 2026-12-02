"""An animation from an FBX (Mixamo's "without skin" download, any skeleton with the same bone names) put into a character's rig
as one more clip - so `charpipe.py render --only NAME`, the depth pass and pixelart.py use it like the clips the rig came with.
    python addclip.py SPEC.json Throw.fbx throw                -> <character>/rig/rig-<name>.glb  (give it to the spec as "rig_glb"
                                                                  and add the action; this prints both lines)
    python addclip.py SPEC.json wave.bvh wave                  a BVH of SOMA's skeleton (Kimodo: NVIDIA's motion made from words, exported
                                                                  with --bvh --bvh_standard_tpose), its joints read by Mixamo's names
    python addclip.py SPEC.json UAL1_Standard.glb#Walk_Loop walk  a clip of a rig with Unreal's bone names (Quaternius's Universal Animation
                                                                  Library, CC0): pelvis, spine_01, upperarm_l ... read as Mixamo's
    python addclip.py SPEC.json other-rig.glb#jump_cut jump_cut   a clip of ANOTHER rig (its bones named as Mixamo's: a Tripo rig) - a move
                                                                  made there from several clips (a cut joined to the next) carried as one
How: the FBX is read in the browser (three's FBXLoader, in vendor/), its motion carried over BY DIRECTION: every bone of the rig is
  turned, parents first, to point where the FBX's same bone points (to the same child), in the two bodies' own frames - so rest poses
  need not match (Mixamo's T-pose, a rig's A-pose) and neither does the way the FBX stands in its file (a download WITH its character
  keeps its bones out of the bind pose: carried turn by turn from that "rest", the arms stood out from the body). The hips and the
  head turn as the FBX's turn from its first frame; the hips' travel is scaled by the two skeletons' hip heights.
Sampled at 30 a second and written into a copy of the rig's GLB as a new animation.
    python addclip.py SPEC.json UAL1_Standard.glb#Walk_Formal_Loop walk --upright 6,10 --ground
                                                                  the fixes: --upright A,B the spine A° and the neck and head B° straighter (Quaternius stoops);
                                                                  --stance K the feet K hip-widths apart (a wide-legged idle - one move's own); --ground the
                                                                  lowest point kept on the ground, smoothed (a planted foot that rose through the step)
    python addclip.py SPEC.json Throw.fbx throw --clear-head 40   for a big-headed character: a hand raised past the ear swings its arm
                                                                  out by up to 40 degrees, so it does not go into the head"""
import base64, json, struct, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; REPO = HERE
sys.path.insert(0, str(REPO))
import charpipe as CP, browser as BROWSER   # noqa: E402

PAGE = r"""<!doctype html><html><head><meta charset="utf-8">
<script type="importmap">{"imports": {"three": "./vendor/three/three.module.js", "three/addons/": "./vendor/three/addons/"}}</script></head><body>
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';
import { BVHLoader } from 'three/addons/loaders/BVHLoader.js';
// (a BVH of SOMA's skeleton - Kimodo's, NVIDIA's motion from words - its joints by Mixamo's names: SOMA counts the hand's bones from the
//  palm, Mixamo from the first knuckle; SOMA's thigh is "Leg" and its shin "Shin"; its second neck bone and the eyes and jaw are left out)
const SOMA = { Spine1: 'Spine', Spine2: 'Spine1', Chest: 'Spine2', Neck1: 'Neck', HeadEnd: 'HeadTop_End', LeftLeg: 'LeftUpLeg', LeftShin: 'LeftLeg',
  RightLeg: 'RightUpLeg', RightShin: 'RightLeg', LeftToeEnd: 'LeftToe_End', RightToeEnd: 'RightToe_End' };
for (const s of ['Left', 'Right']) for (const f of ['Index', 'Middle', 'Ring', 'Pinky']) { SOMA[`${s}Hand${f}1`] = `${s}Hand${f}0`; SOMA[`${s}Hand${f}2`] = `${s}Hand${f}1`;
  SOMA[`${s}Hand${f}3`] = `${s}Hand${f}2`; SOMA[`${s}Hand${f}4`] = `${s}Hand${f}3`; SOMA[`${s}Hand${f}End`] = `${s}Hand${f}4`; }
const bvhScene = async (url) => {
  const b = await new BVHLoader().loadAsync(url), root = new THREE.Group(), ren = {};
  for (const o of b.skeleton.bones) { const m = SOMA[o.name] ?? o.name; ren[o.name] = m; o.name = m; }
  for (const tr of b.clip.tracks) { const [bn, pr] = tr.name.split('.'); tr.name = (ren[bn] ?? bn) + '.' + pr; }
  root.add(b.skeleton.bones[0]); root.animations = [b.clip]; return root;
};
const key = (n) => n.replace(/^mixamorig\d*:?/i, '');
window.retarget = async (rigUrl, fbxUrl, fps, headDown, clearHead, clipName, fix = null) => {
  // (a clip of another rig - a GLB, by its name - is read as an FBX is: its scene's bones and that animation)
  const g = await new GLTFLoader().loadAsync(rigUrl), other = clipName ? await new GLTFLoader().loadAsync(fbxUrl) : null;
  const fbx = other ? other.scene : fbxUrl.endsWith('.bvh') ? await bvhScene(fbxUrl) : await new FBXLoader().loadAsync(fbxUrl);
  if (other) fbx.animations = other.animations;
  // (Blender's ".L" names - three.js's RobotExpressive, by Tomás Laulhé, CC0: its Wave - read as Mixamo's; its hand is the middle palm bone)
  if ((fbx.getObjectByName('UpperArm.L') || fbx.getObjectByName('UpperArmL')) && !fbx.getObjectByName('LeftArm')) {
    const RB = { Abdomen: 'Spine', Torso: 'Spine2' }, ren = {};
    for (const [s, S_] of [['L', 'Left'], ['R', 'Right']]) Object.assign(RB, { [`Shoulder.${s}`]: `${S_}Shoulder`, [`UpperArm.${s}`]: `${S_}Arm`, [`LowerArm.${s}`]: `${S_}ForeArm`,
      [`Palm2.${s}`]: `${S_}Hand`, [`Middle1.${s}`]: `${S_}HandMiddle1`, [`Middle2.${s}`]: `${S_}HandMiddle2`, [`Index.${s}`]: `${S_}HandIndex1`, [`Index2.${s}`]: `${S_}HandIndex2`,
      [`Thumb.${s}`]: `${S_}HandThumb1`, [`Thumb2.${s}`]: `${S_}HandThumb2`, [`UpperLeg.${s}`]: `${S_}UpLeg`, [`LowerLeg.${s}`]: `${S_}Leg`, [`Foot.${s}`]: `${S_}Foot` });
    const san = (n) => n.replace(/[\[\]\.:\/]/g, '');          // (three's own names for a track: the dots taken out)
    fbx.traverse((o) => { const m = RB[o.name] ?? RB[Object.keys(RB).find((k) => san(k) === o.name)]; if (m) { ren[o.name] = m; o.name = m; } });
    for (const a_ of fbx.animations) for (const tr of a_.tracks) { const i = tr.name.lastIndexOf('.'), bn = tr.name.slice(0, i); if (ren[bn]) tr.name = ren[bn] + tr.name.slice(i); }
  }
  // (Unreal's bone names - Quaternius's Universal Animation Library, CC0 - read as Mixamo's: pelvis -> Hips, upperarm_l -> LeftArm ...)
  if (fbx.getObjectByName('pelvis') && !fbx.getObjectByName('Hips')) {
    const UE = { pelvis: 'Hips', spine_01: 'Spine', spine_02: 'Spine1', spine_03: 'Spine2', neck_01: 'Neck', head: 'Head' }, ren = {};
    for (const [s, S_] of [['l', 'Left'], ['r', 'Right']]) {
      Object.assign(UE, { [`clavicle_${s}`]: `${S_}Shoulder`, [`upperarm_${s}`]: `${S_}Arm`, [`lowerarm_${s}`]: `${S_}ForeArm`, [`hand_${s}`]: `${S_}Hand`,
        [`thigh_${s}`]: `${S_}UpLeg`, [`calf_${s}`]: `${S_}Leg`, [`foot_${s}`]: `${S_}Foot`, [`ball_${s}`]: `${S_}ToeBase`, [`ball_leaf_${s}`]: `${S_}Toe_End` });
      for (const f of ['index', 'middle', 'ring', 'pinky', 'thumb']) for (let k = 1; k <= 4; k++)
        UE[`${f}_0${k}${k === 4 ? '_leaf' : ''}_${s}`] = `${S_}Hand${f[0].toUpperCase() + f.slice(1)}${k}`;
    }
    fbx.traverse((o) => { const m = UE[o.name] ?? UE[o.name.toLowerCase()]; if (m) { ren[o.name] = m; o.name = m; } });
    for (const a_ of fbx.animations) for (const tr of a_.tracks) { const i = tr.name.lastIndexOf('.'), bn = tr.name.slice(0, i); if (ren[bn]) tr.name = ren[bn] + tr.name.slice(i); }
  }
  const clip = clipName ? fbx.animations.find((a) => a.name === clipName) : fbx.animations.sort((a, b) => b.duration - a.duration)[0];
  if (!clip) throw new Error(`no clip "${clipName}" in it: ${fbx.animations.map((a) => a.name).join(', ')}`);
  const T = {}, S = {}; let skel = null;
  g.scene.traverse((o) => { if (o.isBone) T[key(o.name)] = o; if (o.isSkinnedMesh && !skel) skel = o.skeleton; });
  // (the FIRST bone of a name, as the animation's own binding finds it: a download WITH its character has a skeleton per mesh - the
  // last of a name was one the clip does not move, and the bind pose was read as the motion)
  fbx.traverse((o) => { if ((o.isBone || o.type === 'Bone') && !S[key(o.name)]) S[key(o.name)] = o; });
  if (skel) skel.pose();                                   // the rig in its rest pose
  g.scene.updateMatrixWorld(true); fbx.updateMatrixWorld(true);
  const names = Object.keys(T).filter((n) => S[n]);
  const wq = (o) => o.getWorldQuaternion(new THREE.Quaternion()), wp = (o) => o.getWorldPosition(new THREE.Vector3());
  // BY DIRECTION (the user's "Standing Idle", a Mixamo download WITH its character: carried over turn by turn, from the FBX's rest,
  // it held the arms out from the body - the FBX's bones do not stand in their bind pose, and a turn "from rest" is then from the
  // wrong place). Each bone of the rig is turned so that it points where the FBX's same bone points - to the same child, up the
  // spine where there is a choice - parents first; rest poses do not have to match (T-pose against A-pose). The two bodies' frames
  // (up: hips to head, right: one thigh to the other) are matched once, so a skeleton facing another way is no matter. What has
  // no child in both (the head's top, a fingertip) and the hips and the head are turned as the FBX's turn from its first frame.
  const under = (o, p) => { for (let q = o.parent; q; q = q.parent) if (q === p) return true; return false; };
  const SPINE = ['Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'HeadTop_End'], PREF = { LeftHand: 'LeftHandMiddle1', RightHand: 'RightHandMiddle1' };
  const child = (n) => { if (PREF[n] && T[PREF[n]] && S[PREF[n]]) return PREF[n]; const cs = T[n].children.map((x) => key(x.name)).filter((k) => T[k] && S[k] && under(S[k], S[n])); return cs.find((k) => SPINE.includes(k)) || cs[0]; };
  const order = names.slice().sort((a, b) => { let da = 0, db = 0; for (let p = T[a]; p; p = p.parent) da++; for (let p = T[b]; p; p = p.parent) db++; return da - db; });
  const restL = {}; for (const n of order) restL[n] = T[n].quaternion.clone();
  const frameOf = (B, upW = null) => { const up = upW ? upW.clone() : wp(B.Head).sub(wp(B.Hips)).normalize(), r = wp(B.RightUpLeg).sub(wp(B.LeftUpLeg)); r.sub(up.clone().multiplyScalar(r.dot(up))).normalize();
    const f = new THREE.Vector3().crossVectors(r, up); return new THREE.Matrix4().makeBasis(r, up, f); };
  const groundS0 = (() => { const v = ['LeftToeBase', 'RightToeBase', 'LeftFoot', 'RightFoot'].filter((n) => S[n]).map((n) => wp(S[n]).y); return v.length ? Math.min(...v) : 0; })();
  const hipS0 = wp(S.Hips), hipT0 = wp(T.Hips), ground = (B) => Math.min(...['LeftToeBase', 'RightToeBase', 'LeftFoot', 'RightFoot'].filter((n) => B[n]).map((n) => wp(B[n]).y));
  const Ft = frameOf(T);
  // (a BVH's up is the world's (+Y), not hips to head: Kimodo's zombie leans 35° forward from the start - read as upright, its walk climbed off
  //  the top of the picture and its body leaned back; its rest T-pose faces another way than its motion, so left and right are its first frame's)
  const isBvh = fbxUrl.endsWith('.bvh');
  // (a GLB's clip counted from its rig's REST - the way it stands - not its first frame: Quaternius's combo cuts B and C start with the body
  //  already turned from the cut before; taken as "forward", the whole cut came out turned, the arms twisted against the body)
  const restFrame = other ? frameOf(S, new THREE.Vector3(0, 1, 0)) : null, restS = {}; if (other) for (const n of order) restS[n] = wq(S[n]);
  // (played ONCE and held at its end: on repeat, the last sample - at the clip's full length - wrapped round to its first, and every carried
  //  clip ended on its starting pose: Quaternius's cut A ended standing, and the combo stood up between A and B)
  const mixer = new THREE.AnimationMixer(fbx); { const a_ = mixer.clipAction(clip); a_.setLoop(THREE.LoopOnce); a_.clampWhenFinished = true; a_.play(); } mixer.setTime(0); fbx.updateMatrixWorld(true);
  // (and a GLB's: glTF is +Y up; hips to head leaned Quaternius's walk 10° back - the head stands a little before the pelvis - and the knees came up
  //  as on a hill: the thigh at 59° from straight down against the clip's 50°)
  const Fs0 = restFrame || frameOf(S, isBvh ? new THREE.Vector3(0, 1, 0) : null), Mm = Ft.clone().multiply(Fs0.clone().transpose()), M = new THREE.Quaternion().setFromRotationMatrix(Mm), Mi = M.clone().invert();
  const S0 = {}; for (const n of order) S0[n] = other ? restS[n] : wq(S[n]);           // the FBX's first frame: the hips' and the head's turns are counted from it
  // (the hips' height counted from the other rig's REST - it stands there - for a GLB's clip or a BVH: counted from the clip's first frame, a
  //  roll that starts crouched - Quaternius's, the pelvis at 0.51 of its 0.88 - rolled 0.4 of a height up in the air; an FBX keeps the first frame:
  //  a Mixamo download WITH its character does not stand in its bind pose)
  const fromRest = !!other || isBvh, hipS00 = fromRest ? hipS0.clone() : wp(S.Hips), ratio = (hipT0.y - ground(T)) / (hipS00.y - (fromRest ? groundS0 : ground(S)));
  const n = Math.max(2, Math.round(clip.duration * fps) + 1), out = { duration: clip.duration, n, bones: {}, hips: [], names: order, ratio,
    facing: { rig: wp(T.LeftUpLeg).sub(wp(T.RightUpLeg)).normalize().toArray(), fbx: wp(S.LeftUpLeg).sub(wp(S.RightUpLeg)).normalize().toArray() } };
  for (const b of order) out.bones[b] = [];
  // (the same rig: every bone of the rig in it, by name, each standing where the rig's does - to a thousandth of the hips' height)
  const same = !!other && order.every((n) => n === 'Hips' || S[n] && S[n].position.distanceTo(T[n].position) < 1e-3 * Math.max(1e-6, T.Hips.position.length()) + 1e-6) && Object.keys(T).length === Object.keys(S).length;
  out.same = same;
  const restW = {}; g.scene.updateMatrixWorld(true); for (const b of order) restW[b] = wq(T[b]);
  for (let i = 0; i < n; i++) {
    mixer.setTime(clip.duration * i / (n - 1)); fbx.updateMatrixWorld(true);
    const W = {};
    if (same) {          // THE SAME RIG (a clip baked on this very mannequin): its turns copied as they are - carried by direction again, a thumb's
      // twist and the finger tips were lost a second time (the thumbs-up's hand came out another shape than in the clip)
      for (const b of order) { const q = S[b].quaternion; out.bones[b].push(q.x, q.y, q.z, q.w); }
      out.hips.push(S.Hips.position.x, S.Hips.position.y, S.Hips.position.z); continue;
    }
    for (const b of order) {               // parents first: a bone's new world turn, then its local one
      const par = T[b].parent, pk = par && key(par.name);
      const pw = W[pk] ? W[pk] : (par ? wq(par) : new THREE.Quaternion());
      const guess = pw.clone().multiply(restL[b]);
      const c = child(b), free = b === 'Hips' || b === 'Head' || !c;
      if (free) {
        // its turn since the FBX's first frame, carried into the rig's frame: the hips from their rest; anything else (the head)
        // by what it turned beyond its parent, on top of where the rig's parent now has it
        const turn = (x) => M.clone().multiply(wq(S[x]).multiply(S0[x].clone().invert())).multiply(Mi);
        if (b === 'Hips') W[b] = turn(b).multiply(restW[b]);
        else { let pp = S[b].parent; while (pp && !S0[key(pp.name)]) pp = pp.parent;          // (the nearest carried bone over it: SOMA's head hangs from a
          //  second neck bone the rig has not - from that one, the head's whole turn was laid on the neck's again: it looked about as she walked)
          const sp = pp && key(pp.name), extra = sp && S0[sp] ? turn(sp).invert().premultiply(turn(b)) : turn(b); W[b] = extra.multiply(guess); }
      } else {
        const want = wp(S[c]).sub(wp(S[b])).applyMatrix4(new THREE.Matrix4().extractRotation(Mm)).normalize();
        const now = T[c].position.clone().applyQuaternion(guess).normalize();
        W[b] = new THREE.Quaternion().setFromUnitVectors(now, want).multiply(guess);
      }
      const l = pw.clone().invert().multiply(W[b]);
      if (headDown && (b === 'Neck' || b === 'Head')) {      // the renderer lifts every clip's head by "head_up" (a Tripo walk looks down); this clip does not need it: taken off here
        const ax = new THREE.Vector3(-1, 0, 0).applyQuaternion(pw.clone().invert()).normalize(); l.premultiply(new THREE.Quaternion().setFromAxisAngle(ax, -(b === 'Neck' ? 0.4 : 0.6) * headDown * Math.PI / 180));
        W[b] = pw.clone().multiply(l);
      }
      out.bones[b].push(l.x, l.y, l.z, l.w);
    }
    const P = hipT0.clone().add(wp(S.Hips).sub(hipS00).applyMatrix4(new THREE.Matrix4().extractRotation(Mm)).multiplyScalar(ratio)); T.Hips.parent.worldToLocal(P); out.hips.push(P.x, P.y, P.z);
    // A BIG HEAD IN THE HAND'S WAY (a character three heads tall: the clip was made for a small head, and a hand raised past the ear
    // goes into the skull): while a hand is above the head's joint its upper arm is swung outward, away from the head, by up to
    // `clearHead` degrees - nothing below that height is changed, and the swing eases in and out with the hand's height. It is the line
    // from the shoulder to the HAND that is swung (the elbow is bent then: the upper arm alone swung out left the hand at the ear).
    if (clearHead && T.Head && T.HeadTop_End) {
      for (const b of order) { const q = out.bones[b]; T[b].quaternion.set(q[q.length - 4], q[q.length - 3], q[q.length - 2], q[q.length - 1]); }
      T.Hips.position.copy(P); g.scene.updateMatrixWorld(true);
      const head = wp(T.Head);
      for (const side of ['Right', 'Left']) {
        const A = T[side + 'Arm'], F = T[side + 'ForeArm'], Hd = T[side + 'Hand']; if (!A || !F || !Hd) continue;
        const sh = wp(A); let t = Math.max(0, Math.min(1, (wp(Hd).y - head.y) / Math.max(1e-6, head.y - sh.y))); t = t * t * (3 - 2 * t); if (t <= 0) continue;          // (eased in over a neck's length: the rig's marker on top of the head is no measure of a big head)
        const arm = wp(Hd).sub(sh).normalize(), outd = sh.clone().sub(head); outd.y = 0; outd.normalize();
        const axis = new THREE.Vector3().crossVectors(arm, outd); if (axis.lengthSq() < 1e-6) continue; axis.normalize();
        const l = wq(A.parent).invert().multiply(new THREE.Quaternion().setFromAxisAngle(axis, t * clearHead * Math.PI / 180).multiply(wq(A)));
        out.bones[side + 'Arm'].splice(-4, 4, l.x, l.y, l.z, l.w); out.spread = Math.max(out.spread || 0, t);
      }
    }
  }
  // THE FIXES ASKED FOR (`fix`: {upright: [a, b], stance: k, ground: true}), laid on each frame as carried - the rig posed, changed, read back:
  //  "upright": the spine turned back a° in all (a third at each of its bones) and the neck and the head b° between them, about the body's
  //   left-right axis - Quaternius's rig stoops, the torso 8-12° before the hips and the head 17-20° more, walking or standing;
  //  "stance": the feet brought to k hip-widths apart, each thigh turned in about the hip, each foot turned back so its sole is as it was -
  //   Quaternius's idles stand 3.1 hip-widths apart, the woman mannequin's legs spread (one move's own: it is not for every move);
  //  "ground": the body moved up or down so its posed skin's lowest point is where the rest pose has it, smoothed over ~4 frames - carried by
  //   direction, the planted foot rose 2-5 % of the height through each step (she climbed); pinned every frame, the body snapped up 2.4 % as
  //   each foot came down (she stamped)
  if (fix && (fix.upright || fix.stance || fix.ground || fix.support)) {
    const V = THREE.Vector3, Q = THREE.Quaternion, up = new V(0, 1, 0), meshes = []; g.scene.traverse((o) => { if (o.isSkinnedMesh) meshes.push(o); });
    const pose = (i) => { for (const b of order) { const q = out.bones[b]; T[b].quaternion.set(q[4 * i], q[4 * i + 1], q[4 * i + 2], q[4 * i + 3]); }
      T.Hips.position.set(out.hips[3 * i], out.hips[3 * i + 1], out.hips[3 * i + 2]); g.scene.updateMatrixWorld(true); };
    const low = () => { let m = Infinity; for (const o of meshes) { o.skeleton.update(); o.computeBoundingBox(); m = Math.min(m, o.boundingBox.clone().applyMatrix4(o.matrixWorld).min.y); } return m; };
    const turnW = (o, q) => { const w = wq(o), pq = wq(o.parent); o.quaternion.copy(pq.invert().multiply(q.clone().multiply(w))); o.updateMatrixWorld(true); };
    if (skel) skel.pose(); g.scene.updateMatrixWorld(true); const low0 = low(), lows = [];
    for (let i = 0; i < n; i++) {
      pose(i);
      if (fix.upright && T.LeftUpLeg && T.RightUpLeg) { const [a, b_] = fix.upright, fw = wp(T.LeftUpLeg).sub(wp(T.RightUpLeg)).cross(up).normalize(), ax = up.clone().cross(fw).normalize();
        for (const [bn, dg] of [['Spine', a / 3], ['Spine1', a / 3], ['Spine2', a / 3], ['Neck', b_ / 2], ['Head', b_ / 2]]) if (T[bn]) turnW(T[bn], new Q().setFromAxisAngle(ax, -dg * Math.PI / 180)); }
      if (fix.stance && T.LeftUpLeg && T.RightUpLeg) { const hl = wp(T.LeftUpLeg), hr = wp(T.RightUpLeg), r = hr.clone().sub(hl), hw = r.length(); r.normalize(); const c = hl.clone().add(hr).multiplyScalar(0.5);
        for (const [s_, sg] of [['Left', -1], ['Right', 1]]) { const th = T[s_ + 'UpLeg'], ft = T[s_ + 'Foot']; if (!th || !ft) continue;
          const fp = wp(ft), d_ = sg * fix.stance * hw / 2 - fp.clone().sub(c).dot(r); if (Math.abs(d_) < 1e-6) continue;
          const v = fp.clone().sub(wp(th)), fq = wq(ft); turnW(th, new Q().setFromUnitVectors(v.clone().normalize(), v.clone().add(r.clone().multiplyScalar(d_)).normalize()));
          ft.quaternion.copy(wq(ft.parent).invert().multiply(fq)); ft.updateMatrixWorld(true); } }
      if (fix.support && T.RightHand && T.LeftHand && T.LeftArm && T.LeftForeArm) {
        // BOTH HANDS ON IT ("support": the other hand - a pistol held two-handed, the hands together "as in prayer", the user): the support arm
        // bent by two-bone IK so its hand is against the holding hand - a little below it and toward the body - turned as the holding hand is
        const sup = fix.support === 'right' ? 'Right' : 'Left', own = sup === 'Left' ? 'Right' : 'Left';
        const A = T[sup + 'Arm'], Fo = T[sup + 'ForeArm'], Hd = T[sup + 'Hand'], Ho = T[own + 'Hand'];
        const H = wp(T.Head || T.Neck).y - Math.min(wp(T.LeftFoot || T.Hips).y, wp(T.RightFoot || T.Hips).y);
        const s0 = wp(A), body = wp(T.Spine2 || T.Spine1 || T.Hips); const tgt = wp(Ho).add(new V(0, -0.025 * H, 0)).add(body.clone().sub(wp(Ho)).setY(0).normalize().multiplyScalar(0.03 * H));
        const l1 = wp(Fo).distanceTo(s0), l2 = wp(Hd).distanceTo(wp(Fo)), dv = tgt.clone().sub(s0), d0 = Math.min(dv.length(), (l1 + l2) * 0.999); dv.normalize();
        const pole = wp(Fo).sub(s0); pole.sub(dv.clone().multiplyScalar(pole.dot(dv))); if (pole.lengthSq() < 1e-9) pole.set(0, -1, 0); pole.normalize();
        const ca = Math.max(-1, Math.min(1, (l1 * l1 + d0 * d0 - l2 * l2) / (2 * l1 * d0))), el = s0.clone().add(dv.clone().multiplyScalar(l1 * ca)).add(pole.clone().multiplyScalar(l1 * Math.sqrt(1 - ca * ca)));
        const aim = (bone, from, to) => { const cur = wp(bone.children.find((c) => T[key(c.name)]) || bone).sub(from).normalize(), want = to.clone().sub(from).normalize(); turnW(bone, new Q().setFromUnitVectors(cur, want)); };
        aim(A, s0, el); aim(Fo, wp(Fo), s0.clone().add(dv.clone().multiplyScalar(d0)));
        Hd.quaternion.copy(wq(Hd.parent).invert().multiply(wq(Ho))); Hd.updateMatrixWorld(true);
      }
      for (const b of order) { const q = T[b].quaternion; out.bones[b].splice(4 * i, 4, q.x, q.y, q.z, q.w); }
      if (fix.ground) lows.push(low());
    }
    if (fix.ground && n > 1) {
      const k = [], K = 12; let s_ = 0; for (let j = -K; j <= K; j++) { const v = Math.exp(-0.5 * (j / 4) ** 2); k.push(v); s_ += v; }
      const lift = lows.map((_, i) => { let v = 0; for (let j = -K; j <= K; j++) v += (low0 - lows[Math.min(n - 1, Math.max(0, i + j))]) * k[j + K] / s_; return v; });
      for (let i = 0; i < n; i++) { pose(i); const P = wp(T.Hips); P.y += lift[i]; T.Hips.parent.worldToLocal(P); out.hips.splice(3 * i, 3, P.x, P.y, P.z); }
      out.lift = Math.max(...lift.map(Math.abs));
    }
    out.fixed = fix;
  }
  return out;
};
window.ready = true;
</script></body></html>"""


def retarget(glb, fbx, fps=30, head_down=0, clear_head=0, clip=None, fix=None):
    from playwright.sync_api import sync_playwright
    def serve(route):
        p = route.request.url.split('spritecast.local/', 1)[1]
        if p == 'page.html': return route.fulfill(body=PAGE, content_type='text/html')
        if p == 'asset/rig.glb': return route.fulfill(path=str(glb), content_type='model/gltf-binary')
        if p in ('asset/clip.fbx', 'asset/clip.glb', 'asset/clip.bvh'): return route.fulfill(path=str(fbx), content_type='application/octet-stream')
        f = (REPO / p).resolve()
        if not f.exists(): return route.abort()
        route.fulfill(path=str(f), content_type='text/javascript')
    with sync_playwright() as pw:
        br = BROWSER.launch(pw); pg = br.new_page(); logs = []; pg.on('console', lambda m: logs.append(m.text)); pg.on('pageerror', lambda e: logs.append(str(e)))
        pg.route('http://spritecast.local/**', serve); pg.goto('http://spritecast.local/page.html')
        try:
            pg.wait_for_function('window.ready === true', timeout=30000)
            out = pg.evaluate('([a, b, f, h, c, n, x]) => window.retarget(a, b, f, h, c, n, x)', ['http://spritecast.local/asset/rig.glb', 'http://spritecast.local/asset/clip.' + ('glb' if clip else 'bvh' if fbx.suffix.lower() == '.bvh' else 'fbx'), fps, head_down, clear_head, clip, fix])
        except Exception as e: sys.exit(f'addclip: {e}\n' + '\n'.join(logs[-8:]))
        br.close()
    return out


def write(glb, out, name, r, fps=30):
    """the rig's GLB with one more animation: every carried bone's turn, and the hips' place"""
    b = Path(glb).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bin_ = bytearray(b[20 + n + 8:])
    node = {x.get('name'): i for i, x in enumerate(j['nodes'])}
    def add(arr, typ):
        while len(bin_) % 4: bin_.append(0)
        a = np.asarray(arr, np.float32); off = len(bin_); bin_.extend(a.tobytes())
        j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': a.nbytes}); acc = {'bufferView': len(j['bufferViews']) - 1, 'componentType': 5126, 'count': len(a), 'type': typ}
        if typ == 'SCALAR': acc['min'], acc['max'] = [float(a.min())], [float(a.max())]
        j['accessors'].append(acc); return len(j['accessors']) - 1
    t = add(np.arange(r['n']) / fps * (r['duration'] * fps / (r['n'] - 1)), 'SCALAR'); samplers, channels = [], []
    for bone, q in r['bones'].items():
        if bone not in node: continue
        q = np.asarray(q, np.float32).reshape(-1, 4)
        for k in range(1, len(q)):                     # the same turn has two signs: keep to the one nearer the frame before
            if (q[k] * q[k - 1]).sum() < 0: q[k] = -q[k]
        samplers.append({'input': t, 'output': add(q, 'VEC4'), 'interpolation': 'LINEAR'}); channels.append({'sampler': len(samplers) - 1, 'target': {'node': node[bone], 'path': 'rotation'}})
    samplers.append({'input': t, 'output': add(np.asarray(r['hips'], np.float32).reshape(-1, 3), 'VEC3'), 'interpolation': 'LINEAR'})
    channels.append({'sampler': len(samplers) - 1, 'target': {'node': node['Hips'], 'path': 'translation'}})
    j['animations'] = [a for a in j.get('animations', []) if a.get('name') != name] + [{'name': name, 'samplers': samplers, 'channels': channels}]
    while len(bin_) % 4: bin_.append(0)
    j['buffers'][0]['byteLength'] = len(bin_); js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    Path(out).write_bytes(b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(bin_)) + struct.pack('<I', len(js)) + b'JSON' + js + struct.pack('<I', len(bin_)) + b'BIN\x00' + bytes(bin_))


if __name__ == '__main__':
    spec, fbx, name = sys.argv[1:4]; clear = float(sys.argv[sys.argv.index('--clear-head') + 1]) if '--clear-head' in sys.argv else 0.0; s, d = CP.load(spec); glb = Path(s.get('rig_glb') or d / 'rig/rig.glb'); out = d / f'rig/rig-{name}.glb'
    src, _, cn = fbx.partition('#')          # ("other-rig.glb#clip": that rig's clip)
    if src.lower().endswith('.glb') and not cn: sys.exit('addclip: a GLB gives its clip by name - other-rig.glb#jump_cut')
    arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
    fix = {k: v for k, v in {'upright': [float(x) for x in arg('--upright').split(',')] if arg('--upright') else None, 'stance': float(arg('--stance')) if arg('--stance') else None,
           'ground': '--ground' in sys.argv, 'support': arg('--support')}.items() if v}
    r = retarget(glb, Path(src).resolve(), head_down=s['head_up'], clear_head=clear, clip=cn or None, fix=fix or None); write(glb, out, name, r)
    if fix: print('  fixed: ' + ', '.join(([f"upright {fix['upright'][0]:g}°/{fix['upright'][1]:g}°"] if fix.get('upright') else []) + ([f"stance {fix['stance']:g} hip-widths"] if fix.get('stance') else []) + ([f"ground (moved {r.get('lift', 0):.4f} at most)"] if fix.get('ground') else []) + ([f"the {fix['support']} hand on the other"] if fix.get('support') else [])))
    if clear: print(f'  --clear-head {clear:g}: the upper arms swung out while a hand is above the head\'s joint' + ('' if r.get('spread') else ' - no hand got that high in this clip'))
    print(('addclip: the same rig - its turns copied as they are\n' if r.get('same') else '') + f"addclip: {out}  \"{name}\" {r['duration']:.2f} s, {r['n']} samples, {len(r['bones'])} bones carried over, hips x{r['ratio']:.3f}")
    print('  facing (left hip - right hip): rig', [round(x, 2) for x in r['facing']['rig']], ' fbx', [round(x, 2) for x in r['facing']['fbx']])
    print(f'  in the spec: "rig_glb": "{out.relative_to(Path(spec).resolve().parent)}"   and in "actions": {{"name": "{name}", "loop": false}}')
