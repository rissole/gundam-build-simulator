#!/usr/bin/env python3
"""Generate design/legs/leg-components-detailed.csv and build-steps.csv.

Scratch generator for the left-leg build design (2026-12-20). The CSVs are the
deliverables; this script only keeps their counts consistent while drafting.
"""
import csv, sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
OUT = ROOT / "design/legs"
P = "provisional 2026-12-20"
M1 = "modelled (LG-01-3D-01)"
M2 = "modelled (LG-01-3D-02)"
N2 = "models/leg-3d02/NOTES.md#provisional-inventory-and-batching"
BD = "build-design.md"
TH = "thigh-and-hip.md"
KN = "knee.md"
SC = "shin-and-calf.md"

# part_id, name, subassembly, category, qty, handed, finish, visibility, status, source
ROWS = [
    # ---- thigh frame
    ("LG-120-L", "Spar with integral hip neck and ball", "thigh-frame", "structure", 1, "yes", "gunmetal", "gap", M1, "leg-prototype-interface.md"),
    ("LG-110-L", "Detachable knee fork with integral transport pads", "thigh-frame", "structure", 1, "yes", "gunmetal", "gap", M1, "leg-prototype-interface.md"),
    ("LG-H24100", "M24x100 knee fork bolt", "thigh-frame", "hardware", 4, "no", "steel", "hidden", M1, "leg-prototype-interface.md"),
    ("W-24", "M24 washer (knee fork)", "thigh-frame", "hardware", 4, "no", "steel", "hidden", M1, "leg-prototype-interface.md"),
    ("LG-125", "Neck collar half with stop tongue", "thigh-frame", "joint", 2, "no", "gunmetal", "gap", P, TH + "#ball-neck-spar-and-retained-movement"),
    ("H-24070", "M24x70 bolt (neck collar clamp)", "thigh-frame", "hardware", 4, "no", "steel", "gap", P, TH + "#ball-neck-spar-and-retained-movement"),
    ("W-24", "M24 washer (neck collar clamp)", "thigh-frame", "hardware", 4, "no", "steel", "gap", P, TH + "#ball-neck-spar-and-retained-movement"),
    ("LG-240-L", "Hip cylinder lug carrier outer front", "thigh-frame", "structure", 1, "yes", "gunmetal", "gap", M1, TH + "#three-hydraulic-lower-lug-connections"),
    ("LG-242-L", "Hip cylinder lug carrier inner front", "thigh-frame", "structure", 1, "yes", "gunmetal", "gap", M1, TH + "#three-hydraulic-lower-lug-connections"),
    ("LG-244-L", "Hip cylinder lug carrier inner rear", "thigh-frame", "structure", 1, "yes", "gunmetal", "gap", M1, TH + "#three-hydraulic-lower-lug-connections"),
    ("LG-H24100", "M24x100 lug carrier bolt", "thigh-frame", "hardware", 6, "no", "steel", "hidden", M1, TH + "#three-hydraulic-lower-lug-connections"),
    ("W-24", "M24 washer (lug carriers)", "thigh-frame", "hardware", 6, "no", "steel", "hidden", M1, TH + "#three-hydraulic-lower-lug-connections"),
    # ---- knee joint
    ("LG-130", "Knee journal bearing", "knee-joint", "joint", 2, "no", "gunmetal", "hidden", M1, "leg-prototype-interface.md"),
    ("LG-135", "Knee thrust spacer", "knee-joint", "joint", 2, "no", "gunmetal", "hidden", M1, "leg-prototype-interface.md"),
    ("LG-140", "Shouldered knee axle", "knee-joint", "joint", 1, "no", "gunmetal", "hidden", M1, "leg-prototype-interface.md"),
    ("LG-150", "Axle retaining cap", "knee-joint", "joint", 1, "no", "gunmetal", "gap", M1, "leg-prototype-interface.md"),
    ("H-12050", "M12x50 axle cap screw", "knee-joint", "hardware", 2, "no", "steel", "gap", M1, "leg-prototype-interface.md"),
    ("W-12", "M12 washer (axle cap)", "knee-joint", "hardware", 2, "no", "steel", "gap", M1, "leg-prototype-interface.md"),
    ("LG-155", "Knee extension stop block", "knee-joint", "joint", 2, "no", "gunmetal", "gap", P, KN + "#knee-refinement"),
    ("H-24070", "M24x70 bolt (knee stops)", "knee-joint", "hardware", 4, "no", "steel", "gap", P, KN + "#knee-refinement"),
    ("W-24", "M24 washer (knee stops)", "knee-joint", "hardware", 4, "no", "steel", "gap", P, KN + "#knee-refinement"),
    # ---- knee cylinder bench build (one row per design; qty covers both cylinders)
    ("LG-340", "Knee hydraulic cylinder (prepared assembly of LG-341 to LG-344 and LG-347 to LG-365; not a separate object)", "knee-cylinder", "assembly", 2, "no", "gunmetal with polished rod", "gap", M1, KN + "#knee"),
    ("LG-341", "Knee cylinder barrel with integral base eye", "knee-cylinder", "actuator", 2, "no", "gunmetal", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-342", "Knee cylinder gland nut", "knee-cylinder", "actuator", 2, "no", "gunmetal", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-343", "Knee cylinder rod with piston", "knee-cylinder", "actuator", 2, "no", "polished steel", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-344", "Threaded rod eye", "knee-cylinder", "joint", 2, "no", "gunmetal", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-347", "Knee cylinder spherical eye bearing", "knee-cylinder", "joint", 4, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-348", "Eye bearing retaining ring", "knee-cylinder", "joint", 4, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-349", "Knee cylinder load-holding valve block", "knee-cylinder", "service", 2, "no", "gunmetal", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-350", "Rod-eye lock collar", "knee-cylinder", "joint", 2, "no", "gunmetal", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-351", "Rod wiper seal", "knee-cylinder", "actuator", 2, "no", "dark rubber", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-352", "Linear position sensor with captive lead", "knee-cylinder", "electrical", 2, "no", "gunmetal", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-353", "Knee cylinder external neutral index rail", "knee-cylinder", "joint", 2, "no", "steel", "gap", P, BD + "#knee-restraint"),
    ("LG-354", "Knee cylinder captive neutral index pin", "knee-cylinder", "joint", 2, "no", "steel", "gap", P, BD + "#knee-restraint"),
    ("LG-355", "Piston wear ring", "knee-cylinder", "actuator", 4, "no", "bronze", "hidden", "provisional 2026-12-25", "model-briefs/04b-knee-cylinder-works.md"),
    ("LG-356", "Position magnet ring", "knee-cylinder", "electrical", 2, "no", "gunmetal", "hidden", "provisional 2026-12-25", "model-briefs/04b-knee-cylinder-works.md"),
    ("LG-357", "Piston seal", "knee-cylinder", "actuator", 2, "no", "dark rubber", "hidden", "provisional 2026-12-25", "model-briefs/04b-knee-cylinder-works.md"),
    ("LG-358", "Rod seal", "knee-cylinder", "actuator", 2, "no", "dark rubber", "hidden", "provisional 2026-12-25", "model-briefs/04b-knee-cylinder-works.md"),
    ("LG-359", "Gland O-ring", "knee-cylinder", "actuator", 2, "no", "dark rubber", "gap", "provisional 2026-12-25", "model-briefs/04b-knee-cylinder-works.md"),
    ("LG-360", "Check-valve poppet", "knee-cylinder", "service", 2, "no", "polished steel", "hidden", "provisional 2026-12-25", "model-briefs/04b-knee-cylinder-works.md"),
    ("LG-361", "Check-valve spring", "knee-cylinder", "service", 2, "no", "steel", "hidden", "provisional 2026-12-25", "model-briefs/04b-knee-cylinder-works.md"),
    ("LG-362", "Check-valve plug", "knee-cylinder", "service", 2, "no", "steel", "gap", "provisional 2026-12-25", "model-briefs/04b-knee-cylinder-works.md"),
    ("LG-363", "Valve port plug", "knee-cylinder", "service", 4, "no", "steel", "gap", "provisional 2026-12-25", "model-briefs/04b-knee-cylinder-works.md"),
    ("LG-364", "Valve port seal", "knee-cylinder", "service", 4, "no", "dark rubber", "hidden", "provisional 2026-12-25", "model-briefs/04b-knee-cylinder-works.md"),
    ("LG-365", "Grease nipple", "knee-cylinder", "joint", 4, "no", "bronze", "gap", "provisional 2026-12-25", "model-briefs/04b-knee-cylinder-works.md"),
    ("H-12040", "M12x40 bolt (knee cylinder valve blocks)", "knee-cylinder", "hardware", 8, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("W-12", "M12 washer (knee cylinder valve blocks)", "knee-cylinder", "hardware", 8, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("H-12030", "M12x30 bolt (rod-eye lock collars)", "knee-cylinder", "hardware", 4, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("W-12", "M12 washer (rod-eye lock collars)", "knee-cylinder", "hardware", 4, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("H-12030", "M12x30 bolt (position sensors)", "knee-cylinder", "hardware", 4, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("W-12", "M12 washer (position sensors)", "knee-cylinder", "hardware", 4, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("H-12040", "M12x40 bolt (neutral index rails)", "knee-cylinder", "hardware", 4, "no", "steel", "gap", P, BD + "#knee-restraint"),
    ("W-12", "M12 washer (neutral index rails)", "knee-cylinder", "hardware", 4, "no", "steel", "gap", P, BD + "#knee-restraint"),
    # ---- knee drive (mounting)
    ("LG-345-A", "Knee cylinder upper mount bracket outer", "knee-drive", "structure", 1, "no", "gunmetal", "hidden", M1, KN + "#knee"),
    ("LG-345-B", "Knee cylinder upper mount bracket inner", "knee-drive", "structure", 1, "no", "gunmetal", "hidden", M1, KN + "#knee"),
    ("LG-346-A", "Knee cylinder lower mount bracket outer", "knee-drive", "structure", 1, "no", "gunmetal", "gap", M1, KN + "#knee"),
    ("LG-346-B", "Knee cylinder lower mount bracket inner", "knee-drive", "structure", 1, "no", "gunmetal", "gap", M1, KN + "#knee"),
    ("H-24070", "M24x70 bolt (upper knee cylinder brackets)", "knee-drive", "hardware", 8, "no", "steel", "hidden", P, KN + "#knee-refinement"),
    ("W-24", "M24 washer (upper knee cylinder brackets)", "knee-drive", "hardware", 8, "no", "steel", "hidden", P, KN + "#knee-refinement"),
    ("H-24070", "M24x70 bolt (lower knee cylinder brackets)", "knee-drive", "hardware", 8, "no", "steel", "hidden", P, KN + "#knee-refinement"),
    ("W-24", "M24 washer (lower knee cylinder brackets)", "knee-drive", "hardware", 8, "no", "steel", "hidden", P, KN + "#knee-refinement"),
    ("LG-P95280", "Knee cylinder eye pin 95x280", "knee-drive", "joint", 4, "no", "steel", "gap", P, KN + "#model-settled-working-values--2026-11-01"),
    ("LG-K95", "Knee cylinder eye-pin keeper", "knee-drive", "joint", 4, "no", "steel", "gap", P, KN + "#model-settled-working-values--2026-11-01"),
    ("H-12030", "M12x30 bolt (knee eye-pin keepers)", "knee-drive", "hardware", 4, "no", "steel", "gap", P, KN + "#model-settled-working-values--2026-11-01"),
    ("W-12", "M12 washer (knee eye-pin keepers)", "knee-drive", "hardware", 4, "no", "steel", "gap", P, KN + "#model-settled-working-values--2026-11-01"),
    # ---- shin frame
    ("LG-100-L", "Structural shin beam with integral transport pads", "shin-frame", "structure", 1, "yes", "gunmetal", "gap", M1, "leg-prototype-interface.md"),
    ("H-36090", "M36x90 bolt (shin flange; leg-owned, was foot hardware)", "shin-frame", "hardware", 4, "no", "steel", "hidden", M1, "foot-and-ankle/hardware.csv"),
    ("W-36", "M36 washer (shin flange; leg-owned, was foot hardware)", "shin-frame", "hardware", 4, "no", "steel", "hidden", M1, "foot-and-ankle/hardware.csv"),
    ("LG-513", "Shin electrical socket (foot input bulkhead)", "shin-frame", "electrical", 1, "no", "gunmetal", "gap", P, SC + "#connection-to-the-foot"),
    ("H-12030", "M12x30 bolt (shin socket)", "shin-frame", "hardware", 4, "no", "steel", "hidden", P, SC + "#connection-to-the-foot"),
    ("W-12", "M12 washer (shin socket)", "shin-frame", "hardware", 4, "no", "steel", "hidden", P, SC + "#connection-to-the-foot"),
    # ---- thruster cradle
    ("LG-440", "Thruster cradle", "thruster-cradle", "structure", 1, "no", "gunmetal", "hidden", M1, SC + "#shin-and-calf-structure"),
    ("H-36140", "M36x140 bolt (cradle to shin)", "thruster-cradle", "hardware", 4, "no", "steel", "hidden", P, SC + "#shin-and-calf-structure"),
    ("W-36", "M36 washer (cradle to shin)", "thruster-cradle", "hardware", 4, "no", "steel", "hidden", P, SC + "#shin-and-calf-structure"),
    ("LG-441", "Engine retaining ring", "thruster-cradle", "structure", 2, "no", "gunmetal", "hidden", P, SC + "#calf-thrusters"),
    ("LG-H24100", "M24x100 bolt (engine retaining rings)", "thruster-cradle", "hardware", 12, "no", "steel", "hidden", P, SC + "#calf-thrusters"),
    ("W-24", "M24 washer (engine retaining rings)", "thruster-cradle", "hardware", 12, "no", "steel", "hidden", P, SC + "#calf-thrusters"),
    ("LG-442", "Thruster bay heat shield", "thruster-cradle", "structure", 1, "no", "gunmetal", "hidden", P, SC + "#calf-thrusters"),
    ("H-12040", "M12x40 bolt (heat shield)", "thruster-cradle", "hardware", 4, "no", "steel", "hidden", P, SC + "#calf-thrusters"),
    ("W-12", "M12 washer (heat shield)", "thruster-cradle", "hardware", 4, "no", "steel", "hidden", P, SC + "#calf-thrusters"),
    ("LG-444", "Shroud hanger rail", "thruster-cradle", "structure", 2, "no", "gunmetal", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("H-24090", "M24x90 bolt (shroud hangers)", "thruster-cradle", "hardware", 4, "no", "steel", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("W-24", "M24 washer (shroud hangers)", "thruster-cradle", "hardware", 4, "no", "steel", "hidden", P, SC + "#shin-and-calf-refinement"),
    # ---- thruster unit bench build
    ("LG-450", "Calf thruster unit (prepared assembly of LG-451 to LG-455; not a separate object)", "thruster-unit", "assembly", 2, "no", "gunmetal with bronze nozzle lining", "exposed", M1, SC + "#calf-thrusters"),
    ("LG-451", "Engine body with injector head", "thruster-unit", "thruster", 2, "no", "gunmetal", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-452", "Bell nozzle with bronze lining", "thruster-unit", "thruster", 2, "no", "gunmetal with bronze lining", "exposed", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-453", "Nozzle V-band clamp half", "thruster-unit", "thruster", 4, "no", "steel", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-454", "Propellant valve and igniter block", "thruster-unit", "thruster", 2, "no", "gunmetal", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-455-A", "Front nozzle collar band half", "thruster-unit", "thruster", 4, "no", "steel", "exposed", P, "../../models/leg-lg01/MODELING_NOTES.md#shin-and-calf"),
    ("LG-455-B", "Rear nozzle collar band half", "thruster-unit", "thruster", 4, "no", "steel", "exposed", P, "../../models/leg-lg01/MODELING_NOTES.md#shin-and-calf"),
    ("H-12040", "M12x40 bolt (V-band clamps)", "thruster-unit", "hardware", 4, "no", "steel", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("W-12", "M12 washer (V-band clamps)", "thruster-unit", "hardware", 4, "no", "steel", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("H-12040", "M12x40 bolt (valve and igniter blocks)", "thruster-unit", "hardware", 8, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("W-12", "M12 washer (valve and igniter blocks)", "thruster-unit", "hardware", 8, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("H-12030", "M12x30 bolt (collar bands)", "thruster-unit", "hardware", 8, "no", "steel", "exposed", P, BD + "#bench-builds-and-rig-builds"),
    ("W-12", "M12 washer (collar bands)", "thruster-unit", "hardware", 8, "no", "steel", "exposed", P, BD + "#bench-builds-and-rig-builds"),
    # ---- services
    ("LG-250-L", "Leg service block (power/data, hydraulic and propellant dry-breaks)", "services", "service", 1, "yes", "gunmetal", "hidden", M1 + "; position provisional pending spar run", TH + "#services-armor-gaps-and-preparation-boundary"),
    ("H-24070", "M24x70 bolt (service block)", "services", "hardware", 4, "no", "steel", "hidden", P, TH + "#services-armor-gaps-and-preparation-boundary"),
    ("W-24", "M24 washer (service block)", "services", "hardware", 4, "no", "steel", "hidden", P, TH + "#services-armor-gaps-and-preparation-boundary"),
    ("LG-255", "Protected service U-loop (power/data, hydraulic, propellant)", "services", "service", 1, "no", "gunmetal", "gap", M1, TH + "#services-armor-gaps-and-preparation-boundary"),
    ("LG-256", "U-loop spar clip", "services", "service", 2, "no", "gunmetal", "gap", P, TH + "#services-armor-gaps-and-preparation-boundary"),
    ("H-12030", "M12x30 bolt (U-loop clips)", "services", "hardware", 4, "no", "steel", "gap", P, TH + "#services-armor-gaps-and-preparation-boundary"),
    ("W-12", "M12 washer (U-loop clips)", "services", "hardware", 4, "no", "steel", "gap", P, TH + "#services-armor-gaps-and-preparation-boundary"),
    ("LG-500", "Knee hydraulic manifold", "services", "service", 1, "no", "gunmetal", "gap", P, KN + "#knee-refinement"),
    ("H-12040", "M12x40 bolt (knee manifold)", "services", "hardware", 4, "no", "steel", "gap", P, KN + "#knee-refinement"),
    ("W-12", "M12 washer (knee manifold)", "services", "hardware", 4, "no", "steel", "gap", P, KN + "#knee-refinement"),
    ("LG-501-L", "Thigh hydraulic line pair (rigid)", "services", "service", 1, "yes", "steel", "gap", P, TH + "#thigh-refinement"),
    ("LG-502-A", "Outer knee cylinder hose pair with fittings", "services", "service", 1, "no", "black rubber", "gap", P, KN + "#knee-refinement"),
    ("LG-502-B", "Inner knee cylinder hose pair with fittings", "services", "service", 1, "no", "black rubber", "gap", P, KN + "#knee-refinement"),
    ("LG-503-L", "Thigh thruster feed line pair (rigid)", "services", "service", 1, "yes", "steel", "gap", P, SC + "#calf-thrusters"),
    ("LG-504", "Knee crossover feed hose pair", "services", "service", 1, "no", "black rubber", "gap", P, SC + "#calf-thrusters"),
    ("LG-505", "Thruster feed manifold", "services", "service", 1, "no", "gunmetal", "hidden", P, SC + "#calf-thrusters"),
    ("H-12040", "M12x40 bolt (feed manifold)", "services", "hardware", 4, "no", "steel", "hidden", P, SC + "#calf-thrusters"),
    ("W-12", "M12 washer (feed manifold)", "services", "hardware", 4, "no", "steel", "hidden", P, SC + "#calf-thrusters"),
    ("LG-506-A", "Upper engine feed hose pair", "services", "service", 1, "no", "black rubber", "hidden", P, SC + "#calf-thrusters"),
    ("LG-506-B", "Lower engine feed hose pair", "services", "service", 1, "no", "black rubber", "hidden", P, SC + "#calf-thrusters"),
    ("LG-510", "Thigh power and data harness with sensor branches", "services", "electrical", 1, "no", "dark rubber", "gap", P, TH + "#thigh-refinement"),
    ("LG-511", "Knee crossover harness", "services", "electrical", 1, "no", "dark rubber", "gap", P, KN + "#knee-refinement"),
    ("LG-512", "Shin harness with igniter branches", "services", "electrical", 1, "no", "dark rubber", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("LG-520-A", "Upper run clamp block", "services", "service", 1, "no", "gunmetal", "gap", P, "../../models/leg-lg01/MODELING_NOTES.md#thigh"),
    ("LG-520-B", "Lower run clamp block", "services", "service", 1, "no", "gunmetal", "gap", P, "../../models/leg-lg01/MODELING_NOTES.md#thigh"),
    ("LG-520-C", "Rear run clamp block", "services", "service", 1, "no", "gunmetal", "gap", P, "../../models/leg-lg01/MODELING_NOTES.md#thigh"),
    ("H-12030", "M12x30 bolt (run clamp blocks)", "services", "hardware", 6, "no", "steel", "gap", P, "../../models/leg-lg01/MODELING_NOTES.md#thigh"),
    ("W-12", "M12 washer (run clamp blocks)", "services", "hardware", 6, "no", "steel", "gap", P, "../../models/leg-lg01/MODELING_NOTES.md#thigh"),
    ("LG-521", "Shin harness clamp", "services", "service", 4, "no", "gunmetal", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("H-12030", "M12x30 bolt (shin harness clamps)", "services", "hardware", 4, "no", "steel", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("W-12", "M12 washer (shin harness clamps)", "services", "hardware", 4, "no", "steel", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("LG-230", "Rear service channel cable guard", "services", "service", 1, "no", "gunmetal", "gap", M1 + "; position provisional pending spar run", TH + "#thigh"),
    ("LG-H12230", "M12x230 bolt (cable guard)", "services", "hardware", 6, "no", "steel", "gap", P, TH + "#thigh"),
    ("W-12", "M12 washer (cable guard)", "services", "hardware", 6, "no", "steel", "gap", P, TH + "#thigh"),
    # ---- thigh armour (LG-01-3D-02)
    ("LG-200", "Thigh front plate", "thigh-armor", "armor", 1, "no", "off-white", "exposed", M2, TH + "#thigh"),
    ("LG-210-L", "Thigh outer side plate", "thigh-armor", "armor", 1, "yes", "off-white", "exposed", M2, TH + "#thigh"),
    ("LG-215-L", "Thigh inner side plate", "thigh-armor", "armor", 1, "yes", "off-white", "exposed", M2, TH + "#thigh"),
    ("LG-220-L", "Thigh rear cover outer", "thigh-armor", "armor", 1, "yes", "off-white", "exposed", M2, TH + "#thigh"),
    ("LG-225-L", "Thigh rear cover inner", "thigh-armor", "armor", 1, "yes", "off-white", "exposed", M2, TH + "#thigh"),
    ("LG-260-A", "Thigh front plate outrigger (first of mirrored pair)", "thigh-armor", "structure", 1, "no", "gunmetal", "hidden", P, N2),
    ("LG-260-B", "Thigh front plate outrigger (mirrored)", "thigh-armor", "structure", 1, "no", "gunmetal", "hidden", P, N2),
    ("LG-265-L", "Thigh outer cheek stay", "thigh-armor", "structure", 1, "yes", "gunmetal", "hidden", P, N2),
    ("LG-266-L", "Thigh inner cheek stay", "thigh-armor", "structure", 1, "yes", "gunmetal", "hidden", P, N2),
    ("LG-270-L", "Thigh outer rear stay", "thigh-armor", "structure", 1, "yes", "gunmetal", "hidden", P, N2),
    ("LG-271-L", "Thigh inner rear stay", "thigh-armor", "structure", 1, "yes", "gunmetal", "hidden", P, N2),
    ("S-36140", "M36x140 captive screw (thigh plates)", "thigh-armor", "hardware", 20, "no", "steel", "gap", P, N2),
    ("W-36", "M36 washer, 6 mm shared (thigh plates; modelled 5 mm, correct next run)", "thigh-armor", "hardware", 20, "no", "steel", "gap", P, N2),
    ("S-24090", "M24x90 captive screw (LG-200 front rib ties)", "thigh-armor", "hardware", 4, "no", "steel", "gap", P, N2),
    ("W-24", "M24 washer (LG-200 front rib ties)", "thigh-armor", "hardware", 4, "no", "steel", "gap", P, N2),
    ("S-24090", "M24x90 captive screw (LG-210-L field screws)", "thigh-armor", "hardware", 4, "no", "steel", "gap", P, N2),
    ("W-24", "M24 washer (LG-210-L field screws)", "thigh-armor", "hardware", 4, "no", "steel", "gap", P, N2),
    ("H-24090", "M24x90 bolt (thigh bracket feet)", "thigh-armor", "hardware", 16, "no", "steel", "hidden", P, N2),
    ("W-24", "M24 washer (thigh bracket feet)", "thigh-armor", "hardware", 16, "no", "steel", "hidden", P, N2),
    # ---- knee armour
    ("LG-300", "Kneecap shield", "knee-armor", "armor", 1, "no", "safety ochre", "exposed", M1, KN + "#knee"),
    ("LG-310", "Kneecap bracket", "knee-armor", "structure", 1, "no", "gunmetal", "hidden", M1, KN + "#knee"),
    ("H-24090", "M24x90 bolt (kneecap bracket)", "knee-armor", "hardware", 4, "no", "steel", "hidden", P, "../../models/leg-3d02/output/knee/triangles.csv"),
    ("W-24", "M24 washer (kneecap bracket)", "knee-armor", "hardware", 4, "no", "steel", "hidden", P, KN + "#knee"),
    ("S-24090", "M24x90 captive screw (kneecap)", "knee-armor", "hardware", 4, "no", "steel", "gap", P, KN + "#knee"),
    ("W-24", "M24 washer (kneecap)", "knee-armor", "hardware", 4, "no", "steel", "gap", P, KN + "#knee"),
    ("LG-320-L", "Knee side guard outer", "knee-armor", "armor", 1, "yes", "off-white", "exposed", M1, KN + "#knee"),
    ("LG-325-L", "Knee side guard inner", "knee-armor", "armor", 1, "yes", "off-white", "exposed", M1, KN + "#knee"),
    ("S-24090", "M24x90 captive screw (knee side guards)", "knee-armor", "hardware", 4, "no", "steel", "gap", P, "../../models/leg-3d02/output/knee/triangles.csv"),
    ("W-24", "M24 washer (knee side guards)", "knee-armor", "hardware", 4, "no", "steel", "gap", P, "../../models/leg-3d02/output/knee/triangles.csv"),
    ("LG-330", "Recessed knee bearing cover", "knee-armor", "armor", 2, "no", "gunmetal", "exposed", M1, KN + "#knee"),
    ("H-12040", "M12x40 bolt (bearing covers)", "knee-armor", "hardware", 8, "no", "steel", "exposed", P, KN + "#knee"),
    ("W-12", "M12 washer (bearing covers)", "knee-armor", "hardware", 8, "no", "steel", "exposed", P, KN + "#knee"),
    # ---- calf armour
    ("LG-400", "Front shin plate", "calf-armor", "armor", 1, "no", "off-white", "exposed", M1, SC + "#shin-and-calf-structure"),
    ("LG-480", "Shin front plate stay", "calf-armor", "structure", 2, "no", "gunmetal", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("LG-410-L", "Calf side shell outer", "calf-armor", "armor", 1, "yes", "off-white", "exposed", M1, SC + "#shin-and-calf-structure"),
    ("LG-415-L", "Calf side shell inner", "calf-armor", "armor", 1, "yes", "off-white", "exposed", M1, SC + "#shin-and-calf-structure"),
    ("LG-482-L", "Calf outer shell stay", "calf-armor", "structure", 1, "yes", "gunmetal", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("LG-483-L", "Calf inner shell stay", "calf-armor", "structure", 1, "yes", "gunmetal", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("H-24090", "M24x90 bolt (calf and shin stay feet)", "calf-armor", "hardware", 8, "no", "steel", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("W-24", "M24 washer (calf and shin stay feet)", "calf-armor", "hardware", 8, "no", "steel", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("LG-420", "Rear engine shroud", "calf-armor", "armor", 1, "no", "off-white", "exposed", M1, SC + "#shin-and-calf-structure"),
    ("S-36140", "M36x140 captive screw (calf plates and shroud)", "calf-armor", "hardware", 16, "no", "steel", "gap", P, SC + "#shin-and-calf-refinement"),
    ("W-36", "M36 washer (calf plates and shroud)", "calf-armor", "hardware", 16, "no", "steel", "gap", P, SC + "#shin-and-calf-refinement"),
    ("LG-430", "Central bridge panel", "calf-armor", "armor", 1, "no", "off-white", "exposed", M1, SC + "#calf-thrusters"),
    ("S-24090", "M24x90 captive screw (bridge panel)", "calf-armor", "hardware", 4, "no", "steel", "gap", P, SC + "#calf-thrusters"),
    ("W-24", "M24 washer (bridge panel)", "calf-armor", "hardware", 4, "no", "steel", "gap", P, SC + "#calf-thrusters"),
    ("LG-460-A", "Calf access hatch outer", "calf-armor", "service", 1, "no", "off-white", "exposed", M1, "visual-design/turnaround/README.md"),
    ("LG-460-B", "Calf access hatch inner", "calf-armor", "service", 1, "no", "off-white", "exposed", M1, "visual-design/turnaround/README.md"),
    ("LG-461", "Hatch hinge pin", "calf-armor", "joint", 2, "no", "steel", "gap", P, "visual-design/turnaround/README.md"),
    ("H-12030", "M12x30 bolt (hatch hinge pin keepers)", "calf-armor", "hardware", 2, "no", "steel", "gap", P, "visual-design/turnaround/README.md"),
    ("W-12", "M12 washer (hatch hinge pin keepers)", "calf-armor", "hardware", 2, "no", "steel", "gap", P, "visual-design/turnaround/README.md"),
    ("LG-470", "Grab rail", "calf-armor", "service", 2, "no", "safety ochre", "exposed", M1, "visual-design/turnaround/README.md"),
    ("H-24070", "M24x70 bolt (grab rails)", "calf-armor", "hardware", 4, "no", "steel", "exposed", P, "visual-design/turnaround/README.md"),
    ("W-24", "M24 washer (grab rails)", "calf-armor", "hardware", 4, "no", "steel", "exposed", P, "visual-design/turnaround/README.md"),
]

# step_id, stage, station, subassembly, action, parts, hardware, tool, access_dir, prereq, merge_after, notes
# Prerequisites may name another manual's step: foot:T04 (foot build-steps.csv),
# hip:HL-17 (design/torso/hip-build-steps.csv).
R0 = "leg rig, roll 0 (front up)"
R180 = "leg rig, roll 180 (rear up)"
BENCH = "workbench long hold (one unit per bench)"
GANTRY = "gantry, deck 8.4"
SEAT = " Seat holds the landed load: release the hook, then fasten."
S = []
PEND_NOSE = " Pending: the armour builder is measuring this with the leg clamps released and at the gantry, because the holder's nose fills the plate's window."
PEND_FRONT = " Pending: the armour builder is measuring the clash with the locked beam brace."
PEND_REAR = " Pending: the armour builder is measuring this from the gantry's rear deck; if it works, this row moves there and needs no turnover."

def st(*a):
    S.append(a)

# ---- bench batch: both knee cylinders on the workbenches (B01..B07)
st("B01", "bench", BENCH, "knee-cylinder", "place", "LG-343x2;LG-358x2;LG-342x2;LG-359x2;LG-351x2", "", "two-hand carry", "axial (rod end)", "", "", "The rod is the root: hung along the bench between its two stands, so the works go together in the open. Then the rod seal, the gland nut over it, the gland's O-ring and the wiper. One cylinder is built and pinned into the leg before the other is started. TILT rolls it about its own length; TURN is refused, because it is as long as the bench.")
st("B02", "bench", BENCH, "knee-cylinder", "place", "LG-355x4;LG-357x2;LG-356x2", "", "hand", "axial (piston end)", "B01", "", "Wear ring, piston seal, magnet ring, wear ring, each stretched into its groove. The gland's O-ring passes the bare piston, so it goes on first.")
st("B03", "bench", BENCH, "knee-cylinder", "place", "LG-341x2", "", "gland spanner", "axial (piston end)", "B02", "", "The barrel slides over the finished works, and the gland nut screws into it.")
st("B04", "bench", BENCH, "knee-cylinder", "place", "LG-344x2;LG-347x4;LG-365x4", "LG-348x4", "circlip pliers", "axial (rod end) and +X (eye axis)", "B03", "", "Thread each rod eye on, clocked parallel to its base eye. Press a bearing into both eyes and ring it; a grease nipple in each eye's rim. The rod eye itself only waits for the wiper.")
st("B05", "bench", BENCH, "knee-cylinder", "bolt", "LG-350x2", "H-12030x4;W-12x4", "torque wrench M12", "radial", "B04", "knee_cylinder_rod", "Lock collar on each rod eye thread.")
st("B06", "bench", BENCH, "knee-cylinder", "bolt", "LG-364x4;LG-349x2;LG-360x2;LG-361x2;LG-362x2;LG-363x4", "H-12040x8;W-12x8", "torque wrench M12", "above", "B03", "", "Port seals, then the load-holding valve block over them on the barrel head. Then its check valve: poppet, spring and plug, and the two port plugs.")
st("B07", "bench", BENCH, "knee-cylinder", "bolt", "LG-352x2;LG-353x2;LG-354x2", "H-12030x4;W-12x4;H-12040x4;W-12x4", "torque wrench M12", "from the bench front", "B05;B06", "knee_cylinder_barrel", "Position sensor, then the index rail and its captive pin. The rail is the gauge: it fits rod eye to collar only at neutral length. Cylinder ready (LG-340); it is carried to the leg.")
# ---- bench batch: both thruster units on the workbenches (B08..B13)
st("B08", "bench", BENCH, "thruster-unit", "place", "LG-451x2", "", "two-hand carry", "from the bench front", "", "", "Both thruster units, one per workbench, each hung on the bench's long hold. Engine body first.")
st("B09", "bench", BENCH, "thruster-unit", "place", "LG-441x2", "", "hand", "along the engine axis", "B08", "", "Retaining ring onto the body, against its flange. It goes on before the nozzle, because the bell is wider than the ring. It travels with the engine.")
st("B10", "bench", BENCH, "thruster-unit", "place", "LG-452x2", "", "two-hand carry", "along the engine axis", "B09", "", "Bell nozzle onto the chamber flange; the spigot locates it.")
st("B11", "bench", BENCH, "thruster-unit", "bolt", "LG-453x4", "H-12040x4;W-12x4", "torque wrench M12", "radial", "B10", "", "Two V-band halves round each joint, one from each side, then two bolts, one from each side. The halves are the same part.")
st("B12", "bench", BENCH, "thruster-unit", "bolt", "LG-454x2", "H-12040x8;W-12x8", "torque wrench M12", "radial (head side)", "B08", "", "Propellant valve and igniter block on each injector head.")
st("B13", "bench", BENCH, "thruster-unit", "bolt", "LG-455-Ax4;LG-455-Bx4", "H-12030x8;W-12x8", "torque wrench M12", "radial", "B11;B12", "thruster_unit", "Front and rear collar bands on each bell. Each is two equal halves with two bolts, one from each side. Unit ready (LG-450); it waits on its bench.")

# ---- skeleton (roll 0). The foot manual owns its transfer: foot T01-T04 seat the
# complete foot at the leg rig's foot station on the sole support and pallet #1.
st("S01", "skeleton", R0, "shin-frame", "crane", "LG-100-Lx1", "", "service crane (ridden)", "-Z (axial onto key)", "foot:T04", "", "Shin onto the adapter key and the holder's outer shin nose: the pad lug's rear edge drops onto the nose's open-front lower lip and the captive shot pin snaps into its bore. Right leg (S01-R): the empty holder came home released, so NEXT LEG switches to the right strongback and GRAB deploys its noses before this trip." + SEAT)
st("S02", "skeleton", R0, "shin-frame", "bolt", "", "H-36090x4;W-36x4", "torque wrench M36", "-Z (heads from knee side)", "S01", "", "Ankle flange, four M36 in the 80 x 120 socket corridors. Leg-owned (coordinator rule); the foot rig's sole support and pallet #1 hold the foot until these are in.")
st("S03", "skeleton", R0, "shin-frame", "engage", "", "", "tailstock (drag)", "-Z (from the sole end)", "S02", "", "Tailstock IN: the spindle carriage lowers to the axis and the arm slides advance 0.85 m along the lane; the fork arms (|x| 0.95-1.15, beside the foot rig's sole support) take pallet #1's lug pins in their tip slots and the latches snap. Then the foot manual's T05 draws the sole support's back bolts and withdraws it, leaving the pallet on the tailstock. Right leg (S03-R): the same on pallet #2 under the right foot; the foot rig then withdraws as in foot T05.")
st("S04", "skeleton", R0, "shin-frame", "engage", "", "", "joint restraints", "-X and +X", "S02", "", "Ankle braces, outboard then inboard.")
st("S05", "skeleton", R0, "shin-frame", "bolt", "LG-513x1", "H-12030x4;W-12x4", "torque wrench M12", "+X (inner face)", "S02", "", "Shin socket at the foot plug datum.")
st("S06", "skeleton", R0, "shin-frame", "connect", "", "", "hand", "+X (inner face)", "S05", "", "Unpark the FA-605-L shin plug (fitted in the foot by the foot manual) and mate it into LG-513. Independent of the knee work.")
# the shin harness goes in at roll 0, while its lower end is in reach
st("V11", "services", R0, "services", "connect", "LG-512x1", "", "hand", "+X and -Y", "S05", "", "Shin harness: lower plug into LG-513, then up the shin's inner side. Done at roll 0: at roll 180 the socket is 2.6 m from the walkway, out of reach. Its two igniter branches and its crossover branch stay strapped to it in one hank, between the upper two clamps.")
st("V13", "services", R0, "services", "bolt", "LG-521x4", "H-12030x4;W-12x4", "torque wrench M12, clatter bar", "-Y and +X", "V11", "", "Four clamps over the shin harness, one bolt each; then the clatter bar throws their latches, the lower pair and the upper pair.")
st("S07", "skeleton", R0, "knee-joint", "place", "LG-130x2", "", "hand", "-X and +X (axial)", "S04", "", "Both journal bearings into the shin knee boss.")
st("S08", "skeleton", R0, "knee-joint", "place", "LG-135x2", "", "hand", "-X and +X (axial)", "S07", "", "A thrust spacer at each end of the boss.")
st("S09", "skeleton", R0, "thigh-frame", "crane", "LG-110-Lx1", "", "service crane (ridden)", "-Z (axial over boss)", "S08", "", "Fork cheeks straddle the boss and spacers; the outer fork pad's lug lands on the holder's outer fork nose and its shot pin snaps in." + SEAT)
st("S10", "skeleton", R0, "knee-joint", "place", "LG-140x1", "", "two-hand carry, hand ram", "-X outboard, travels +X", "S09", "", "Axle into the bore by hand from the walkway; it stops 0.30 m out. That side's hand ram drives it home in three swings. Both knees.")
st("S11", "skeleton", R0, "knee-joint", "bolt", "LG-150x1", "H-12050x2;W-12x2", "torque wrench M12", "-X outboard", "S10", "", "Retaining cap.")
st("S12", "skeleton", R0, "knee-joint", "engage", "", "", "joint restraints", "-X and +X", "S11", "", "Knee braces.")
st("S13", "skeleton", R0, "thigh-frame", "crane", "LG-120-Lx1", "", "service crane (ridden)", "-Z (axial onto flange)", "S12", "", "Spar onto the flat fork flange, lined up by its four bolt holes; ball end toward the turnover." + SEAT)
st("S14", "skeleton", R0, "thigh-frame", "bolt", "", "LG-H24100x4;W-24x4", "torque wrench M24", "-Z (heads on spar side)", "S13", "", "Fork flange.")
st("S15", "skeleton", R0, "thigh-frame", "engage", "", "", "joint restraints", "-X and +X", "S14", "", "Flange braces (stowed again at A00).")
st("S16", "skeleton", R0, "knee-joint", "bolt", "LG-155x2", "H-24070x4;W-24x4", "torque wrench M24", "-X and +X", "S11", "", "Extension stops on the fork cheek fronts; they meet the shin boss at full extension.")
# ---- hip-end fittings (roll 0 except H08)
st("H01", "hip end", R0, "thigh-frame", "bolt", "LG-125x2", "H-24070x4;W-24x4", "torque wrench M24", "-X and +X (split bolts)", "S13", "", "Neck collar halves over the key flat; one tongue each side. Identical halves, the second turned 180 deg.")
st("H02", "hip end", R0, "thigh-frame", "bolt", "LG-240-Lx1", "LG-H24100x2;W-24x2", "torque wrench M24", "-X", "S13", "", "Outer-front lug carrier on its keyed saddle.")
st("H03", "hip end", R0, "thigh-frame", "bolt", "LG-242-Lx1", "LG-H24100x2;W-24x2", "torque wrench M24", "+X", "S13", "", "Inner-front lug carrier.")
st("K03", "hip end", R0, "knee-drive", "bolt", "LG-345-Ax1", "H-24070x4;W-24x4", "torque wrench M24", "-Y (up from the floor)", "S14", "", "Knee cylinders' upper bracket outer, on the spar lower load box. From the floor under the beam, before the turnover: rear up, its ears hide two of its four bolts.")
st("K04", "hip end", R0, "knee-drive", "bolt", "LG-345-Bx1", "H-24070x4;W-24x4", "torque wrench M24", "-Y (up from the floor)", "S14", "", "Upper bracket inner, the same way.")
st("H04", "hip end", R0, "services", "bolt", "LG-250-Lx1", "H-24070x4;W-24x4", "torque wrench M24", "+Y (front up)", "S13", "", "Service block on the spar's service arm in front of the neck, ports +Y, clear of LG-242's cylinder (model brief 3). Its five pipes are part of it and end on the spar's inner side. From both walkways at LOW: the block hides each side's two bolts from the other.")
st("H05", "hip end", R0, "services", "connect", "LG-255x1;LG-256x2", "H-12030x4;W-12x4", "torque wrench M12", "+Y (U-loop lowered behind the block's pipes)", "H04", "", "Both clips first. Then the U-loop: in along -Y above its place, down 0.33 m behind the block's pipes, back 25 mm into the block and clips; free end parked in the upper clip. The hip manual couples it at the gantry (HL-17).")
# ---- turnover guidance: roll state is an access condition, not a prerequisite
st("T01", "turnover", "leg rig", "rig", "engage", "", "", "hip clamp wheel, leg clamp handle, lift chain, roll ring, walkway levers", "-", "S03;S04;S12;S15;K03;K04;foot:T05", "", "Guidance, roll cycle out: headstock grip (lined cup on the ball band), clamps RELEASE (pins out, noses in, struts fold along the beam), LIFT 1.25 m, ROLL to 180 (rear up), galleries HIGH. Needs the foot rig gone, the tailstock on the pallet and every brace on, ankle braces included: the bare leg hangs between the heads.")
st("H08", "hip end", R180, "thigh-frame", "bolt", "LG-244-Lx1", "LG-H24100x2;W-24x2", "torque wrench M24", "-Y (rear up)", "S13", "", "Inner-rear lug carrier.")
# ---- thruster cradle (roll 180)
st("C01", "cradle", R180, "thruster-cradle", "crane", "LG-440x1;LG-442x1", "H-12040x4;W-12x4", "service crane (ridden)", "-Y (from behind, lowered)", "S04", "", "Cradle onto the shin rear pads before the knee cylinders, whose lower ends would block it. Gravity holds it at roll 180. The heat shield LG-442 comes on it, already bolted." + SEAT)
st("C02", "cradle", R180, "thruster-cradle", "bolt", "", "H-36140x4;W-36x4", "torque wrench M36", "-Y", "C01", "", "Cradle to shin, one bolt a foot; the feet cover the shin's other four holes.")
st("V01", "services", R180, "services", "bolt", "LG-500x1", "H-12040x4;W-12x4", "torque wrench M12", "-Y", "S14", "", "Knee manifold in the rear channel, carried up in the first of the two walkway rides that bolt the cradle. Its own body hides each side's two bolts from the other, and the channel hides all four from LOW, so each side's go in from its own walkway at HIGH.")
st("A21", "armour", R180, "calf-armor", "bolt", "LG-480x2", "H-24090x4;W-24x4", "torque wrench M24", "+Y (from under, rear up)", "S04", "", "Both shin front stays, from the floor under the leg, with the leg rear up.")
# ---- knee drive (roll 180)
st("K01", "knee cylinders", R180, "knee-drive", "bolt", "LG-346-Ax1", "H-24070x4;W-24x4", "torque wrench M24", "-X and -Y (45 deg)", "C01", "", "Lower bracket outer, in the walkway ride that bolts the cradle: carried up in both hands and fitted first. Brought in at 45 deg from behind and outside: straight from the side the knee fork stops it. Its bolts go in from -X.")
st("K05", "knee cylinders", R180, "knee-drive", "place", "LG-340x1", "", "two-hand carry", "-Y", "B07;K01;K03;S12", "", "Either ready cylinder, locked at neutral; it drops straight into both open clevises. Gravity holds it at roll 180. Carried up from its bench, like the hip cylinders.")
st("K06", "knee cylinders", R180, "knee-drive", "pin", "", "LG-P95280x1;LG-K95x1;H-12030x1;W-12x1", "pin driver", "-X outboard", "K05", "", "Lower eye pin and keeper.")
st("K07", "knee cylinders", R180, "knee-drive", "pin", "", "LG-P95280x1;LG-K95x1;H-12030x1;W-12x1", "pin driver", "-X outboard", "K05", "", "Upper eye pin and keeper.")
st("C04", "cradle", R180, "services", "bolt", "LG-505x1", "H-12040x4;W-12x4", "torque wrench M12", "+Z (from the open rear knee)", "C02", "", "Feed manifold on the cradle crown, in a second pair of walkway rides after the outer cylinder. As with V01, two bolts show from each side, only at HIGH.")
st("K02", "knee cylinders", R180, "knee-drive", "bolt", "LG-346-Bx1", "H-24070x4;W-24x4", "torque wrench M24", "+X and -Y (45 deg)", "C01", "", "Lower bracket inner, the same way from the inner side, in the ride that bolts the feed manifold's inner side. Its bolts go in from +X.")
st("K08", "knee cylinders", R180, "knee-drive", "place", "LG-340x1", "", "two-hand carry", "-Y", "B07;K02;K04;S12", "", "The other cylinder, the same way, into the inner clevises. Carried up from its bench, like the hip cylinders.")
st("K09", "knee cylinders", R180, "knee-drive", "pin", "", "LG-P95280x1;LG-K95x1;H-12030x1;W-12x1", "pin driver", "+X inboard", "K08", "", "Lower eye pin and keeper.")
st("K10", "knee cylinders", R180, "knee-drive", "pin", "", "LG-P95280x1;LG-K95x1;H-12030x1;W-12x1", "pin driver", "+X inboard", "K08", "thigh_frame", "Upper eye pin and keeper.")
# ---- services (roll 180; runs pass round the inner side)
PROV = " It joins the service block's own pipe on the spar's inner side, because the block itself is out of reach at roll 180 (model brief 6a)."
st("V02", "services", R180, "services", "connect", "LG-501-Lx1", "", "spanner", "+X then -Y (round the inner side)", "V01;H04", "", "Rigid hydraulic pair: service block to manifold, from the inner walkway at LOW; its nuts at the manifold wait for V04's ride." + PROV)
st("V03", "services", R180, "services", "connect", "LG-502-Ax1", "", "spanner", "-Y", "V01;K05", "", "Outer hose pair, carried up in the feed manifold's ride: its union nuts onto the knee manifold, only at HIGH. The cylinder hides its other ends from every walkway: V07.")
st("V05", "services", R180, "services", "connect", "LG-503-Lx1", "", "spanner", "-Y", "H04", "", "Rigid propellant pair: service block (new propellant dry-break) to the knee." + PROV)
st("V06", "services", R180, "services", "connect", "LG-510x1", "", "hand", "-Y", "H04;V03;V05", "", "Thigh harness: service block to the knee, its collar turned." + PROV)
st("V04", "services", R180, "services", "connect", "LG-502-Bx1", "", "spanner", "-Y", "V01;K08;V06", "", "Inner hose pair, on a walkway ride of its own: V02's two union nuts first, then these, only at HIGH. Its other ends: V07.")
st("V08", "services", R180, "services", "bolt", "LG-520-Ax1;LG-520-Bx1;LG-520-Cx1", "H-12030x6;W-12x6", "torque wrench M12", "-Y and +X", "V02;V05;V06", "", "Three clamp blocks over the five runs: two on the spar's inner side, one at the rear.")
st("V10", "services", R180, "services", "connect", "LG-504x1", "", "spanner", "-Y", "V05;C04", "", "Crossover feed loop across the open rear knee to the feed manifold.")
st("V12", "services", R180, "services", "connect", "LG-511x1", "", "hand", "-Y", "V06;V11", "", "Crossover harness across the open rear knee. Then unstrap the shin harness's hank: its crossover branch into the feed manifold's turret; the upper igniter branch waits beside it, clear of the engine.")
st("V09", "services", R180, "services", "bolt", "LG-230x1", "LG-H12230x6;W-12x6", "torque wrench M12", "-Y", "V08;V10;V12", "thigh_services", "Cable guard over the channel, shortened to Z 6.10-7.12 to clear LG-244's cylinder. After the crossovers: before them, it hides their upper joints. Check that it leaves V07's hose ends and leads in view from the floor.")
st("V14", "services", R180, "services", "connect", "LG-506-Bx1", "", "spanner", "-Z (fed down behind the shin)", "C04", "", "Lower feed hoses, fitted before either engine: fed down between shin and cradle, joined to the feed manifold, the free coupling block parked just below the lower seat.")
# ---- engines (roll 180)
st("E01", "engines", R180, "thruster-cradle", "place", "LG-450x1", "", "two-hand carry", "-Y (lowered into seat)", "B13;C04;K05;K08;V10;V12;V14", "", "Either ready unit into the upper seat, once both cylinder bodies are in. Carried up from its bench with its retaining ring already on. Gravity holds it at roll 180.")
st("E02", "engines", R180, "thruster-cradle", "bolt", "", "LG-H24100x6;W-24x6", "torque wrench M24", "-Y", "E01", "", "Six bolts through the ring that came on the engine. The heads stand on tall bosses, above the cradle's side columns, so all six are in sight from the walkways. The rear collar band leaves each bolt 0.48 m of straight travel.")
st("E03", "engines", R180, "services", "connect", "LG-506-Ax1", "", "spanner", "+X or -X (fed in from the side)", "E02;V12", "", "Upper feed hoses to the valve block, whose ports face the knee: in from either side under the feed manifold, 0.13 m rearward, then 29 mm down onto the ports. One guided motion for the player; plug the upper igniter branch.")
st("E04", "engines", R180, "thruster-cradle", "place", "LG-450x1", "", "two-hand carry", "-Y (lowered into seat)", "B13;C04;V10;V12;V14", "", "The other unit into the lower seat, turned 180° so its ports face the foot. Carried up from its bench with its retaining ring already on. Gravity holds it at roll 180.")
st("E05", "engines", R180, "thruster-cradle", "bolt", "", "LG-H24100x6;W-24x6", "torque wrench M24", "-Y", "E04", "", "Six bolts through the ring that came on the engine. The heads stand on tall bosses, above the cradle's side columns, so all six are in sight from the walkways. The rear collar band leaves each bolt 0.48 m of straight travel.")
st("E06", "engines", R180, "services", "connect", "", "", "hand", "+Z (pushed up from below)", "E05;V11;V14", "", "Push the parked coupling block up onto the lower engine's ports, which face the foot and can't be seen; its grip stands 0.10 m out, in sight. Then plug the lower igniter branch into the block.")
st("C05", "engines", R180, "thruster-cradle", "bolt", "LG-444x2", "H-24090x4;W-24x4", "torque wrench M24", "-Y", "C02;E02;E05", "calf_internal", "Both shroud hanger rails, two bolts each. After the engines: before them, the rails hide the lower engine's ring bolts.")
# ---- armour, first rear visit (roll 180)
st("A01", "armour", R180, "thigh-armor", "bolt", "LG-270-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "-Y", "V09;K03", "", "Outer rear stay beside the channel." + PEND_REAR)
st("A02", "armour", R180, "thigh-armor", "bolt", "LG-271-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "-Y", "V09;K04", "", "Inner rear stay." + PEND_REAR)
st("T02", "turnover", "leg rig", "rig", "engage", "", "", "walkway levers, roll ring, lift chain, leg clamp handle", "-", "", "", "Guidance, roll cycle back: galleries LOW, ROLL to 0 (front up), LOWER, clamps GRAB (struts unfold, noses through the outer windows), so the sides and front are at working height.")
st("V07", "services", R0, "services", "connect", "", "", "hand", "+Y (from under, front up)", "V03;V04;V06;K05;K08", "", "Both hose pairs' ends onto the cylinders' valve blocks and both sensor leads into the cylinders, from the floor under the knee: rear up, the cylinders themselves hide them from both walkways.")
st("A00", "armour", R0, "rig", "engage", "", "", "joint restraints", "-X and +X", "K06;K07;K09;K10;S14", "", "Take the ankle, knee and flange braces right off the leg: even stowed they stand in the armour's space. The pinned cylinders' neutral locks hold the knee, the bolts hold the flange and the foot's actuators hold the ankle. Undoing a knee pin needs the knee braces back first.")
# ---- sides and front (roll 0, lowered)
CYL_SVC = "V03;V04;V07"
st("A03", "armour", R0, "thigh-armor", "bolt", "LG-265-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "-X", "K07", "", "Outer cheek stay, after the outer upper pin it would shadow.")
st("A04", "armour", R0, "thigh-armor", "bolt", "LG-266-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "+X", "K10", "", "Inner cheek stay.")
st("A05", "armour", R0, "thigh-armor", "crane", "LG-210-Lx1", "", "service crane (ridden)", "-X, travels +X", "A03;A00;" + CYL_SVC, "", "Outer cheek. Heads gripping, clamps RELEASE first: the deployed fork strut sits in this plate's pull zone (holder H4). Tabs into the stay sockets carry it." + SEAT + " Covers the outer cylinder head, hoses and sensor plug." + PEND_NOSE)
st("A06", "armour", R0, "thigh-armor", "bolt", "", "S-36140x4;W-36x4;S-24090x4;W-24x4", "torque wrench M36 and M24", "-X", "A05", "", "Four captive M36, then the four captive field screws. Then clamps GRAB: the fork nose re-seats through the plate's window." + PEND_NOSE)
st("A07", "armour", R0, "thigh-armor", "crane", "LG-215-Lx1", "", "service crane (ridden)", "+X, travels -X", "A04;A00;V01;V02;V05;V06;H05;" + CYL_SVC, "", "Inner cheek, after the runs that pass round the inner side and the knee manifold, whose inner bolts it hides. The other leg is not yet beside it." + SEAT)
st("A08", "armour", R0, "thigh-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "+X", "A07", "", "Four captive M36.")
st("A09", "armour", R0, "knee-armor", "bolt", "LG-330x1", "H-12040x4;W-12x4", "torque wrench M12", "-X", "S11", "", "Outer bearing cover over the axle cap.")
st("A10", "armour", R0, "knee-armor", "bolt", "LG-330x1", "H-12040x4;W-12x4", "torque wrench M12", "+X", "S10", "", "Inner bearing cover.")
st("A11", "armour", R0, "knee-armor", "bolt", "LG-320-Lx1", "S-24090x2;W-24x2", "torque wrench M24", "-X", "A09;A00", "", "Outer knee guard round the recessed cover.")
st("A12", "armour", R0, "knee-armor", "bolt", "LG-325-Lx1", "S-24090x2;W-24x2", "torque wrench M24", "+X", "A10;A00", "knee_guards", "Inner knee guard.")
st("A13", "armour", R0, "calf-armor", "bolt", "LG-482-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "-X", "S04;K01", "", "Outer calf shell stay.")
st("A14", "armour", R0, "calf-armor", "bolt", "LG-483-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "+X", "S04;K02", "", "Inner calf shell stay.")
st("A15", "armour", R0, "calf-armor", "crane", "LG-410-Lx1", "", "service crane (ridden)", "-X, travels +X", "A13;K06;E03;E06;V13", "", "Outer calf shell, after engines, lower pins and shin clamps. Heads gripping, clamps RELEASE first (holder H4)." + SEAT)
st("A16", "armour", R0, "calf-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "-X", "A15", "", "Four captive M36. Then clamps GRAB: the shin nose re-seats through the shell's window.")
st("A17", "armour", R0, "calf-armor", "crane", "LG-415-Lx1", "", "service crane (ridden)", "+X, travels -X", "A14;K09;E03;E06;V13", "", "Inner calf shell." + SEAT)
st("A18", "armour", R0, "calf-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "+X", "A17", "", "Four captive M36.")
st("A19", "armour", R0, "calf-armor", "pin", "LG-460-Ax1", "LG-461x1;H-12030x1;W-12x1", "pin driver", "-X", "A16", "", "Outer hatch on its hinge pin; latch closed.")
st("A20", "armour", R0, "calf-armor", "pin", "LG-460-Bx1", "LG-461x1;H-12030x1;W-12x1", "pin driver", "+X", "A18", "", "Inner hatch.")
st("A22", "armour", R0, "calf-armor", "crane", "LG-400x1", "", "service crane (ridden)", "+Y, travels -Y", "A21;A16;A18", "", "Front shin plate wraps over the shell front returns; gravity holds it at roll 0." + SEAT)
st("A23", "armour", R0, "calf-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "+Y", "A22", "", "Four captive M36.")
st("A24", "armour", R0, "knee-armor", "bolt", "LG-310x1", "H-24090x4;W-24x4", "torque wrench M24", "+Y", "S01", "shin_frame", "Kneecap bracket on the upper shin front.")
st("A25", "armour", R0, "knee-armor", "bolt", "LG-300x1", "S-24090x4;W-24x4", "torque wrench M24", "+Y", "A24;S16", "", "Kneecap shield over the extension stops, clear of the joint behind it.")
st("T03", "turnover", "leg rig", "rig", "engage", "", "", "hip clamp wheel, leg clamp handle, lift chain, roll ring, walkway levers", "-", "", "", "Guidance, roll cycle out: heads gripping, clamps RELEASE, LIFT, ROLL to 180, galleries HIGH for the rear closures.")
# ---- rear closures (roll 180)
st("A26", "armour", R180, "calf-armor", "crane", "LG-420x1", "", "service crane (ridden)", "-Y, travels +Y (lowered)", "C05;A16;A18;E02;E05;E03;E06", "", "Shroud onto the hanger rails, over the shell rear returns; gravity holds it at roll 180." + SEAT)
st("A27", "armour", R180, "calf-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "-Y", "A26", "", "Four captive M36.")
st("A28", "armour", R180, "calf-armor", "bolt", "LG-430x1", "S-24090x4;W-24x4", "torque wrench M24", "-Y", "A27;C01", "", "Bridge panel between the nozzle openings.")
st("A29", "armour", R180, "calf-armor", "bolt", "LG-470x2", "H-24070x4;W-24x4", "torque wrench M24", "-Y", "A27", "calf_armour_shell", "Both grab rails.")
st("A30", "armour", R180, "thigh-armor", "crane", "LG-220-Lx1", "", "service crane (ridden)", "-Y, travels +Y", "A01;A06;K07;V09;" + CYL_SVC, "", "Outer rear cover closes over the outer cheek return." + SEAT + PEND_REAR)
st("A31", "armour", R180, "thigh-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "-Y", "A30", "", "Four captive M36." + PEND_REAR)
st("A32", "armour", R180, "thigh-armor", "crane", "LG-225-Lx1", "", "service crane (ridden)", "-Y, travels +Y", "A02;A08;K10;V09;H08;" + CYL_SVC, "", "Inner rear cover." + SEAT + PEND_REAR)
st("A33", "armour", R180, "thigh-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "-Y", "A32", "", "Four captive M36. The centre channel stays open for the hip's rear pin." + PEND_REAR)
st("T04", "turnover", "leg rig", "rig", "engage", "", "", "walkway levers, roll ring, lift chain, leg clamp handle", "-", "", "", "Guidance, roll cycle back: galleries LOW, ROLL to 0, LOWER, clamps GRAB.")
# ---- dock: leg-rig motions, then the hip manual's pages (HL-01..HL-17), then LG-200
DOCK_READY = "A06;A08;A11;A12;A19;A20;A23;A25;A28;A29;A31;A33;H01;H02;H03;H05;H08;S06;S16;V03;V04;V07;V09;V12;E03;E06"
st("D01", "dock", "leg rig", "rig", "engage", "", "", "headstock and tailstock (drag)", "-", DOCK_READY, "", "Heads park: the headstock cup opens and its cross-track runs out; tailstock AWAY: the fork's dogs turn the lug pins to free the twist locks and the arm slides withdraw 0.6 m with pallet #1, holding it at the lowered axis until foot T06 (after D02; after the right leg's D01, pallet #2 stays there). Leg milestone dock_ready: everything but LG-200 and its screws. Interlock, not a step: roll 0, lowered, clamps engaged.")
st("D02", "dock", "leg rig", "rig", "engage", "", "", "transfer table lever", "-", "D01", "", "Table to the left-hip lane. Needs the heads parked and the clamps engaged.")
st("D03", "dock", "leg rig", "rig", "engage", "", "", "bogie box", "-", "D02", "", "Bogie box TRAVEL to the bay stop (lower gantry open). Needs the strongback-side gallery (the leg's outer side) at STOW. The hip manual takes over at HL-01 to HL-18: the bay tower's RISE takes the trunnion, tilts and raises the leg; then ring, cage, cylinders, pins, catches, hoses, U-loop and release gate.")
st("H06", "dock", GANTRY, "thigh-armor", "bolt", "LG-260-Ax1", "H-24090x4;W-24x4", "torque wrench M24", "+Y", "H02;hip:HL-06", "", "Outer front outrigger, at the gantry after the front hip pins: the outer pin needs 218 mm to come out and would meet this bracket at 205." + PEND_FRONT)
st("H07", "dock", GANTRY, "thigh-armor", "bolt", "LG-260-Bx1", "H-24090x4;W-24x4", "torque wrench M24", "+Y", "H03;hip:HL-10", "thigh_armour_brackets", "Mirrored front outrigger, kept with H06." + PEND_FRONT)
st("D04", "dock", GANTRY, "thigh-armor", "crane", "LG-200x1", "", "service crane (ridden)", "+Y, travels -Y", "hip:HL-07;hip:HL-08;hip:HL-11;hip:HL-12;hip:HL-17;hip:HL-18;H06;H07;A06;A08", "", "Thigh front plate last: it covers the front hip pins and the service block. Lowered between the hip front (Y+0.90) and the deck edge (Y+1.40) past the PV-502 brackets; tabs carry it." + SEAT + " Follows the front cylinders' catch stows and hose couplings (HL-07/08/11/12), the hip's U-loop coupling (HL-17) and release gate (HL-18), all of which it covers." + PEND_FRONT)
st("D05", "dock", GANTRY, "thigh-armor", "bolt", "", "S-36140x4;W-36x4;S-24090x4;W-24x4", "torque wrench M36 and M24", "+Y", "D04", "thigh_armour_shell", "Four captive M36 and four rib ties; the lower pair is about 0.8 m below deck level. The hip's front guards (HG-03) follow.")


def fmt(s):
    return s.replace("x", "\u00d7") if s else s

def fix(field):
    # "LG-341x1;LG-347x1" -> part×qty; careful only replace the qty separator
    out = []
    for item in [x for x in field.split(";") if x.strip()]:
        item = item.strip().replace(" x", "x")
        pid, q = item.rsplit("x", 1)
        out.append(f"{pid}\u00d7{int(q)}")
    return ";".join(out)

def main():
    with open(OUT / "leg-components-detailed.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["part_id", "name", "subassembly", "category", "qty_per_leg", "handed", "finish", "visibility", "status", "source"])
        for r in ROWS:
            w.writerow(r)
    with open(OUT / "build-steps.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step_id", "stage", "station", "subassembly", "action", "parts", "hardware", "tool", "access_dir", "prereq_steps", "merge_after", "notes"])
        for s in S:
            s = list(s)
            s[5] = fix(s[5]); s[6] = fix(s[6])
            w.writerow(s)
    print(len(ROWS), "rows;", len(S), "steps")

if __name__ == "__main__":
    main()
