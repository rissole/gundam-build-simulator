"""Generate design/torso/hip-build-steps.csv (hip build design r2, 2026-12-20).

Revision 2 applies the independent review (scratchpad/reviews/hip-build-review.md).
merge_after column: FRAME:GROUP (engine render frame = owning assembly; GROUP = the
glTF merge_group tag, batched incrementally as members install) or FRAME:separate
(moving or flexing member, never batched). Hardware suffix " (captive)" = fitted to
its panel, fastened by a captive control, no pickup. Loose bolts and washers are
placed one at a time (user decision 2026-12-20; no pattern drive).
"""
import csv, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "hip-build-steps.csv"
COLS = ["step_id","stage","station","subassembly","action","parts","hardware","tool",
        "access_dir","prereq_steps","merge_after","notes"]
rows = []

def s(step, stage, station, sub, action, parts="", hw="", tool="", access="", prereq="", merge="", notes=""):
    rows.append(dict(step_id=step, stage=stage, station=station, subassembly=sub, action=action,
                     parts=parts, hardware=hw, tool=tool, access_dir=access, prereq_steps=prereq,
                     merge_after=merge, notes=notes))

RIG_F = "heavy_module_rig (floor)"
RIG_G = "heavy_module_rig (gallery)"
RIG_B = "heavy_module_rig (front bridge)"

# ================================================================ hip_frame
st = "hip_frame"
s("HF-01", st, RIG_F, "pelvis", "place", "PV-100×1", "", "staged", "", "", "pelvis:frame",
  "No manual page. Pelvis root: the crossbeam (3.60, gantry horns at X ±1.35..±1.80) is the build base, present at stage start in the rig's pelvis inserts. Source clamps are crane-load controlled; there is no player clamp step.")
s("HF-02", st, RIG_G, "pelvis", "bolt", "PV-101×1", "PV-H36120×8;W-36×8", "torque_wrench", "above", "HF-01", "pelvis:frame",
  "Pedestal on the crossbeam (two-hand, gallery stair), 8 vertical bolts. Its box top stays open until HW-01.")
s("HF-03", st, RIG_G, "pelvis", "bolt", "PV-102-L×1", "PV-H36120×4;W-36×4", "torque_wrench", "outboard-front", "HF-02", "pelvis:frame",
  "Left brace (−.52,−.65,9.80)→(−.42,+.25,10.35), 2 bolts each end, foot inboard of the rig clamp zone. Upper end lies under the future baseplate.")
s("HF-04", st, RIG_G, "pelvis", "bolt", "PV-102-R×1", "PV-H36120×4;W-36×4", "torque_wrench", "outboard-front", "HF-02", "pelvis:frame",
  "Right brace, mirror of HF-03; independent of it.")
# sockets on their stands
for side, letter, n0 in [("L","l",5),("R","r",10)]:
    stand = f"socket_stand_{side}"
    sub = f"hip_socket_{letter}"
    sid = lambda k: f"HF-{n0+k:02d}"
    s(sid(0), st, stand, sub, "place", f"PV-110-{side}×1", "", "staged", "", "", f"{sub}:socket",
      f"No manual page. Root of {sub}: the housing is stored bowl-up in its turnover stand, which is its store.")
    s(sid(1), st, stand, sub, "bolt", "PV-111×1", "H-12040×8;W-12×8", "torque_wrench", "above (into bowl)", sid(0), f"{sub}:socket",
      "Liner into the upturned bowl, 8 screws from above. Only possible here: once mounted the bowl opens downward.")
    s(sid(2), st, stand, sub, "place", "PV-115×3", "", "hands", "above", sid(0), f"{sub}:separate",
      "One parking catch per upper clevis, captive on its clevis, set open (ready). Moving member: never batched. Socket milestone: prepared.")
    s(sid(3), st, stand, sub, "bench", "", "", "rig_control", "", f"{sid(1)};{sid(2)}", "",
      "Turn the stand over 180° with its handwheel (one stand, one mechanism). The socket crane trip's source is ready only when the stand is upright and stopped.")
    s(sid(4), st, "crane", "pelvis", "crane", f"PV-110-{side}×1 (prepared)", "", "crane", "above", sid(3), "",
      "Ridden short trip stand→rig. Tongue into the crossbeam pocket at (s×1.10,−.60,9.74); seat holds; release, then bolt. Receiver accepts while this side's outriggers are absent.")
