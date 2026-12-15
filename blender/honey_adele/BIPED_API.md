# Biped API

honey_biped.py (import honey_biped as HB). Episode module sets BIPED = True so S.honey is the biped.
CONVENTIONS: rig-local -Y = character front, +X = character's RIGHT ('r') = screen-right when facing camera, -X = left ('l'). Angles in DEGREES unless noted; 'turn' arguments are RADIANS (use engine.face_dir(dx, dy)). World point = set coords (x, y, z) in metres, floor z=0. Every pose takes amt (0..1) and blends from the CURRENT state, so call poses in order inside pose(S, t); the engine resets everything each frame.

SHARED
- env(t, t0, t1, fade=0.25, fade_out=None) -> 0..1. Envelope: ramps in over fade after t0, out over fade_out before t1. t1=None means stay in. Example: HB.arms_crossed(h, HB.env(t, 1.0, 3.0)).
- head(rig, turn=0, up=0, roll=0, amt=1). Honey (rig.neck) or Adele (rig.head). turn + = toward rig +X; up + = snout/beak up (- = nod down); roll + = top of head toward +X. Honey also includes the default 7 deg snout-up (NECK_UP).
- look_at(rig, point, amt=1, max_turn=80, up=True). Honey or Adele head toward a world point. Freeze-and-look-at-camera: look_at(rig, CAM.loc, env(t, tf, None, fade=0.12)). Double-take: switch the target point quickly.
- walk_path(S, rig, pts, times, t, turn_to=None, **kw). Multi-waypoint walk; pts and times are same-length lists. Picks walk / adele_walk / larry_walk_upright by rig type; kw passes through (e.g. rate). Returns True while walking.
- world_matrix(ob) -> Matrix. World matrix without a depsgraph update.

HONEY (biped)
- build_honey_biped(loc=(0,0,0), turn=0, fur=True, fur_density=1.0). Called by engine.Stage when BIPED.
  Rig hierarchy: root > hips (hip joint at z=rig.hip_z, about 0.157) > chest > neck > head.
  Legs: leg_l / leg_r = hip joint (rotation_euler.x - = thigh forward) > knee_l / knee_r = knee hinge (rotation_euler.x + = flex, shin swings back; rest pose 5 deg) > shin/foot mesh. rig.thigh_len (about 0.078), rig.shin_len (knee to sole, about 0.085). Setting only leg_*.rotation_euler.x (as older code does) still works: the knee keeps its current bend.
  Arms: arm_l / arm_r (shoulder) > fore_l / fore_r (elbow, rotation mode ZXY: x = bend, z = forearm roll) > hand_l / hand_r (paw empty, prop parent).
  Other attributes: rig.leg_len, rig.torso_zmin, rig.biped=True, rig.limbs, rig.body (torso mesh), plus the face system from animals (eyes, lids, eye_ctls, ears, jaw).
  Size: height 0.61 m, shoulders 0.37 m.
- arm(rig, side, fwd=0, out=8, bend=15, twist=0, amt=1, roll=0). FK, side 'l' or 'r'.
  fwd + = raise forward (0 = hanging, 90 = horizontal forward, 180 = overhead, negative = backward).
  out + = abduct outward (negative = across the body).
  bend + = elbow flex (forearm forward/up).
  twist + = rotate the whole arm about vertical so the forearm swings toward the chest midline.
  roll = forearm roll.
