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
    ("LG-340", "Knee hydraulic cylinder (prepared assembly of LG-341 to LG-344 and LG-347 to LG-354; not a separate object)", "knee-cylinder", "assembly", 2, "no", "gunmetal with polished rod", "gap", M1, KN + "#knee"),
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
    ("LG-P95400", "Knee cylinder eye pin 95x400", "knee-drive", "joint", 4, "no", "steel", "gap", P, KN + "#model-settled-working-values--2026-11-01"),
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
    ("H-36140", "M36x140 bolt (cradle to shin)", "thruster-cradle", "hardware", 8, "no", "steel", "hidden", P, SC + "#shin-and-calf-structure"),
    ("W-36", "M36 washer (cradle to shin)", "thruster-cradle", "hardware", 8, "no", "steel", "hidden", P, SC + "#shin-and-calf-structure"),
    ("LG-441", "Engine retaining ring", "thruster-cradle", "structure", 2, "no", "gunmetal", "hidden", P, SC + "#calf-thrusters"),
    ("H-24070", "M24x70 bolt (engine retaining rings)", "thruster-cradle", "hardware", 12, "no", "steel", "hidden", P, SC + "#calf-thrusters"),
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
    ("LG-453", "Nozzle V-band clamp", "thruster-unit", "thruster", 2, "no", "steel", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-454", "Propellant valve and igniter block", "thruster-unit", "thruster", 2, "no", "gunmetal", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("LG-455", "Nozzle collar band", "thruster-unit", "thruster", 4, "no", "steel", "exposed", P, "../../models/leg-lg01/MODELING_NOTES.md#shin-and-calf"),
    ("H-12040", "M12x40 bolt (V-band clamps)", "thruster-unit", "hardware", 4, "no", "steel", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("W-12", "M12 washer (V-band clamps)", "thruster-unit", "hardware", 4, "no", "steel", "gap", P, BD + "#bench-builds-and-rig-builds"),
    ("H-12040", "M12x40 bolt (valve and igniter blocks)", "thruster-unit", "hardware", 8, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("W-12", "M12 washer (valve and igniter blocks)", "thruster-unit", "hardware", 8, "no", "steel", "hidden", P, BD + "#bench-builds-and-rig-builds"),
    ("H-12030", "M12x30 bolt (collar bands)", "thruster-unit", "hardware", 4, "no", "steel", "exposed", P, BD + "#bench-builds-and-rig-builds"),
    ("W-12", "M12 washer (collar bands)", "thruster-unit", "hardware", 4, "no", "steel", "exposed", P, BD + "#bench-builds-and-rig-builds"),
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
    ("LG-502", "Knee cylinder hose pair with fittings", "services", "service", 2, "no", "black rubber", "gap", P, KN + "#knee-refinement"),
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
    ("LG-520", "Six-way run clamp block", "services", "service", 3, "no", "gunmetal", "gap", P, "../../models/leg-lg01/MODELING_NOTES.md#thigh"),
    ("H-12030", "M12x30 bolt (six-way clamp blocks)", "services", "hardware", 6, "no", "steel", "gap", P, "../../models/leg-lg01/MODELING_NOTES.md#thigh"),
    ("W-12", "M12 washer (six-way clamp blocks)", "services", "hardware", 6, "no", "steel", "gap", P, "../../models/leg-lg01/MODELING_NOTES.md#thigh"),
    ("LG-521", "Two-way run clamp", "services", "service", 4, "no", "gunmetal", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("H-12030", "M12x30 bolt (two-way clamps)", "services", "hardware", 4, "no", "steel", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("W-12", "M12 washer (two-way clamps)", "services", "hardware", 4, "no", "steel", "hidden", P, SC + "#shin-and-calf-refinement"),
    ("LG-230", "Rear service channel cable guard", "services", "service", 1, "no", "gunmetal", "gap", M1 + "; position provisional pending spar run", TH + "#thigh"),
    ("H-12040", "M12x40 bolt (cable guard)", "services", "hardware", 6, "no", "steel", "gap", P, TH + "#thigh"),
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
JIG = "cylinder jig (two stations)"
TSTAND = "thruster stand (two stations, stand hoist)"
GANTRY = "gantry, deck 8.4"
SEAT = " Seat holds the landed load: release the hook, then fasten."
S = []
def st(*a):
    S.append(a)

# ---- bench batch: both knee cylinders on the cylinder jig (B01..B08)
st("B01", "bench", JIG, "knee-cylinder", "place", "LG-341x2", "", "two-hand carry", "-Z (into V-cradles)", "", "", "Batch page, both knee cylinders. Lay a barrel in each V-cradle, base eye to the headstock; cradle clamps close on the barrel.")
st("B02", "bench", JIG, "knee-cylinder", "place", "LG-347x2", "LG-348x2", "circlip pliers", "+X (eye axis)", "B01", "", "Press a base-eye bearing into each barrel eye and ring it; the cradle holds the barrel, not the eye.")
st("B03", "bench", JIG, "knee-cylinder", "place", "LG-343x2;LG-351x2;LG-342x2", "", "jig gland spanner", "axial (rod end)", "B01", "", "One sub-operation per barrel: rod and piston along the jig axis onto the tailstock rest, wiper into the gland, gland nut seated with the jig spanner.")
st("B04", "bench", JIG, "knee-cylinder", "place", "LG-344x2;LG-347x2", "LG-348x2", "circlip pliers", "axial (rod end)", "B03", "", "Thread each rod eye on, clocked parallel to its base eye; press and ring its bearing.")
st("B05", "bench", JIG, "knee-cylinder", "bolt", "LG-350x2", "H-12030x4;W-12x4", "torque wrench M12", "radial", "B04", "knee_cylinder_rod", "Lock collar on each rod eye thread.")
st("B06", "bench", JIG, "knee-cylinder", "bolt", "LG-349x2", "H-12040x8;W-12x8", "torque wrench M12", "above", "B01", "", "Load-holding valve block on each barrel head.")
st("B07", "bench", JIG, "knee-cylinder", "bolt", "LG-352x2;LG-353x2;LG-354x2", "H-12030x4;W-12x4;H-12040x4;W-12x4", "jig neutral wheel, torque wrench M12", "side (jig front)", "B02;B05;B06", "knee_cylinder_barrel", "Position sensor, then the index rail. The headstock wheel sets both to neutral span (set by knee-cylinder model run 02b; one control); drop each captive index pin. Batch milestone: both cylinders ready (LG-340).")
st("B08", "bench", JIG, "knee-cylinder", "bench", "", "", "jig clamp control", "-", "B07", "", "Open the cradle clamps. The jig is the staging rack until the jib collects each cylinder.")
# ---- bench batch: both thruster units on the thruster stand (B09..B14)
st("B09", "bench", TSTAND, "thruster-unit", "bench", "LG-451x2", "", "stand hoist", "-Z (onto stations)", "", "", "Batch page, both thruster units. The stand hoist lifts each engine body from its store beside the stand onto a station, injector head down. No ridden trip.")
st("B10", "bench", TSTAND, "thruster-unit", "place", "LG-452x2", "", "stand hoist", "-Z (onto flange)", "B09", "", "Bell nozzle onto each chamber flange; the spigot locates it.")
st("B11", "bench", TSTAND, "thruster-unit", "bolt", "LG-453x2", "H-12040x4;W-12x4", "torque wrench M12", "radial", "B10", "", "V-band clamp round each joint, two T-bolts.")
st("B12", "bench", TSTAND, "thruster-unit", "bolt", "LG-454x2", "H-12040x8;W-12x8", "torque wrench M12", "radial (head side)", "B09", "", "Propellant valve and igniter block on each injector head.")
st("B13", "bench", TSTAND, "thruster-unit", "bolt", "LG-455x4", "H-12030x4;W-12x4", "torque wrench M12", "radial", "B11;B12", "thruster_unit", "Two collar bands on each bell. Batch milestone: both units ready (LG-450).")
st("B14", "bench", TSTAND, "thruster-unit", "bench", "", "", "stand clamp control", "-", "B13", "", "Release the station clamps for crane pickup.")

# ---- skeleton (roll 0). The foot manual owns its transfer: foot T01-T04 seat the
# complete foot at the leg rig's foot station on the sole support and pallet #1.
st("S01", "skeleton", R0, "shin-frame", "crane", "LG-100-Lx1", "", "service crane", "-Z (axial onto key)", "foot:T04", "", "Shin onto the adapter key and the holder's outer shin nose: the pad lug's rear edge drops onto the nose's open-front lower lip and the captive shot pin snaps into its bore. Right leg (S01-R): the empty holder came home released, so NEXT LEG switches to the right strongback and GRAB deploys its noses before this trip." + SEAT)
st("S02", "skeleton", R0, "shin-frame", "bolt", "", "H-36090x4;W-36x4", "torque wrench M36", "-Z (heads from knee side)", "S01", "", "Ankle flange, four M36 in the 80 x 120 socket corridors. Leg-owned (coordinator rule); the foot rig's sole support and pallet #1 hold the foot until these are in.")
st("S03", "skeleton", R0, "shin-frame", "engage", "", "", "tailstock (drag)", "-Z (from the sole end)", "S02", "", "Tailstock IN: the spindle carriage lowers to the axis and the arm slides advance 0.85 m along the lane; the fork arms (|x| 0.95-1.15, beside the foot rig's sole support) take pallet #1's lug pins in their tip slots and the latches snap. Then the foot manual's T05 draws the sole support's back bolts and withdraws it, leaving the pallet on the tailstock. Right leg (S03-R): the same on pallet #2 under the right foot; the foot rig then withdraws as in foot T05.")
st("S04", "skeleton", R0, "shin-frame", "engage", "", "", "joint restraints", "-X and +X", "S02", "", "Ankle braces, outboard then inboard.")
st("S05", "skeleton", R0, "shin-frame", "bolt", "LG-513x1", "H-12030x4;W-12x4", "torque wrench M12", "+X (inner face)", "S02", "", "Shin socket at the foot plug datum.")
st("S06", "skeleton", R0, "shin-frame", "connect", "", "", "hand", "+X (inner face)", "S05", "", "Unpark the FA-605-L shin plug (fitted in the foot by the foot manual) and mate it into LG-513. Independent of the knee work.")
st("S07", "skeleton", R0, "knee-joint", "place", "LG-130x2", "", "hand", "-X and +X (axial)", "S04", "", "Both journal bearings into the shin knee boss.")
st("S08", "skeleton", R0, "knee-joint", "place", "LG-135x2", "", "hand", "-X and +X (axial)", "S07", "", "A thrust spacer at each end of the boss.")
st("S09", "skeleton", R0, "thigh-frame", "crane", "LG-110-Lx1", "", "service crane", "-Z (axial over boss)", "S08", "", "Fork cheeks straddle the boss and spacers; the outer fork pad's lug lands on the holder's outer fork nose and its shot pin snaps in." + SEAT)
st("S10", "skeleton", R0, "knee-joint", "place", "LG-140x1", "", "hand (two-hand carry)", "-X outboard, travels +X", "S09", "", "Axle from the outboard aisle (1.20 m clear).")
st("S11", "skeleton", R0, "knee-joint", "bolt", "LG-150x1", "H-12050x2;W-12x2", "torque wrench M12", "-X outboard", "S10", "", "Retaining cap.")
st("S12", "skeleton", R0, "knee-joint", "engage", "", "", "joint restraints", "-X and +X", "S11", "", "Knee braces.")
st("S13", "skeleton", R0, "thigh-frame", "crane", "LG-120-Lx1", "", "service crane", "-Z (axial onto flange)", "S12", "", "Spar onto the fork flange spigot; ball end toward the turnover." + SEAT)
st("S14", "skeleton", R0, "thigh-frame", "bolt", "", "LG-H24100x4;W-24x4", "torque wrench M24", "-Z (heads on spar side)", "S13", "", "Fork flange.")
st("S15", "skeleton", R0, "thigh-frame", "engage", "", "", "joint restraints", "-X and +X", "S14", "", "Flange braces (stowed again at A00).")
st("S16", "skeleton", R0, "knee-joint", "bolt", "LG-155x2", "H-24070x4;W-24x4", "torque wrench M24", "-X and +X", "S11", "", "Extension stops on the fork cheek fronts; they meet the shin boss at full extension.")
# ---- hip-end fittings (roll 0 except H08)
st("H01", "hip end", R0, "thigh-frame", "bolt", "LG-125x2", "H-24070x4;W-24x4", "torque wrench M24", "-X and +X (split bolts)", "S13", "", "Neck collar halves over the key flat; one tongue each side. Identical halves, the second turned 180 deg.")
st("H02", "hip end", R0, "thigh-frame", "bolt", "LG-240-Lx1", "LG-H24100x2;W-24x2", "torque wrench M24", "+Y (front up)", "S13", "", "Outer-front lug carrier on its keyed saddle.")
st("H03", "hip end", R0, "thigh-frame", "bolt", "LG-242-Lx1", "LG-H24100x2;W-24x2", "torque wrench M24", "+Y (front up)", "S13", "", "Inner-front lug carrier.")
st("H04", "hip end", R0, "services", "bolt", "LG-250-Lx1", "H-24070x4;W-24x4", "torque wrench M24", "+Y (front up)", "S13", "", "Service block on the spar front-inner face, ports +Y. Position provisional: the thigh notes record it on LG-242's cartridge axis; the spar run moves it.")
st("H05", "hip end", R0, "services", "connect", "LG-255x1;LG-256x2", "H-12030x4;W-12x4", "torque wrench M12", "+Y and +X", "H04", "", "U-loop: leg end into the block, clipped along the front-inner channel; free end parked in the upper clip. The hip manual couples it at the gantry (HL-17).")
st("H06", "hip end", R0, "thigh-armor", "bolt", "LG-260-Ax1", "H-24090x4;W-24x4", "torque wrench M24", "+Y (front up)", "H02;H03", "", "First front outrigger. Carriers first so the outriggers don't shadow their bolts.")
st("H07", "hip end", R0, "thigh-armor", "bolt", "LG-260-Bx1", "H-24090x4;W-24x4", "torque wrench M24", "+Y (front up)", "H02;H03", "", "Mirrored front outrigger.")
# ---- turnover guidance: roll state is an access condition, not a prerequisite
st("T01", "turnover", "leg rig", "rig", "engage", "", "", "turnover box", "-", "S03;S04;S12;S15;foot:T05", "", "Guidance, roll cycle out: headstock grip (lined cup on the ball band), clamps RELEASE (pins out, noses in, struts fold along the beam), LIFT 1.25 m, ROLL to 180 (rear up), galleries HIGH. Needs the foot rig gone, the tailstock on the pallet and every brace on, ankle braces included: the bare leg hangs between the heads.")
st("H08", "hip end", R180, "thigh-frame", "bolt", "LG-244-Lx1", "LG-H24100x2;W-24x2", "torque wrench M24", "-Y (rear up)", "S13", "", "Inner-rear lug carrier.")
# ---- thruster cradle (roll 180)
st("C01", "cradle", R180, "thruster-cradle", "crane", "LG-440x1", "", "service crane", "-Y (from behind, lowered)", "S04", "", "Cradle onto the shin rear pads before the knee cylinders, whose lower ends would block it. Gravity holds it at roll 180." + SEAT)
st("C02", "cradle", R180, "thruster-cradle", "bolt", "", "H-36140x8;W-36x8", "torque wrench M36", "-Y", "C01", "", "Cradle to shin.")
st("C03", "cradle", R180, "thruster-cradle", "bolt", "LG-442x1", "H-12040x4;W-12x4", "torque wrench M12", "-Y", "C02", "", "Heat shield between the engine seats.")
st("C04", "cradle", R180, "services", "bolt", "LG-505x1", "H-12040x4;W-12x4", "torque wrench M12", "-Y", "C02", "", "Feed manifold on the cradle crown.")
st("C05", "cradle", R180, "thruster-cradle", "bolt", "LG-444x2", "H-24090x4;W-24x4", "torque wrench M24", "-Y", "C02", "", "Both shroud hanger rails, two bolts each.")
# ---- knee drive (roll 180)
st("K01", "knee cylinders", R180, "knee-drive", "bolt", "LG-346-Ax1", "H-24070x4;W-24x4", "torque wrench M24", "-X (lateral)", "C02", "", "Lower bracket outer, approached from the side past the cradle crown.")
st("K02", "knee cylinders", R180, "knee-drive", "bolt", "LG-346-Bx1", "H-24070x4;W-24x4", "torque wrench M24", "+X (lateral)", "C02", "", "Lower bracket inner.")
st("K03", "knee cylinders", R180, "knee-drive", "bolt", "LG-345-Ax1", "H-24070x4;W-24x4", "torque wrench M24", "-Y", "S14", "", "Upper bracket outer, on the spar lower load box.")
st("K04", "knee cylinders", R180, "knee-drive", "bolt", "LG-345-Bx1", "H-24070x4;W-24x4", "torque wrench M24", "-Y", "S14", "", "Upper bracket inner.")
st("K05", "knee cylinders", R180, "knee-drive", "crane", "LG-340x1", "", "rig jib hoist", "-Y (lowered)", "B08;K01;K03;S12", "", "Either ready cylinder, locked at neutral; both eyes drop into the open-top clevis rests. Gravity holds it at roll 180." + SEAT)
st("K06", "knee cylinders", R180, "knee-drive", "pin", "", "LG-P95400x1;LG-K95x1;H-12030x1;W-12x1", "pin driver", "-X outboard", "K05", "", "Lower eye pin and keeper.")
st("K07", "knee cylinders", R180, "knee-drive", "pin", "", "LG-P95400x1;LG-K95x1;H-12030x1;W-12x1", "pin driver", "-X outboard", "K05", "", "Upper eye pin and keeper.")
st("K08", "knee cylinders", R180, "knee-drive", "crane", "LG-340x1", "", "rig jib hoist", "-Y (lowered)", "B08;K02;K04;S12", "", "The other cylinder into the inner clevis rests." + SEAT)
st("K09", "knee cylinders", R180, "knee-drive", "pin", "", "LG-P95400x1;LG-K95x1;H-12030x1;W-12x1", "pin driver", "+X inboard", "K08", "", "Lower eye pin and keeper.")
st("K10", "knee cylinders", R180, "knee-drive", "pin", "", "LG-P95400x1;LG-K95x1;H-12030x1;W-12x1", "pin driver", "+X inboard", "K08", "thigh_frame", "Upper eye pin and keeper.")
# ---- services (roll 180; runs pass round the inner side)
PROV = " Routing provisional until the spar run clears the hip-cylinder corridors."
st("V01", "services", R180, "services", "bolt", "LG-500x1", "H-12040x4;W-12x4", "torque wrench M12", "-Y", "S14", "", "Knee manifold in the rear channel." + PROV)
st("V02", "services", R180, "services", "connect", "LG-501-Lx1", "", "spanner", "+X then -Y (round the inner side)", "V01;H04", "", "Rigid hydraulic pair: service block to manifold." + PROV)
st("V03", "services", R180, "services", "connect", "LG-502x1", "", "spanner", "-Y", "V01;K05", "", "Hose pair: manifold to the outer cylinder's valve block.")
st("V04", "services", R180, "services", "connect", "LG-502x1", "", "spanner", "-Y", "V01;K08", "", "Hose pair: manifold to the inner cylinder's valve block.")
st("V05", "services", R180, "services", "connect", "LG-503-Lx1", "", "spanner", "+X then -Y", "H04", "", "Rigid propellant pair: service block (new propellant dry-break) to the knee." + PROV)
st("V06", "services", R180, "services", "connect", "LG-510x1", "", "hand", "+X then -Y", "H04", "", "Thigh harness: service block to the knee." + PROV)
st("V07", "services", R180, "services", "connect", "", "", "hand", "-Y", "V06;K05;K08", "", "Plug both cylinder sensor leads into the harness branches.")
st("V08", "services", R180, "services", "bolt", "LG-520x3", "H-12030x6;W-12x6", "torque wrench M12", "-Y", "V02;V05;V06", "", "Three six-way clamp blocks over the six runs." + PROV)
st("V09", "services", R180, "services", "bolt", "LG-230x1", "H-12040x6;W-12x6", "torque wrench M12", "-Y", "V08", "thigh_services", "Cable guard over the channel. Position provisional: the thigh notes record it on LG-244's cartridge axis; the spar run moves it.")
st("V10", "services", R180, "services", "connect", "LG-504x1", "", "spanner", "-Y", "V05;C04", "", "Crossover feed loop across the open rear knee to the feed manifold.")
st("V11", "services", R180, "services", "connect", "LG-512x1", "", "hand", "+X then -Y", "S05;C02", "", "Shin harness down the shin side into LG-513; igniter branches parked on the cradle.")
st("V12", "services", R180, "services", "connect", "LG-511x1", "", "hand", "-Y", "V06;V11", "", "Crossover harness across the open rear knee.")
st("V13", "services", R180, "services", "bolt", "LG-521x4", "H-12030x4;W-12x4", "torque wrench M12", "-Y and +X", "V11", "", "Four two-way clamps along the shin harness.")
# ---- engines (roll 180)
st("E01", "engines", R180, "thruster-cradle", "crane", "LG-450x1", "", "service crane", "-Y (lowered into seat)", "B14;C03;C04;K05;K08;V10", "", "Either ready unit into the upper seat, once both cylinder bodies are in." + SEAT)
st("E02", "engines", R180, "thruster-cradle", "bolt", "LG-441x1", "H-24070x6;W-24x6", "torque wrench M24", "-Y", "E01", "", "Retaining ring.")
st("E03", "engines", R180, "services", "connect", "LG-506-Ax1", "", "spanner", "-Y", "E02;V11", "", "Upper feed hoses to the valve block; plug the upper igniter branch.")
st("E04", "engines", R180, "thruster-cradle", "crane", "LG-450x1", "", "service crane", "-Y (lowered into seat)", "B14;C03;C04;V10", "", "The other unit into the lower seat." + SEAT)
st("E05", "engines", R180, "thruster-cradle", "bolt", "LG-441x1", "H-24070x6;W-24x6", "torque wrench M24", "-Y", "E04", "", "Retaining ring.")
st("E06", "engines", R180, "services", "connect", "LG-506-Bx1", "", "spanner", "-Y", "E05;V11", "calf_internal", "Lower feed hoses; plug the lower igniter branch.")
# ---- armour, first rear visit (roll 180)
st("A01", "armour", R180, "thigh-armor", "bolt", "LG-270-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "-Y", "V09", "", "Outer rear stay beside the channel.")
st("A02", "armour", R180, "thigh-armor", "bolt", "LG-271-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "-Y", "V09", "", "Inner rear stay.")
st("T02", "turnover", "leg rig", "rig", "engage", "", "", "turnover box", "-", "", "", "Guidance, roll cycle back: galleries LOW, ROLL to 0 (front up), LOWER, clamps GRAB (struts unfold, noses through the outer windows), so the sides and front are at working height.")
st("A00", "armour", R0, "rig", "engage", "", "", "joint restraints", "-X and +X", "K06;K07;K09;K10;S14", "", "Stow knee and flange braces: the pinned cylinders' neutral locks now hold the knee and the flange is bolted. Undo of any knee pin re-engages the braces first.")
# ---- sides and front (roll 0, lowered)
CYL_SVC = "V03;V04;V07"
st("A03", "armour", R0, "thigh-armor", "bolt", "LG-265-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "-X", "K07", "", "Outer cheek stay, after the outer upper pin it would shadow.")
st("A04", "armour", R0, "thigh-armor", "bolt", "LG-266-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "+X", "K10", "thigh_armour_brackets", "Inner cheek stay.")
st("A05", "armour", R0, "thigh-armor", "crane", "LG-210-Lx1", "", "rig jib hoist", "-X, travels +X", "A03;A00;" + CYL_SVC, "", "Outer cheek. Heads gripping, clamps RELEASE first: the deployed fork strut sits in this plate's pull zone (holder H4). Tabs into the stay sockets carry it." + SEAT + " Covers the outer cylinder head, hoses and sensor plug.")
st("A06", "armour", R0, "thigh-armor", "bolt", "", "S-36140x4;W-36x4;S-24090x4;W-24x4", "torque wrench M36 and M24", "-X", "A05", "", "Four captive M36, then the four captive field screws. Then clamps GRAB: the fork nose re-seats through the plate's window.")
st("A07", "armour", R0, "thigh-armor", "crane", "LG-215-Lx1", "", "rig jib hoist", "+X, travels -X", "A04;A00;V02;V05;V06;H05;" + CYL_SVC, "", "Inner cheek, after the runs that pass round the inner side. The other leg is not yet beside it." + SEAT)
st("A08", "armour", R0, "thigh-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "+X", "A07", "", "Four captive M36.")
st("A09", "armour", R0, "knee-armor", "bolt", "LG-330x1", "H-12040x4;W-12x4", "torque wrench M12", "-X", "S11", "", "Outer bearing cover over the axle cap.")
st("A10", "armour", R0, "knee-armor", "bolt", "LG-330x1", "H-12040x4;W-12x4", "torque wrench M12", "+X", "S10", "", "Inner bearing cover.")
st("A11", "armour", R0, "knee-armor", "bolt", "LG-320-Lx1", "S-24090x2;W-24x2", "torque wrench M24", "-X", "A09;A00", "", "Outer knee guard round the recessed cover.")
st("A12", "armour", R0, "knee-armor", "bolt", "LG-325-Lx1", "S-24090x2;W-24x2", "torque wrench M24", "+X", "A10;A00", "knee_guards", "Inner knee guard.")
st("A13", "armour", R0, "calf-armor", "bolt", "LG-482-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "-X", "S04", "", "Outer calf shell stay.")
st("A14", "armour", R0, "calf-armor", "bolt", "LG-483-Lx1", "H-24090x2;W-24x2", "torque wrench M24", "+X", "S04", "", "Inner calf shell stay.")
st("A15", "armour", R0, "calf-armor", "crane", "LG-410-Lx1", "", "rig jib hoist", "-X, travels +X", "A13;K06;E03;E06;V13", "", "Outer calf shell, after engines, lower pins and shin clamps. Heads gripping, clamps RELEASE first (holder H4)." + SEAT)
st("A16", "armour", R0, "calf-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "-X", "A15", "", "Four captive M36. Then clamps GRAB: the shin nose re-seats through the shell's window.")
st("A17", "armour", R0, "calf-armor", "crane", "LG-415-Lx1", "", "rig jib hoist", "+X, travels -X", "A14;K09;E03;E06;V13", "", "Inner calf shell." + SEAT)
st("A18", "armour", R0, "calf-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "+X", "A17", "", "Four captive M36.")
st("A19", "armour", R0, "calf-armor", "pin", "LG-460-Ax1", "LG-461x1;H-12030x1;W-12x1", "pin driver", "-X", "A16", "", "Outer hatch on its hinge pin; latch closed.")
st("A20", "armour", R0, "calf-armor", "pin", "LG-460-Bx1", "LG-461x1;H-12030x1;W-12x1", "pin driver", "+X", "A18", "", "Inner hatch.")
st("A21", "armour", R0, "calf-armor", "bolt", "LG-480x2", "H-24090x4;W-24x4", "torque wrench M24", "+Y (front up)", "S04", "", "Both shin front stays.")
st("A22", "armour", R0, "calf-armor", "crane", "LG-400x1", "", "rig jib hoist", "+Y, travels -Y", "A21;A16;A18", "", "Front shin plate wraps over the shell front returns; gravity holds it at roll 0." + SEAT)
st("A23", "armour", R0, "calf-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "+Y", "A22", "", "Four captive M36.")
st("A24", "armour", R0, "knee-armor", "bolt", "LG-310x1", "H-24090x4;W-24x4", "torque wrench M24", "+Y", "S01", "shin_frame", "Kneecap bracket on the upper shin front.")
st("A25", "armour", R0, "knee-armor", "bolt", "LG-300x1", "S-24090x4;W-24x4", "torque wrench M24", "+Y", "A24;S16", "", "Kneecap shield over the extension stops, clear of the joint behind it.")
st("T03", "turnover", "leg rig", "rig", "engage", "", "", "turnover box", "-", "", "", "Guidance, roll cycle out: heads gripping, clamps RELEASE, LIFT, ROLL to 180, galleries HIGH for the rear closures.")
# ---- rear closures (roll 180)
st("A26", "armour", R180, "calf-armor", "crane", "LG-420x1", "", "rig jib hoist", "-Y, travels +Y (lowered)", "C05;A16;A18;E02;E05;E03;E06", "", "Shroud onto the hanger rails, over the shell rear returns; gravity holds it at roll 180." + SEAT)
st("A27", "armour", R180, "calf-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "-Y", "A26", "", "Four captive M36.")
st("A28", "armour", R180, "calf-armor", "bolt", "LG-430x1", "S-24090x4;W-24x4", "torque wrench M24", "-Y", "A27;C03", "", "Bridge panel between the nozzle openings.")
st("A29", "armour", R180, "calf-armor", "bolt", "LG-470x2", "H-24070x4;W-24x4", "torque wrench M24", "-Y", "A27", "calf_armour_shell", "Both grab rails.")
st("A30", "armour", R180, "thigh-armor", "crane", "LG-220-Lx1", "", "rig jib hoist", "-Y, travels +Y", "A01;A06;K07;V09;" + CYL_SVC, "", "Outer rear cover closes over the outer cheek return." + SEAT)
st("A31", "armour", R180, "thigh-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "-Y", "A30", "", "Four captive M36.")
st("A32", "armour", R180, "thigh-armor", "crane", "LG-225-Lx1", "", "rig jib hoist", "-Y, travels +Y", "A02;A08;K10;V09;H08;" + CYL_SVC, "", "Inner rear cover." + SEAT)
st("A33", "armour", R180, "thigh-armor", "bolt", "", "S-36140x4;W-36x4", "torque wrench M36", "-Y", "A32", "", "Four captive M36. The centre channel stays open for the hip's rear pin.")
st("T04", "turnover", "leg rig", "rig", "engage", "", "", "turnover box", "-", "", "", "Guidance, roll cycle back: galleries LOW, ROLL to 0, LOWER, clamps GRAB.")
# ---- dock: leg-rig motions, then the hip manual's pages (HL-01..HL-17), then LG-200
DOCK_READY = "A06;A08;A11;A12;A19;A20;A23;A25;A28;A29;A31;A33;H01;H05;H06;H07;H08;S06;S16;V03;V04;V07;V09;V12;E03;E06"
st("D01", "dock", "leg rig", "rig", "engage", "", "", "headstock and tailstock (drag)", "-", DOCK_READY, "", "Heads park: the headstock cup opens and its cross-track runs out; tailstock AWAY: the fork's dogs turn the lug pins to free the twist locks and the arm slides withdraw 0.6 m with pallet #1, holding it at the lowered axis until foot T06 (after D02; after the right leg's D01, pallet #2 stays there). Leg milestone dock_ready: everything but LG-200 and its screws. Interlock, not a step: roll 0, lowered, clamps engaged.")
st("D02", "dock", "leg rig", "rig", "engage", "", "", "transfer table lever", "-", "D01", "", "Table to the left-hip lane. Needs the heads parked and the clamps engaged.")
st("D03", "dock", "leg rig", "rig", "engage", "", "", "bogie box", "-", "D02", "", "Bogie box TRAVEL to the bay stop (lower gantry open). Needs the strongback-side gallery (the leg's outer side) at STOW. The hip manual takes over at HL-01 to HL-18: the bay tower's RISE takes the trunnion, tilts and raises the leg; then ring, cage, cylinders, pins, catches, hoses, U-loop and release gate.")
st("D04", "dock", GANTRY, "thigh-armor", "crane", "LG-200x1", "", "service crane", "+Y, travels -Y", "hip:HL-07;hip:HL-08;hip:HL-11;hip:HL-12;hip:HL-17;hip:HL-18;H06;H07;A06;A08", "", "Thigh front plate last: it covers the front hip pins and the service block. Lowered between the hip front (Y+0.90) and the deck edge (Y+1.40) past the PV-502 brackets; tabs carry it." + SEAT + " Follows the front cylinders' catch stows and hose couplings (HL-07/08/11/12), the hip's U-loop coupling (HL-17) and release gate (HL-18), all of which it covers.")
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