# housing bolts, then outriggers (bars pass over the housing crowns)
s("HF-15", st, RIG_G, "pelvis", "bolt", "", "PV-H36160×2;W-36×2", "torque_wrench", "above", "HF-09", "pelvis:frame",
  "Left housing: two downward M36×160 at (−1.10±.15,−.60), Ø.16 tool tube from above.")
s("HF-16", st, RIG_G, "pelvis", "bolt", "", "PV-H36160×2;W-36×2", "torque_wrench", "above", "HF-14", "pelvis:frame",
  "Right housing bolts.")
s("HF-17", st, RIG_G, "pelvis", "bolt", "PV-104×2", "PV-H24080×8;W-24×8", "torque_wrench", "above-outboard", "HF-15", "pelvis:frame",
  "Left lifting-eye outriggers, 4 bolts each, from the gallery (eyes about 0.9 m below its eye). After the housing: the bars pass over its crown (underside Z9.76) and near the outer bolt's tool tube.")
s("HF-18", st, RIG_G, "pelvis", "bolt", "PV-104×2", "PV-H24080×8;W-24×8", "torque_wrench", "above-outboard", "HF-16", "pelvis:frame",
  "Right outriggers.")
# keel: prepared child on the slide, floor work with the bridge raised
s("HF-19", st, RIG_F, "pelvis", "bench", "", "", "rig_control", "front", "", "",
  "Pull the keel slide out to the front (one control). Starts raised: the front bridge. The slide and the lowered bridge claim the same zone in `game.zones`; neither moves into the other.")
s("HF-20", st, "keel_slide", "hip_keel", "place", "PV-105×1", "", "two_hands", "above", "HF-19", "hip_keel:keel",
  "Root of hip_keel: the crotch block onto the slide carriage, open top up.")
s("HF-21", st, "keel_slide", "hip_keel", "place", "PV-400×1", "", "two_hands", "above", "HF-20", "hip_keel:keel",
  "Manifold drops into the keel. Keel milestone: prepared.")
s("HF-22", st, RIG_F, "pelvis", "engage", "PV-105×1 (prepared)", "", "rig_control", "front", "HF-21;HF-02", "",
  "Run the slide in: a supported install of hip_keel into pelvis slot `keel` (source support keel_slide). The manifold's top port blind-mates the pedestal's integral riser.")
s("HF-23", st, RIG_G, "pelvis", "bolt", "", "PV-H24080×4;W-24×4", "torque_wrench", "above (inside pedestal)", "HF-22", "pelvis:frame",
  "Four bolts down through the open pedestal box into the keel flange. Retention before closure: HW-01 covers them.")
s("HF-24", st, RIG_F, "pelvis", "place", "PV-401×2", "", "hands", "front", "HF-09;HF-14", "pelvis:frame",
  "Service block on each housing front at (s×.78,+.70,9.05), facing +Y: power/data, hydraulic and propellant (thruster feed) dry-break pairs; captive mounting. Floor work while the bridge is raised.")
s("HF-25", st, RIG_F, "pelvis", "connect", "", "", "captive", "front", "HF-22;HF-24", "",
  "Couple both service blocks to the manifold and the propellant feed lines (captive dry-breaks).")
s("HF-26", st, RIG_F, "pelvis", "bench", "", "", "rig_control", "front", "HF-22;HF-24", "",
  "Lower the front bridge (one control); refused while the slide is out. All later front work is from the bridge.")

# ================================================================ hip_waist
st = "hip_waist"
s("HS-01", st, "heavy_part_rack", "hip_yaw", "place", "PV-310×1", "", "staged", "", "", "hip_yaw:yoke",
  "No manual page. Root of hip_yaw: the yoke stands in its cradle on the heavy-part rack (a crane source).")