- arms_rest(rig, amt=1). Default hanging arms.
- reach(rig, side, target, pole=(0, 0.6, -1), amt=1, roll=0). IK: puts the paw centre (hand empty) at target, in HIPS-LOCAL coords: x + = right, y + = back (- = front), z + = up; origin = hip joint. Shoulders at (+-0.132, 0, 0.215); arm reach 0.217. pole = elbow direction, with x written as '+ = outward' (mirrored automatically per side).
- arms_crossed(rig, amt=1). Folded arms, right arm on top.
- hands_on_hips(rig, amt=1). Both paws on hips, elbows out, chest out, chin up.
- hand_on_hip(rig, side='l', amt=1). One paw on hip.
- shrug(rig, amt=1, side='both'). Shoulders up, elbows in, forearms out with palms up, head tilt. side 'l' or 'r' for one-sided.
- point(rig, side='r', target=None, amt=1, local_dir=None, look=True). Near-straight arm toward world point target; look=True also turns the head. With no target uses local_dir (rig-local vector: x right+, y back+, z up+; default forward).
- wave(rig, side='r', t=0, amt=1, hz=2.0). Paw raised above the shoulder, waving; pass the cut time t every frame.
- facepalm(rig, side='r', amt=1). Paw over the eyes, head dips 14 deg.
- lean(rig, amt=1, deg=18). Upper body pitch: + = forward (lean in, whisper), - = back (recoil). Feet stay planted.
- rear_up(rig, amt=1). Threat / 'bring it' pose: leans back, up on toes, both paws raised forward with claws, snout up.
- dig(rig, amt=1, t=0, hz=3.5). Drops to a quadruped crouch (torso pitched about 75 deg, hind legs squat: thighs forward 45 deg, knees bent so shins angle back 32 deg) with alternating front-paw scratching. amt blends between standing and crouched.
- sit(rig, amt=1, legs=85, knee=None, style='auto', edge='auto'). Seated shape: butt bottom at rig origin height, thighs forward by legs degrees (measured from straight down; 85 = about horizontal), knees bent so the shins hang down in front of the seat, paws on the knees. Returns the leg plan dict.
  style: 'auto' (default; finds the seat's front edge by ray-casting set meshes ahead of each hip, puts the knees on that edge and lets the shins hang; if the edge is farther than the knees reach, it slides the whole rig forward along its facing by up to 0.15 m (SIT_MAX_SHIFT); on the floor (seat z < 0.06) or a seat too deep to reach, it falls back to 'knees_up'; in mid-air the legs just dangle), 'knees_up' (soles on the seat, knees raised: floor or deep-couch sit), 'tuck' / 'cross' (cross-legged: knees out, shins crossed in front), 'out' (legacy: legs stuck straight forward).
  knee: knee bend in degrees instead of the automatic one. edge: 'auto', False (no probe and no forward slide; legs dangle), or a number (distance in m from the hips to the seat front edge).
  Old calls keep working: sit(h, k, legs=74) = thighs angled 16 deg below horizontal with dangling shins.
- sit_at(S, rig, x, y, seat_z, turn=0, amt=1, hop_h=0.12, legs=85, knee=None, style='auto', edge='auto'). Places the seated pose on a seat of height seat_z; turn in radians. amt 0 to 1 animates a hop up onto the seat (the forward slide also blends in with amt). legs/knee/style/edge as in sit(). Couch example: x,y,z = S.AN['couch_seat_left']; HB.sit_at(S, h, x+0.12, y-0.1, z-0.03, R(18)). Arm poses can be layered after it (e.g. arms_crossed). Cross-legged: HB.sit_at(S, h, x, y, z, turn, style='tuck'). Keep the exact (x, y) with no forward slide: edge=False.
  NOTE: with the default auto edge, Honey can sit up to 0.15 m closer to the couch front than the (x, y) you pass (the apartment couch cushion front is at y of about 1.42; seats at y 1.6 slide about 0.07 m forward). Props parented to hips/hands follow; world-space look/reach targets at her head may need about that much adjustment.
- hold(rig, side, prop_obj, loc=(0,0,0), rot=(0,0,0), scale=None). Parents a prop to hand_l / hand_r; call every frame (engine reset unparents props). Hand-local axes: -Z = toward the claw tips (forearm extension), -Y = palm/claw side. Example: HB.hold(h, 'r', S.prop('honey_jar'), (0,-0.03,-0.01), (R(90),0,0)).
- walk(S, rig, p0, p1, t0, t1, t, rate=1.9, turn_to=None, z=0, turn_from=None). Biped walk p0 to p1 over t0..t1 (same signature as engine.trot). Stride is computed from speed to minimise foot slide; the swing leg lifts by bending its knee (no more scale.z shortening), stance knee slightly bent; arms counter-swing. After t1 it turns to turn_to (radians) over 0.3 s; turn_from blends the starting heading over 0.25 s. Returns True while walking.
- step_cycle(rig, ph, stride=14, swing=22). One frame of the walk cycle at phase ph (radians); usable for walking on the spot.

ADELE (animals.build_adele model, unchanged)
- adele_flip(rig, side, up=0, fwd=0, twist=None, amt=1). Flipper rotation.
  up + = raise sideways (0 = hanging, 90 = horizontal, 150 = overhead).
  fwd + = raise forward (- = swept back). NOTE: this sign was inverted before this rewrite.
  twist None = automatic: twists the flat black face toward the front as the flipper rises, so it never reads as an edge. Otherwise twist in degrees.
  Left/right mirroring is automatic.
- adele_flip_aim(rig, side, d, face=(0,-1,0), amt=1). Aims the flipper tip along direction d with the black outer face pointing along face. Both vectors are in LEFT-flipper body-local convention: x - = outward, x + = across the front of the body, y - = forward, z + = up. The right flipper is mirrored automatically.
- adele_flip_dir(rig, side, d, amt=1, twist=None). Aims along the true body-local direction d (x + = Adele's right); decomposed into up/fwd.
- adele_walk(S, rig, p0, p1, t0, t1, t, rate=2.4, turn_to=None, flips=True, turn_from=None). Waddle walk: feet alternate lifting, planted foot does not slide, body rolls over the planted foot, turns to turn_to over 0.25 s after t1. flips=False leaves the flippers free for another pose while walking.
- adele_step(S, rig, ph, amp=1, stride=0, flips=True). One step frame at phase ph (radians). stride = metres the planted foot slides back in rig space (adele_walk computes it); 0 = stepping on the spot.
- adele_pose_hands_on_hips(rig, amt=1). Flippers out and back with black faces forward (akimbo silhouette), chest out, chin up.
- adele_pose_point(rig, side='r', target=None, amt=1, local_dir=None, look=True). Flipper points at a world point (default without target: forward-side-up).
- adele_pose_shrug(rig, amt=1). Flippers out-forward-down with white inner faces up, body lifts, head tilts.
- adele_pose_flail(rig, t, amt=1, hz=5). Big alternating flapping plus body jitter; pass the cut time t. Pair with 'shock' or 'angry'.
- adele_pose_arms_crossed(rig, amt=1). Flippers crossed over the belly, black faces forward, right flipper in front.
- adele_pose_wave(rig, side='r', t=0, amt=1, hz=2.2). Flipper raised and waving.
- adele_sit_at(S, rig, x, y, seat_z, turn=0, amt=1, hop_h=0.1). Sits on a seat: leans back, pink feet forward. amt 0 to 1 = hop up. Couch example: x,y,z = S.AN['couch_seat_right']; HB.adele_sit_at(S, a, x-0.15, y-0.12, z-0.03, R(-18)).
- Note: Adele poses set rig._tilt / _lift / _roll directly; calling S.adele_body(...) afterwards overrides them.

LARRY
- larry_upright(S, rig, x, y, turn=0). Places Larry standing on two legs (larry.larry_pose 'upright').
- larry_walk_upright(S, rig, p0, p1, t0, t1, t, rate=2.2, turn_to=None, turn_from=None). Upright shuffle: bob, roll, arm and tail swing, alternating feet. No knee action (his legs are a single mesh).

CONSTANTS: L_UP=0.105, L_LO=0.112 (Honey arm segment lengths), SHOULDER_X=0.132, SHOULDER_Z=0.215, EYE_SCALE=1.8, FACE_LIGHT_W=1.6, NECK_UP=7, KNEE_Z=0.078 (thigh length), REST_KNEE=5, DIG_THIGH=45 / DIG_SHIN=32, SIT_SLIDE=0.03, SIT_MAX_SHIFT=0.15.

EXAMPLE pose(S, t):
  h, a = S.honey, S.adele
  HB.walk(S, h, (-2.85, 0.55), (0.32, 0.35), 0.5, 3.6, t, turn_to=face_dir(-0.55, -1))
  HB.hands_on_hips(h, HB.env(t, 3.8, None)); HB.look_at(h, CAM.loc, HB.env(t, 3.8, None))
  HB.adele_walk(S, a, (1.6, 0.7), (-0.32, 0.3), 1.2, 4.0, t, turn_to=face_dir(0.55, -1))
  HB.adele_pose_wave(a, 'l', t, HB.env(t, 4.1, None)); S.expr(a, 'wide')

# Rig report

FILES EDITED: /home/user/dejalal/blender/honey_adele/honey_biped.py (rewritten), /home/user/dejalal/blender/honey_adele/ep9_cuts.py (rewritten test episode). Nothing else touched, no git commit. Test renders: /home/user/dejalal/build/ep9/test/<cut>/. All 7 cuts render via engine.py with no errors (fur=0); fur=0.4 checked in context, about 4 s/frame at pct=25 samples=8.

HONEY LOOK (build_honey_biped)
- New upright body: longer mustelid torso (low wide hips, slight belly, thick neck flowing into the head), shorter legs with thighs merging into the hips, short thick tail. Height about 0.61 m, hip joint 0.157 m, shoulders 0.372 m. Feet sink 6 mm on purpose for contact.
- Silver mantle repainted: head cap from just above the eyes over the crown, down the sides of the head to ear level and the whole back of the head; neck/shoulder hood wraps further forward the higher up the torso; sides and back of the torso grey; shoulder tops grey; chest, belly, arms and legs black. From the front it frames the black face like a hood; at 3/4 it is a strong side stripe. Mantle skin material lightened to 0.45 grey so fur=0 previews also show it.
- Eyes 1.55x larger, re-seated a bit more frontal, with fur cleared around them; visible from the front. Expressions (neutral/deadpan/angry/shock/smug/sleepy/wide) verified in close-up; lids, blink and talk unchanged and working. Head has a default 7 deg snout-up tilt; rig.neck.rotation_euler.z still turns the head.
- Arms rebuilt with straight joints (shoulder, elbow with ZXY rotation so z = forearm roll, hand empty). arm() FK signs verified; a two-joint IK (reach) added and used by most poses.
- Fur budget: torso 6500+6500, limbs 1300 each, shoulder caps 500 each (all times fur_density). Head fur unchanged from animals.build_honey.

WALKS
- walk(): stride from path speed, asin(v/(4*rate*leg_len))*1.1 (about 10 deg at normal speed), to minimise foot slide. The forward-swinging leg lifts by shortening (scale.z). Hips drop with leg angle; arms counter-swing.
- adele_walk/adele_step: true stance/swing per foot. The planted foot moves backward in rig space at body speed (no world slide), the swing foot lifts, and the body rolls over the planted foot.
- larry_walk_upright: upright pose plus bob, roll, arm and tail swing, and alternating feet. His leg mesh is a single object (no knees); stride capped at 5 cm.
- walk_path: multi-waypoint walking (around furniture) with turn blending via the new turn_from argument on all three walk functions.

ADELE: model untouched. adele_flip verified: raised to the side it shows the flat black face, not an edge (renders at up 45/90/140). Added adele_flip_aim (aim by direction plus which way the black face points; right side auto-mirrored). Poses rebuilt on it: hands_on_hips, point, shrug, flail, arms_crossed, wave, sit_at. All read in front and 3/4.

BREAKING CHANGES: adele_flip fwd sign is now + = forward (it used to raise the flipper backward; no other file called it). step_cycle default stride lowered from 32 to 14 deg.

TEST EPISODE ep9 (BIPED=True, NEED_LARRY=True), 7 cuts:
- c01: entrance through the door on a panning low master; Honey walks in, hands on hips, looks at camera; Adele walks in and waves; applause.
- c02: Honey pose sequence in a medium single (crossed, hips, shrug, point at Adele, facepalm, wave).
- c03: Adele pose sequence in a medium single.
- c04: both route behind the coffee table, hop onto the couch; Honey crosses arms and looks at Adele, Adele points.
- c05: Larry walks in upright; Honey rears up, Adele flails.
- c06: over Adele's shoulder; Honey leans, then digs.
- c07: two-shot master; Honey holds the honey jar, double-takes, both freeze and look to camera.
Camera lessons in 9:16: masters about 1.5-2.2 m from the characters at lens 27-30, z about 0.55; WIDE 24 mm from 3 m makes the characters tiny.

KNEE UPDATE (legs + front read)
- Legs split into thigh mesh (under leg_*) + knee empty (knee_*) + shin/foot mesh with the back claws. Leg length 0.163 m and hip_z 0.157 m are unchanged, so every episode height still matches.
- sit/sit_at: hip about 80-90 deg + knee about 80-90 deg; the knees rest on the cushion front edge and the shins hang over it (ep1 c06, ep2 c02, ep3 c07, ep5 c05, ep9 c04 checked). Floor sits use knees_up automatically. Cross-legged variant: style='tuck'.
- walk/step_cycle: knee flex on the swing leg; leg scale is no longer touched. dig: knees bent squat.
- Front read: the chest and belly (below the neck, front-facing, not the mantle) use their own slightly brown-black materials (skin badger_skin_chest, fur fur_chest, melanin 0.74) with vertex group 'chest' and 2600*fur_density hairs. The black skin materials get a soft sheen (Sheen Weight 0.6) as a subtle rim, so the silhouette and face read from the front. The silver mantle is unchanged.

REMAINING ISSUES
1. Dead-on front Honey is still mostly black, as a real honey badger is; cheat 3/4 to camera for the best read.
2. No wrists or fingers on Honey (knees added); small residual foot slide; hold() loc/rot must be tuned per prop.
3. Larry: no knee action and slight foot slide under the static leg mesh.
4. Adele hands-on-hips and arms-crossed are rigid-flipper silhouette approximations.
5. adele_sit_at and the Adele poses set rig._tilt/_lift/_roll directly; a later S.adele_body() call overrides them.
6. look_at during dig (neck pitched) turns the head into more of a roll.
7. In the couch cut, characters walking behind the coffee table are partly hidden; cut to the master for that walk.
# Face update (readable faces, expressions)

HONEY LOOK (honey_biped._face_look, applied in build_honey_biped; all episodes)
- Eyes: EYE_SCALE 1.55 -> 1.8, re-aimed nearly forward/level; new material badger_eye_iris (amber iris, black pupil, thin warm sclera, slight self-emission) plus a small emissive catchlight sphere (eye_glint) per eye.
- Eyelids (badger_lid) are now a lighter brown with sheen, so the half-closed deadpan lid reads against both the eye and the black fur.
- Muzzle and eye surround: new vertex group 'muzzle' on the head, skin badger_skin_muzzle (head slot 4) + hair fur_muzzle (slot 5, dark brown, 2400*fur_density hairs); the jaw uses the same hair. The silver mantle is unchanged.
- Face light: rig.face_light, a small area light parented to the neck and light-linked to the head objects only (collection honey_face_recv), so it never lights the set. Default FACE_LIGHT_W = 1.6 W.
- face_light(rig, k=1.0, color=None): per-frame multiplier (0 = off, 2-3 for dark shots / close-ups). The engine resets it to 1 every frame.
- Resting face: when a cut sets no expression, Honey rests at {'deadpan': 0.45} (engine.HONEY_REST).

ADELE EXPRESSIONS (animals.EXPRESSIONS['adele'], animals._apply_face; all episodes)
- Moods: neutral deadpan angry shout shock scream scared smug sly sad happy sleepy wide whisper.
- New face keys: pupil (black eyeball scale; small = lots of white), ring_h (vertical squash of the white ring), cheek (lower lid rising from below = smiling eye; new shader cut driven by the adele_cheek empties), look_x / look_z (pupil direction -1..1; +x = Adele's right, +z = up; the eyeball slides inside the ring), body_w / body_h (feather puff / stretch; the engine multiplies them into body scale). ring is clamped to 0.6..1.7 and the eyeball to 0.4..1.6.
- Existing S.expr(a, ...) calls keep working and now look stronger.

ENGINE (engine.py)
- S.adele_face(mood, amount=1, look=None, **over) or engine.adele_face(S, mood, amount): per-cut override; mood is a name or {name: weight}; over sets raw face keys (pupil=, ring=, jaw=, brow=, brow_tilt=, cheek=, crest=, lid=, body_w=, body_h=). Takes priority over S.expr and over the automatic emotion.
- S.look(target): Adele's pupils (target = rig, world point, or (x, z) in -1..1).
- S.auto_face(False): disable the automatic face for this frame.
- Automatic: if a cut sets neither S.expr nor S.adele_face for a character, the engine uses the line's `emotion` from lines.json while that character speaks (0.1 s lead, 0.45 s tail), via EMO_ADELE / EMO_HONEY. While someone else speaks, Adele's pupils go to the speaker, and her head follows slightly if the cut left the head untouched.
- Honey expression aliases added so every emotion name resolves: sad happy shout scream scared sly whisper.