s("HS-02", st, "heavy_part_rack", "hip_lean", "place", "PV-320×1", "", "staged", "", "", "hip_lean:cradle",
  "No manual page. Root of hip_lean: the cradle rests on the heavy-part rack.")
s("HW-01", st, RIG_G, "pelvis", "bolt", "PV-103×1", "PV-H24080×12;W-24×12", "torque_wrench", "above", "HF-03;HF-04;HF-23", "pelvis:waist-base",
  "Baseplate on the pedestal (two-hand). Closes the pedestal box and the brace ends.")
s("HW-02", st, "crane", "pelvis", "crane", "PV-300×1", "", "crane", "above", "HW-01", "pelvis:separate",
  "Ridden trip heavy-part rack→rig; spigot locates, seat holds. One object spanning the yaw joint: separate (the model gives it base-ring and upper-ring nodes for later).")
s("HW-03", st, RIG_G, "pelvis", "bolt", "", "PV-H24080×24;W-24×24", "torque_wrench", "above", "HW-02", "pelvis:waist-base",
  "Base-ring circle, from both side galleries and the bridge. 24 > the 20-item pocket stack: restock from the kit tray mid-circle.")
s("HW-04", st, RIG_G, "pelvis", "bolt", "PV-301×1", "PV-H24080×4;W-24×4", "torque_wrench", "outboard (+X)", "HW-03", "pelvis:waist-base",
  "Yaw pinion with brake at X+.73..+1.02.")
s("HW-05", st, RIG_G, "pelvis", "bolt", "PV-302×2", "PV-H24080×4;W-24×4", "torque_wrench", "above", "HW-03", "pelvis:waist-base",
  "Yaw stop blocks (±25°), 2 bolts each.")
s("HW-06", st, RIG_B, "pelvis", "place", "PV-303×1", "", "hands", "front", "HW-03", "pelvis:separate",
  "Captive yaw lock into its front bracket (0,+.70,10.57). Its pin is the lock control's moving node.")
s("HW-07", st, RIG_B, "pelvis", "engage", "", "", "captive", "front", "HW-06", "",
  "Engage the yaw lock (`module_supports` yaw). State gate for the yoke slot: the 24 holes line up only at yaw 0.")
s("HW-08", st, RIG_G, "pelvis", "place", "PV-403×1", "", "two_hands", "above", "HW-03", "pelvis:separate",
  "Service cassette stood in the bearing bore before the yoke. Flexes across yaw and lean: separate.")
s("HW-09", st, RIG_G, "pelvis", "connect", "", "", "captive", "above", "HW-08;HF-22", "",
  "Plug the cassette's lower end into the riser bulkhead at the bore centre (Z10.41), reachable from above only now; park its upper tails in their clips. State gate for the yoke slot.")
s("HW-10", st, "crane", "pelvis", "crane", "PV-310×1 (prepared)", "", "crane", "above", "HS-01;HW-07;HW-09", "",
  "Ridden trip rack→rig. hip_yaw (root PV-310, staged on the heavy-part rack) mounts in pelvis slot `yaw` on the upper ring; dowels locate, seat holds. Its central opening clears the cassette (X±.40/Y±.30).")
s("HW-11", st, RIG_G, "hip_yaw", "bolt", "", "PV-H24080×24;W-24×24", "torque_wrench", "above", "HW-10", "hip_yaw:yoke",
  "Upper-ring-to-yoke circle; restock mid-circle.")
s("HW-12", st, RIG_G, "hip_yaw", "place", "PV-311×2", "", "hands", "outboard", "HW-10", "hip_yaw:yoke",
  "Trunnion bearings into both yoke bores at X±.78, Z10.90.")
s("HW-13", st, RIG_G, "hip_yaw", "bolt", "PV-314×2", "H-12040×4;W-12×4", "torque_wrench", "front/rear", "HW-10", "hip_yaw:yoke",
  "Paired lean stops (±10°) on the yoke while its faces are open.")
s("HW-14", st, RIG_G, "hip_yaw", "place", "PV-313×1", "", "hands", "outboard (+X)", "HW-10", "hip_yaw:separate",
  "Lean index pin into the yoke's +X boss, extended: it stands in the cradle's path. Moving node of the lean lock control.")
s("HW-15", st, "crane", "hip_yaw", "crane", "PV-320×1 (prepared)", "", "crane", "above", "HS-02;HW-12;HW-13;HW-14", "",
  "Ridden trip rack→rig. hip_lean (root PV-320) mounts in hip_yaw slot `cradle`. A vertical keyhole slot in the cradle's +X bore drops over the extended lean pin, so the cradle lands level and the seat holds; release.")
s("HW-16", st, RIG_G, "hip_yaw", "engage", "", "", "captive", "outboard (+X)", "HW-15", "",
  "Turn the lean pin's captive collar to close the keyhole (`module_supports` lean). State gate for the lean cartridges.")
s("HW-17", st, RIG_G, "hip_yaw", "bolt", "PV-312×2", "PV-H24080×8;W-24×8", "torque_wrench", "outboard", "HW-15", "hip_yaw:yoke",
  "Trunnion caps, 4 bolts each.")
s("HW-18", st, RIG_G, "hip_yaw", "pin", "PV-330×2", "PV-P40120×4", "hands", "outboard", "HW-16", "hip_yaw:separate",
  "Lean cartridges (identical, prepared) from yoke eye (±.66,+.50,10.65) to cradle eye (±.66,+.52,11.12); neutral .470 aligns because the cradle is locked. Each pin's captive keeper snaps on seating. Cartridges span the joint: separate (the model gives each two nodes).")
s("HW-19", st, RIG_G, "hip_lean", "bolt", "PV-321×4", "H-12040×8;W-12×8", "torque_wrench", "above", "HW-15", "hip_lean:cradle",
  "Tapered chest keys at (±.92,±.25), 2 screws each.")
s("HW-20", st, RIG_G, "hip_lean", "place", "PV-404×2", "", "hands", "outboard", "HW-15", "hip_lean:cradle",
  "Chest coupling sets on the cradle sides at (±.80,0,11.15), facing ±X.")
s("HW-21", st, RIG_G, "pelvis", "connect", "", "", "captive", "outboard", "HW-20;HW-09", "",
  "Unclip the cassette's upper tails and couple them to both coupling sets.")

# ================================================================ hip_armour
st = "hip_armour"
CAP = " (captive)"
s("HA-01", st, RIG_B, "pelvis", "bolt", "PV-502×4", "PV-H24080×8;W-24×8", "torque_wrench", "front", "HF-15;HF-16", "pelvis:armour",
  "Open-hook guard brackets on integral front-top lugs of the housings, 2 bolts each. The guards' knuckle stubs drop into the hooks later.")
s("HA-02", st, RIG_G, "pelvis", "bolt", "PV-511×2", "PV-H24080×4;W-24×4", "torque_wrench", "outboard", "HF-15;HF-16", "pelvis:separate",
  "Outer-plate lift-off hinges, axis fore-aft, 2 bolts each. The latch moves: separate.")
s("HA-03", st, RIG_G, "pelvis", "bolt", "PV-530-L×1", "S-24090×4"+CAP+";W-24×4"+CAP, "captive_fasten", "above", "HF-15;HF-17", "pelvis:armour",
  "Left socket cap over the socket crown. The housing bolts (Y−.60) stay outside it.")
s("HA-04", st, RIG_G, "pelvis", "bolt", "PV-530-R×1", "S-24090×4"+CAP+";W-24×4"+CAP, "captive_fasten", "above", "HF-16;HF-18", "pelvis:armour",
  "Right socket cap.")
s("HA-05", st, RIG_B, "pelvis", "bolt", "PV-505×1", "S-24090×4"+CAP+";W-24×4"+CAP, "captive_fasten", "front", "HF-23", "pelvis:armour",
  "Central front plate on standoffs from the keel front and pedestal (Y+.92, Z9.45..10.35), from the bridge.")
s("HA-06", st, RIG_G, "pelvis", "bolt", "PV-520×1", "S-24090×4"+CAP+";W-24×4"+CAP, "captive_fasten", "rear", "HF-01", "pelvis:armour",
  "Rear centre skirt into the crossbeam. Only the rig's clamp zone (|X| .53–.81) is under it; the gantry grips the horns at |X| ≥ 1.66, so it is drawn as the sheet shows.")
s("HA-07", st, RIG_G, "pelvis", "bolt", "PV-540×1;PV-541×1;PV-542-L×1;PV-542-R×1", "S-24090×8"+CAP+";W-24×8"+CAP, "captive_fasten", "outboard", "HW-04;HW-05;HW-06", "pelvis:armour",
  "Fixed waist band, 2 per panel. PV-540's integral window lets the yaw lock pin travel and its handle be reached.")
s("HA-08", st, RIG_G, "hip_lean", "bolt", "PV-550×1;PV-551×1;PV-552-L×1;PV-552-R×1", "S-24090×8"+CAP+";W-24×8"+CAP, "captive_fasten", "outboard", "HW-18;HW-19;HW-21", "hip_lean:band",
  "Moving waist band on the cradle, 2 per panel. PV-552-L/-R windows over the coupling sets; -R's also clears the lean pin.")

# ================================================================ delivery
st = "pelvis"
s("HD-01", st, "crane", "pelvis", "crane", "", "", "crane", "above", "HA-08;HW-07;HW-16", "",
  "Existing four-eye ridden delivery. Source ready only with `rig_built` and both waist locks in. Upper gantry opened; ride rearward at datum 11.9, descend 1.30 onto the horn bearing noses, release.")
s("HD-02", st, "gantry (hip deck 8.40)", "pelvis", "engage", "", "", "gantry_control", "rear", "HD-01", "",
  "Close the four pin-locked hooks on the horn tops (existing jaws). The leg rise needs this (fixed `rise+` lamp).")

# ================================================================ cylinders (jig by the gantry lift)
def cylinder_batch(b, stage, builds, prereq0):
    p = f"HC-{b}"
    jig = "cylinder_jig"
    sub = "hip_cylinder"
    who = "/".join(builds)
    s(f"{p}01", stage, jig, sub, "place", "PV-201×3", "", "two_hands", "above", prereq0, "hip_cylinder:barrel",
      f"Builds {who}. One barrel per V-cradle, flange to the headstock; each is a build root. Kit cart beside the jig holds the batch.")
    s(f"{p}02", stage, jig, sub, "place", "PV-203×3", "", "two_hands", "axial (rod end)", f"{p}01", "hip_cylinder:rod",
      "Rod and piston into each barrel; the tailstock rest takes the rod end.")
    s(f"{p}03", stage, jig, sub, "bolt", "PV-202×3", "", "jig_spanner", "axial (rod end)", f"{p}02", "hip_cylinder:barrel",
      "Gland nut over the rod onto the barrel mouth; the jig's spanner head seats it.")
    s(f"{p}04", stage, jig, sub, "bolt", "PV-204×3", "", "hands", "axial (rod end)", f"{p}03", "hip_cylinder:rod",
      "Spherical rod eye threaded on, pin bore horizontal.")
    s(f"{p}05", stage, jig, sub, "place", "PV-205×3", "", "hands", "axial (base end)", f"{p}01", "hip_cylinder:barrel",
      "Base eye with parking lugs on the flange, lugs horizontal (installed: along robot X).")
    s(f"{p}06", stage, jig, sub, "bolt", "PV-209×3", "", "hands", "axial (base end)", f"{p}05", "hip_cylinder:barrel",
      "Clockable end collar locks the base eye's clocking; one clocking serves all six positions.")
    s(f"{p}07", stage, jig, sub, "place", "PV-206×3", "", "hands", "above", f"{p}01", "hip_cylinder:barrel",
      "Load-holding valve block onto the barrel port pad (integral captive screws).")
    s(f"{p}08", stage, jig, sub, "place", "PV-207×3", "", "hands", "side (jig front)", f"{p}04;{p}06", "hip_cylinder:separate",
      "Telescoping index rail, collar to rod eye. Spans barrel and rod: separate (the model gives it two nodes).")
    s(f"{p}09", stage, jig, sub, "bench", "", "", "rig_control", "", f"{p}08", "",
      "Headstock wheel sets all three rods to neutral 1.323 m together (one ganged mechanism, like one clamp bar). State gate for the index pins.")
    s(f"{p}10", stage, jig, sub, "engage", "PV-208×3", "", "hands", "side (jig front)", f"{p}09", "hip_cylinder:separate",
      "Captive index pin into each rail at neutral: the cartridge's lock is IN from here and travels locked. Moving node of the lock control.")
    s(f"{p}11", stage, jig, sub, "connect", "PV-402×3", "", "hands", "above", f"{p}07;{p}10", "hip_cylinder:separate",
      "Hose pair onto the valve ports, ends capped and clipped to the collar for carrying. Flexes: separate. Build milestone: ready.")
    s(f"{p}12", stage, jig, sub, "bench", "", "", "rig_control", "", f"{p}11", "",
      "Open the three cradle clamps (one ganged clamp bar). The jig is the staging rack: batch B can't load until all three have left.")

cylinder_batch("A", "hip_cylinders_a", ["cyl_1","cyl_2","cyl_3"], "")

# ================================================================ gantry, per leg
def leg(side, p, stage, batch_last, prereq_hip):
    st = stage
    deck = "gantry (hip deck 8.40)"
    owner = "pelvis"
    tag = f"pelvis:hip-{side}"
    s(f"{p}-01", st, "leg_rig", owner, "engage", "", "", "leg_rig", "below", prereq_hip + (";leg:D03" if side == "L" else ";leg:D03-R"), "",
      f"Rise the prepared leg up into the socket: the bay tower's `rise+` (leg holder Revision 3; today the bogie box) tilts and raises it, and requires the hip secured on the gantry (fixed lamp). The holder stays engaged until {p}-18.")
    s(f"{p}-02", st, deck, owner, "bolt", "PV-120×1", "PV-H24140×2;W-24×2", "torque_wrench", "below", f"{p}-01", tag,
      "Retaining half (two-hand), 2 upward ring bolts. Halves interchangeable by 180°; either first.")
    s(f"{p}-03", st, deck, owner, "bolt", "PV-120×1", "PV-H24140×2;W-24×2", "torque_wrench", "below", f"{p}-01", tag,
      "Second half. Ball retained after both halves and all four pairs.")
    s(f"{p}-04", st, deck, owner, "bolt", "PV-130×2", "PV-H12060×4;W-12×4", "torque_wrench", "front", f"{p}-02;{p}-03", tag,
      "Stop cage halves round the neck collar tongues, 4 front seam screws.")
    n = 5
    for c, (where, acc) in enumerate([("outer/front","front"),("inner/front","front"),("inner/rear","rear")], 1):
        a, b, d, e = (f"{p}-{n+k:02d}" for k in range(4))
        s(a, st, deck, owner, "place", "PV-200×1 (prepared)", "", "two_hands", acc, f"{p}-04;{batch_last}", "",
          f"Cylinder {c} ({where}): any ready cartridge, carried up the lift. Its base-eye lugs drop into the clevis parking hooks and the catch closes over them: hands free.")
        s(b, st, deck, owner, "pin", "", "PV-P60220×2", "hands", acc, a, f"{owner}:separate",
          f"Upper pin, then guide the rod eye into the leg clevis rest (gate closes), lower pin. Each keeper snaps on seating; its release tab is on the entry side ({'+Y' if acc=='front' else '−Y'}).")
        s(d, st, deck, owner, "engage", "", "", "captive", acc, b, "",
          "Fold the parking catch to its stowed detent (captive control) so it can't restrict the eye.")
        s(e, st, deck, owner, "connect", "", "", "captive", acc, b, "",
          "Unclip the hose pair and couple it to the housing hard-line ports (captive dry-breaks).")
        n += 4
    s(f"{p}-17", st, deck, owner, "connect", "", "", "captive", "front", f"{p}-01", "",
      "Couple the leg's parked U-loop (leg-owned, fitted on the leg rig) to the hip service block PV-401.")
    s(f"{p}-18", st, "leg_rig", owner, "engage", "", "", "leg_rig", "below", f"{p}-04;{p}-06;{p}-10;{p}-14", "",
      "Release gate (the leg clamps switch at the dock): ring, cage, six pins and three locks in (they arrive in from the jig). Catches, hoses and the U-loop don't gate it. Then the empty return: pins out, noses in, struts fold; the tower lowers and tilts back, the beam drops into the bogie cradles and the bogie travels home (Revision 3).")
    s(f"{p}-19", st, deck, owner, "bolt", f"PV-521-{side}×1", "S-24090×4"+CAP+";W-24×4"+CAP, "captive_fasten", "rear", f"{p}-14;{p}-15;{p}-16", tag,
      "Rear side skirt (two-hand, lift) over the rear cylinder, 4 captive bolts; the horn window at |X| > 1.62 stays open. Remove it first for any cylinder undo.")
    s(f"{p}-20", st, "gantry (waist deck 11.20)", owner, "place", f"PV-510-{side}×1", "", "two_hands", "outboard", f"{p}-06;{p}-07;{p}-08;HA-02", f"{owner}:separate",
      "Outer plate hung on its lift-off hinge from the waist-deck side patch. Swings: separate.")
    s(f"{p}-21", st, "gantry (waist deck 11.20)", owner, "engage", "", "", "captive", "outboard", f"{p}-20", "",
      "Close the plate and snap its latch (opens 65° outward).")

leg("L", "HL", "left_leg_dock", "HC-A11", "HD-02")
cylinder_batch("B", "hip_cylinders_b", ["cyl_4","cyl_5","cyl_6"], "HL-05;HL-09;HL-13")
leg("R", "HR", "right_leg_dock", "HC-B11", "HL-18")

# ================================================================ guards
st = "hip_guards"
for side, n0 in [("L", 1), ("R", 5)]:
    sid = lambda k: f"HG-{n0+k:02d}"
    rack = f"guard_rack_{side}"
    sub = f"front_guard_{side.lower()}"
    s(sid(0), st, rack, sub, "place", f"PV-500-{side}×1", "", "staged", "", "", f"{sub}:guard",
      f"No manual page. Root of {sub}: the guard lies face-up on its floor rack, its store.")
    s(sid(1), st, rack, sub, "bolt", "PV-501×1", "H-12040×4;W-12×4", "torque_wrench", "above", sid(0), f"{sub}:guard",
      "Ochre top panel, 4 screws. Guard milestone: prepared.")
    leg_pre = "leg:D05" if side == "L" else "leg:D05-R"
    s(sid(2), st, "crane", "pelvis", "crane", f"PV-500-{side}×1 (prepared)", "", "crane", "above (in front of hip)",
      f"{sid(1)};HL-14;HR-14;HL-11;HR-11;HL-12;HR-12;HL-17;HR-17;HA-01;{leg_pre}", "",
      "Ridden trip rack→gantry front, upper gantry open, down the 0.5 m slot between hip front and deck edge. Knuckle stubs drop into the open hooks: seat holds; release. Receiver accepts only with both legs secured (milestones), the front catches stowed, front hoses and U-loops coupled, and both thigh front plates (LG-200, leg D05) fitted.")
    s(sid(3), st, "gantry (waist deck 11.20)", "pelvis", "pin", "PV-503×1", "", "hands", "outboard (transverse)", sid(2), "pelvis:armour",
      "Spring-return hinge pin through both hooks and the guard knuckles along X: retains the guard on its hinge.")

with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    for r in rows:
        w.writerow(r)
print(f"wrote {len(rows)} steps to {OUT}")
