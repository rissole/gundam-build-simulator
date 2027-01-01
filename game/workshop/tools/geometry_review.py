"""Tier-2 geometry review: snapshot one stage headlessly, then check it.

    python3 game/workshop/tools/geometry_review.py --stage foot [--pages F01 F02 | foot:0]
        [--checks placement,reach,walk,mechanism,structure]

The snapshot (tools/geometry_snapshot.gd, one Godot batch from the runner's
staged save of the stage) holds every collision body, the walkable floor grid,
every seat and control with the game's own reach, sight and placement verdicts,
kit control sweeps and rig_support_chain_test's checks. It is cached by the
fingerprint of the game's inputs. The checks here are arithmetic over it
(standard library only: nothing else in the repo needs numpy, and these sizes
take well under a second).
Exits 1 when a check fails; prints a short summary and writes a JSON report.
Known findings (tests/geometry_review_known.json) only shrink.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regression_support as rs  # noqa: E402

CHECKS = ("placement", "reach", "walk", "mechanism", "structure")
SNAPSHOT_SCRIPT = "tools/geometry_snapshot.gd"
# Inputs the snapshot reads beyond the runtime fingerprint (tools/ and suites are not in it).
EXTRA_INPUTS = ("tools/geometry_snapshot.gd", "tests/rig_support_chain_test.gd", "tests/support_chain_known.json")
KNOWN_PATH = rs.PROJECT / "tests" / "geometry_review_known.json"
CACHE = rs.PROJECT / "verification" / "geometry-snapshots"
KEEP_SNAPSHOTS = 16
# Placement: below this share of judged stand samples accepted, a seat fails;
# below WARN_SHARE it is listed. A green ghost is a promise (solid_handling.gd).
FAIL_SHARE = 0.5
WARN_SHARE = 0.9
MIN_SAMPLES = 6
# Walkability: the steepest stair or ramp (rig design language B6), and how far
# a ramp's end may sit off the floor or deck it meets.
MAX_RAMP_DEG = 41.0
FLUSH = 0.03


# ------------------------------------------------------------------ snapshot
def _hash_files(paths: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in paths:
        digest.update(str(path.relative_to(rs.ROOT)).encode())
        digest.update(path.read_bytes() if path.is_file() else b"-")
    return digest.hexdigest()


def snapshot_key(fixture: str, stage: str, pages: list[str], checks: list[str]) -> str:
    extra = _hash_files([rs.PROJECT / name for name in EXTRA_INPUTS])
    text = json.dumps({"fixture": fixture, "extra": extra, "stage": stage, "pages": pages, "checks": sorted(checks)}, sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()[:20]


def godot(arguments: list[str], log: Path, env: dict[str, str] | None = None, timeout: float = 600) -> int:
    command = [str(rs.ROOT / "play.command"), "--headless", "--fixed-fps", "60", *arguments]
    with log.open("wb") as handle:
        result = subprocess.run(command, cwd=rs.ROOT, stdout=handle, stderr=subprocess.STDOUT, timeout=timeout,
                                env={**os.environ, "GUNDAM_SKIP_REFRESH": "1", rs.LEAN_ENV: "1", **(env or {})})
    return result.returncode


def refresh() -> float:
    """One script-class/changed-import refresh, as the routine runner does first."""
    started = time.monotonic()
    subprocess.run([str(rs.ROOT / "play.command"), "--headless", "--editor", "--import"], cwd=rs.ROOT,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    return time.monotonic() - started


def ensure_fixture(stage: str, keys: dict, logs: Path) -> tuple[Path, float]:
    """The runner's staged save of `stage` (verification/stage-fixtures/<key>),
    made by its own setup job when missing. Shared with run_regressions.py."""
    fixtures = rs.StageFixtures.prepare(rs.PROJECT / "verification" / "stage-fixtures", rs.save_generation(keys), [stage], keys)
    if fixtures.ready(stage):
        return fixtures.folder / (stage + ".json"), 0.0
    started = time.monotonic()
    # Use the same bounded handovers as routine cases on a cold cache.
    for name, _, boundaries in fixtures.jobs():
        job = rs.StageFixtures(fixtures.folder, boundaries)
        log = logs / f"stage-fixture-{stage}-{name}.log"
        code = godot(["--script", rs.FIXTURE_SCRIPT], log, job.environment(), timeout=180)
        if code != 0 or job.missing():
            raise SystemExit(f"GEOMETRY_REVIEW cannot make {boundaries} (exit {code}); see {log}")
    return fixtures.folder / (stage + ".json"), time.monotonic() - started


def take_snapshot(stage: str, pages: list[str], checks: list[str], no_refresh: bool, logs: Path) -> tuple[dict, dict]:
    timing: dict = {}
    started = time.monotonic()
    engine = rs.engine_version()
    hashes = rs.fingerprints()
    fixture_key = rs.fixture_key(hashes, engine)
    timing["fingerprint_s"] = round(time.monotonic() - started, 2)
    CACHE.mkdir(parents=True, exist_ok=True)
    cached = CACHE / f"{stage}-{snapshot_key(fixture_key, stage, pages, checks)}.json"
    if cached.is_file():
        timing["snapshot"] = "cached"
        return json.loads(cached.read_text()), timing
    # One script-class/import refresh per change of the game's inputs (as the
    # routine runner does first), not one per stage reviewed.
    marker = CACHE / ".refreshed"
    if not no_refresh and (not marker.is_file() or marker.read_text() != fixture_key):
        timing["refresh_s"] = round(refresh(), 1)
        hashes = rs.fingerprints()
        fixture_key = rs.fixture_key(hashes, engine)
        marker.write_text(fixture_key)
    cached = CACHE / f"{stage}-{snapshot_key(fixture_key, stage, pages, checks)}.json"
    fixture, made = ensure_fixture(stage, rs.boundary_keys(hashes, engine), logs)
    if made:
        timing["stage_fixture_s"] = round(made, 1)
    out = cached.with_suffix(".partial")
    started = time.monotonic()
    log = logs / f"geometry-snapshot-{stage}.log"
    code = godot(["--script", SNAPSHOT_SCRIPT, "--", f"--geo-fixture={fixture}", f"--geo-stage={stage}", f"--geo-out={out}",
                  f"--geo-pages={'|'.join(pages)}", f"--geo-checks={','.join(checks)}"], log)
    timing["snapshot_s"] = round(time.monotonic() - started, 1)
    text = log.read_text(errors="replace")
    errors = [line for line in text.splitlines() if ("SCRIPT ERROR" in line or "ERROR:" in line) and 'Condition "ret != noErr"' not in line]
    if code != 0 or not out.is_file():
        raise SystemExit(f"GEOMETRY_REVIEW the snapshot failed (exit {code}); see {log}\n" + "\n".join(errors[:8]))
    snapshot = json.loads(out.read_text())
    snapshot["engine_errors"] = errors
    out.unlink()
    cached.write_text(json.dumps(snapshot))
    for old in sorted(CACHE.glob("*-*.json"), key=lambda p: p.stat().st_mtime)[:-KEEP_SNAPSHOTS]:
        old.unlink()
    return snapshot, timing


# ------------------------------------------------------------------ findings
def finding(check: str, level: str, key: str, message: str, **extra) -> dict:
    return {"check": check, "level": level, "key": key, "message": message, **extra}


def seat_target(seat: dict) -> str:
    return seat["sid"] + ("/" + seat["socket"] if seat.get("socket") else "")


def seat_label(seat: dict) -> str:
    title = seat["title"].split(" · ")[-1] if " · " in seat["title"] else seat["title"]
    return f"{seat['page'] or '(no page)'}: {title} ({seat['owner']} {seat_target(seat)})"


def stand_text(stand: list) -> str:
    return "[%.2f, %.2f, %.2f]" % tuple(stand[:3]) if len(stand) >= 3 else "(none)"


# ------------------------------------------------------------------ placement
def check_placement(snap: dict) -> list[dict]:
    """Every hand-carried seat: the share of stand samples (all round the seat,
    in reach and sight, two natural held poses each) the game's click accepts.
    Fails with no accepting stand, with a green ghost the click refuses, or
    with under FAIL_SHARE accepted. A page that raises a walkway is judged from
    up there: with no place on it, it fails, and a sample off it (`off_deck`)
    counts only for a green ghost the click refuses."""
    out = []
    for seat in snap["seats"]:
        placement = seat.get("placement")
        if seat["carry"] != "hands" or placement is None:
            continue
        label = seat_label(seat)
        key = f"placement|{seat['owner']}|{seat_target(seat)}"
        if "skipped" in placement:
            out.append(finding("placement", "info", key, f"{label}: not judged ({placement['skipped']})"))
            continue
        tried = [s for s in placement["samples"] if "skipped" not in s]
        judged = [s for s in tried if not s.get("off_deck")]
        accepted = [s for s in judged if s["accepted"]]
        refused = [s for s in judged if not s["accepted"]]
        share = len(accepted) / len(judged) if judged else 0.0
        stats = {"judged": len(judged), "accepted": len(accepted), "share": round(share, 3),
                 "refused": [{"stand": s["stand"], "arrival": s["arrival"], "refusal": s.get("refusal", ""), "ghost": s.get("ghost", "")} for s in refused]}
        lies = [s for s in tried if not s["accepted"] and s.get("ghost") == "ready"]
        if lies:
            out.append(finding("placement", "fail", key + "|ghost", f"{label}: the ghost shows green but the click refuses from {len(lies)} stand(s), e.g. {stand_text(lies[0]['stand'])}: \"{lies[0].get('refusal', '')}\"", **stats))
        if not judged and placement.get("deck"):
            out.append(finding("placement", "fail", key, f"{label}: nowhere to fit it from on the walkway its page raises", **stats))
        elif not judged:
            # No clear carry pose at any sampled stand is this tool's limit (big
            # parts beside clutter), not the game's refusal: listed, not failed.
            out.append(finding("placement", "warn" if placement.get("candidates", 0) else "info", key,
                               f"{label}: no stand in reach and sight to try" if placement.get("candidates", 0) == 0 else f"{label}: the part has nowhere clear to arrive at any stand", **stats))
        elif not accepted:
            out.append(finding("placement", "fail", key, f"{label}: refused from every stand ({len(judged)}); e.g. \"{refused[0].get('refusal', '')}\"", **stats))
        elif len(judged) >= MIN_SAMPLES and share < FAIL_SHARE:
            out.append(finding("placement", "fail", key, f"{label}: accepted from {len(accepted)} of {len(judged)} stand samples ({share:.0%}); refused e.g. {stand_text(refused[0]['stand'])}: \"{refused[0].get('refusal', '')}\"", **stats))
        elif share < WARN_SHARE:
            out.append(finding("placement", "warn", key, f"{label}: accepted from {len(accepted)} of {len(judged)} ({share:.0%}); refused at " + "; ".join(f"{stand_text(s['stand'])} \"{s.get('refusal', '')}\"" for s in refused[:3]), **stats))
        else:
            out.append(finding("placement", "pass", key, f"{label}: {len(accepted)} of {len(judged)} accepted", **stats))
    return out


# ------------------------------------------------------------------ reach
def check_reach(snap: dict) -> list[dict]:
    """Every seat of the judged pages, every control the stage operates and
    every kit handle: at least one walkable stand, or a player hanging on a
    gantry rope, passes the game's reach and sight test. A kit handle's declared stand must be walkable."""
    out = []
    for seat in snap["seats"]:
        reach = seat.get("reach")
        if reach is None:
            continue
        key = f"reach|{seat['owner']}|{seat_target(seat)}"
        if reach["passing"] == 0 and reach.get("platform"):
            out.append(finding("reach", "warn", key, f"{seat_label(seat)}: reached only from the mobile platform's deck, e.g. {stand_text(reach['platform'][0])}"))
        elif reach["passing"] == 0 and reach.get("ropes"):
            out.append(finding("reach", "pass", key, f"{seat_label(seat)}: from the ropes {', '.join(reach['ropes'])}"))
        elif reach["passing"] == 0:
            out.append(finding("reach", "fail", key, f"{seat_label(seat)}: no walkable stand or rope reaches and sees it (nearest eye {reach['nearest']:.2f} m; "
                               + ("in the way: " + ", ".join(f"{b[0].split('/')[-1]} x{b[1]}" for b in reach["blockers"]) if reach["blockers"] else "nothing walkable within reach") + ")",
                               point=seat["point"], blockers=reach["blockers"]))
        else:
            out.append(finding("reach", "pass", key, f"{seat_label(seat)}: {reach['passing']} passing"))
    controls = [c for c in snap["used_controls"]] + [c for c in snap["controls"] if "stand" in c]
    seen = set()
    for control in controls:
        key = f"reach|{control['machine']}|{control['action']}|{control['when']}"
        if key in seen:
            continue
        seen.add(key)
        label = f"{control['machine']} {control['action']} ({control['label']}, {control['when']})"
        if control.get("refusal") and control["when"] != "before use":
            out.append(finding("reach", "info", key, f"{label}: not judged now, its machine refuses it (\"{control['refusal']}\")"))
            continue
        if control["reach"]["passing"] == 0 and control["reach"].get("platform"):
            out.append(finding("reach", "warn", key, f"{label}: reached only from the mobile platform's deck"))
        elif control["reach"]["passing"] == 0 and control["reach"].get("ropes"):
            out.append(finding("reach", "pass", key, f"{label}: from the ropes {', '.join(control['reach']['ropes'])}"))
        elif control["reach"]["passing"] == 0:
            out.append(finding("reach", "fail", key, f"{label}: no walkable stand or rope reaches and sees it (nearest eye {control['reach']['nearest']:.2f} m)", point=control["point"]))
        else:
            out.append(finding("reach", "pass", key, label))
        if "stand" in control and not control.get("stand_walkable", True):
            why = f" ({control['stand_why']})" if control.get("stand_why") else ""
            out.append(finding("reach", "fail", key + "|stand", f"{label}: its declared stand {stand_text(control['stand'])} is not on the walkable floor{why}"))
        if not control.get("stand_sees", True):
            out.append(finding("reach", "fail", key + "|stand-sight", f"{label}: from its declared stand {stand_text(control['stand'])} it is out of reach or out of sight"))
    unreached = [c for c in snap["controls"] if "stand" not in c and c["reach"]["passing"] == 0]
    if unreached:
        out.append(finding("reach", "info", "reach|other-controls", f"{len(unreached)} other controls are not reached by walking or lifts (rides, rope, other rooms): "
                           + ", ".join(sorted({c['machine'] for c in unreached}))))
    return out


# ------------------------------------------------------------------ walk
class Grid:
    """The walk grid's places, indexed by column for local lookups."""
    def __init__(self, walk: dict):
        self.cell = walk["cell"]
        self.origin = walk["origin"]
        self.x, self.y, self.z = walk["x"], walk["y"], walk["z"]
        self.ny = walk["ny"]
        self.reach = walk["reachable"]
        self.columns: dict[tuple[int, int], list[int]] = {}
        for i in range(len(self.x)):
            self.columns.setdefault(self.column(self.x[i], self.z[i]), []).append(i)

    def column(self, x: float, z: float) -> tuple[int, int]:
        return (math.floor((x - self.origin[0]) / self.cell), math.floor((z - self.origin[1]) / self.cell))

    def near(self, x: float, z: float, radius: float):
        cx, cz = self.column(x, z)
        span = math.ceil(radius / self.cell) + 1
        for dx in range(-span, span + 1):
            for dz in range(-span, span + 1):
                for i in self.columns.get((cx + dx, cz + dz), ()):
                    if abs(self.x[i] - x) <= radius and abs(self.z[i] - z) <= radius:
                        yield i

    def within(self, x0: float, x1: float, z0: float, z1: float, top: float, tolerance: float = 0.06) -> list[int]:
        cx0, cz0 = self.column(x0, z0)
        cx1, cz1 = self.column(x1, z1)
        out = []
        for ix in range(cx0, cx1 + 1):
            for iz in range(cz0, cz1 + 1):
                for i in self.columns.get((ix, iz), ()):
                    if x0 <= self.x[i] <= x1 and z0 <= self.z[i] <= z1 and abs(self.y[i] - top) <= tolerance:
                        out.append(i)
        return out

    def surface_near(self, x: float, z: float, y: float, radius: float = 0.2, band: float = 0.5) -> float | None:
        heights = [self.y[i] for i in self.near(x, z, radius) if abs(self.y[i] - y) <= band]
        return min(heights, key=lambda h: abs(h - y)) if heights else None


def aim_points(snap: dict) -> list[list[float]]:
    return [s["point"] for s in snap["seats"]] + [c["point"] for c in snap["used_controls"]]


def ramps(snap: dict) -> list[tuple[dict, dict]]:
    """Stair ramps: bodies named "...Ramp..." with one sloped box."""
    out = []
    for body in snap["bodies"]:
        name = body["id"].split("/")[-1].lower()
        # A put-away stair (no collision layer, like the hip galleries once the
        # hip is on the gantry) is not walked.
        if "ramp" not in name or body["owner"]["type"] in ("robot", "loose") or not body.get("layer", 1) & 7:
            continue
        for shape in body["shapes"]:
            if shape["type"] == "box":
                out.append((body, shape))
    return out


def _unit(v: list[float]) -> list[float]:
    length = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / length for c in v]


def ramp_geometry(shape: dict) -> dict:
    """A ramp box's slope and the mid-points of its top face's high and low edges."""
    m = shape["xf"]
    axes = [_unit([m[i], m[4 + i], m[8 + i]]) for i in range(3)]
    origin = [m[3], m[7], m[11]]
    size = shape["size"]
    up_index = max(range(3), key=lambda i: abs(axes[i][1]))
    normal = [c * (1 if axes[up_index][1] > 0 else -1) for c in axes[up_index]]
    top = [origin[k] + normal[k] * size[up_index] / 2 for k in range(3)]
    along_index = max((i for i in range(3) if i != up_index), key=lambda i: abs(axes[i][1]))
    along = [c * (1 if axes[along_index][1] > 0 else -1) for c in axes[along_index]]
    half = size[along_index] / 2
    high = [top[k] + along[k] * half for k in range(3)]
    low = [top[k] - along[k] * half for k in range(3)]
    flat = _unit([along[0], 0.0, along[2]])
    slope = math.degrees(math.acos(max(-1.0, min(1.0, normal[1]))))
    return {"slope": slope, "high": high, "low": low, "outward_high": flat, "outward_low": [-c for c in flat]}


def check_walk(snap: dict) -> list[dict]:
    """Stairs are ramps of at most MAX_RAMP_DEG, flush with what they meet at
    both ends; every declared work deck is reached by walking (and personnel
    lifts) from the hangar spawn; a deck no walk reaches fails when an aim
    point of these pages is within reach of it and of no walked place."""
    out = []
    walk = snap["walk"]
    grid = Grid(walk)
    reach = snap["player"]["reach"]
    eyes = (snap["player"]["eye"], snap["player"]["crouch_eye"])
    if walk["spawn_cell"] < 0:
        return [finding("walk", "fail", "walk|spawn", f"no standable place at the hangar spawn {walk['spawn']}")]
    points = aim_points(snap)
    near = lambda p, places: any(math.dist(p, (grid.x[i], grid.y[i] + eye, grid.z[i])) <= reach for i in places for eye in eyes)
    walked = [i for i in range(len(grid.x)) if grid.reach[i]]
    room = walk.get("room") or []  # shut in the orientation room, the hangar's stairs are put away
    inside = lambda x, z: not room or room[0] <= x <= room[1] and room[2] <= z <= room[3]
    for deck in walk.get("decks", []):
        x0, x1, z0, z1 = deck["footprint"]
        if not inside((x0 + x1) / 2, (z0 + z1) / 2):
            continue
        on = grid.within(x0, x1, z0, z1, deck["top"])
        key = f"walk|deck|{deck['id']}"
        label = f"deck {deck['id'].split('/')[-1]} (top {deck['top']:.2f} m)"
        if not on:
            out.append(finding("walk", "warn", key, f"{label}: nowhere on it has room to stand"))
            continue
        if any(grid.reach[i] for i in on):
            out.append(finding("walk", "pass", key, f"{label}: walked onto"))
            continue
        used = sum(1 for p in points if near(p, on) and not near(p, walked))
        out.append(finding("walk", "fail" if used else "warn", key,
                           f"{label}: no stair, ramp or lift reaches it from the spawn" + (f"; {used} aim point(s) of these pages are within reach of it alone" if used else " (no aim point here uses it)")))
    for body, shape in ramps(snap):
        g = ramp_geometry(shape)
        if not inside(g["high"][0], g["high"][2]):
            continue
        key = f"walk|ramp|{body['id']}"
        label = f"ramp {body['id'].split('/')[-1]}"
        problems = []
        if g["slope"] > MAX_RAMP_DEG:
            problems.append(f"{g['slope']:.1f}° is steeper than {MAX_RAMP_DEG:.0f}°")
        for end, outward in (("top", "outward_high"), ("foot", "outward_low")):
            point = g["high"] if end == "top" else g["low"]
            beyond = [point[k] + g[outward][k] * 0.2 for k in range(3)]
            surface = grid.surface_near(beyond[0], beyond[2], point[1])
            if surface is None:
                problems.append(f"its {end} meets nothing to stand on")
            elif abs(surface - point[1]) > FLUSH:
                problems.append(f"its {end} is {abs(surface - point[1]) * 100:.0f} cm off the surface it meets")
        if problems:
            out.append(finding("walk", "fail", key, f"{label} ({g['slope']:.0f}°): " + "; ".join(problems)))
        else:
            out.append(finding("walk", "pass", key, f"{label}: {g['slope']:.0f}°, flush both ends"))
    limit = math.cos(math.radians(MAX_RAMP_DEG + 0.5))
    steep = [i for i in range(len(grid.x)) if grid.reach[i] and grid.ny[i] < limit]
    if steep:
        i = steep[0]
        out.append(finding("walk", "warn", "walk|steep", f"{len(steep)} walkable places slope over {MAX_RAMP_DEG:.0f}°, e.g. [{grid.x[i]:.2f}, {grid.y[i]:.2f}, {grid.z[i]:.2f}]"))
    return out


# ------------------------------------------------------------------ mechanism
def check_mechanism(snap: dict) -> list[dict]:
    """Each kit handle swept through its range hits nothing but its own post;
    a toggle's clamp arms, posed open to closed, hit no hangar or equipment
    solid (the workpiece is excluded: clamps close on it)."""
    out = []
    for m in snap["mechanisms"]:
        key = f"mechanism|{m['machine']}|{m['id']}"
        label = f"{m['machine']} {m['id']} ({m['type']})"
        if m.get("skipped"):
            out.append(finding("mechanism", "info", key, f"{label}: not swept here, {m['skipped']}"))
            continue
        for hit in m["hits"]:
            out.append(finding("mechanism", "fail", key + "|" + hit["collider"], f"{label}: its {hit['part']} passes through {hit['name'] or hit['collider'].split('/')[-1]} at {', '.join(f'{t:.0%}' for t in hit['ts'][:4])} of its travel"))
        for hit in m.get("axis_hits", []):
            out.append(finding("mechanism", "fail", key + "|axis|" + hit["collider"], f"{label}: the arm it moves ({hit['part'].split('/')[-1]}) passes through {hit['name'] or hit['collider'].split('/')[-1]} at {', '.join(f'{t:.0%}' for t in hit['ts'][:4])} of the throw"))
        if not m["hits"] and not m.get("axis_hits"):
            out.append(finding("mechanism", "pass", key, f"{label}: clear through {m['samples']} samples"))
    if not snap["mechanisms"]:
        out.append(finding("mechanism", "info", "mechanism|none", "no kit controls in this workshop"))
    return out


# ------------------------------------------------------------------ structure
def check_structure(snap: dict) -> list[dict]:
    """rig_support_chain_test's own checks, run in the snapshot batch."""
    structure = snap.get("structure", {})
    # The test and its ratchet describe the rigs at home in the foot stage;
    # later stages move couplings and walkways on purpose.
    if snap.get("stage") != "foot":
        return [finding("structure", "info", "structure|stage", "rig_support_chain_test judges the rigs at home (foot stage); run --stage foot")]
    if not structure.get("available"):
        return [finding("structure", "info", "structure|none", structure.get("reason", "not run"))]
    out = []
    for item in structure["checks"]:
        out.append(finding("structure", "pass" if item["passed"] else "fail", "structure|" + item["check"][:60], item["check"]))
    return out


RUNNERS = {"placement": check_placement, "reach": check_reach, "walk": check_walk, "mechanism": check_mechanism, "structure": check_structure}


# ------------------------------------------------------------------ main
def apply_known(stage: str, findings: list[dict], full: bool) -> list[dict]:
    known = json.loads(KNOWN_PATH.read_text()).get(stage, {}) if KNOWN_PATH.is_file() else {}
    fired = set()
    for item in findings:
        if item["level"] == "fail" and item["key"] in known:
            item["level"] = "known"
            item["known_reason"] = known[item["key"]]
            fired.add(item["key"])
    # A run of some pages can only say so of what it judged.
    judged = known if full else {item["key"] for item in findings if item["level"] in ("pass", "warn")}
    for key, reason in known.items():
        if key not in fired and key in judged:
            findings.append(finding(key.split("|")[0], "fail", key, f"listed as known ({reason}) but no longer found: remove it from {KNOWN_PATH.name}"))
    return findings


def run_checks(snap: dict, checks: list[str]) -> tuple[list[dict], float]:
    started = time.monotonic()
    findings = []
    for check in checks:
        findings.extend(RUNNERS[check](snap))
    return findings, time.monotonic() - started


def summary_lines(stage: str, pages: list[str], findings: list[dict], checks: list[str]) -> list[str]:
    lines = []
    for check in checks:
        mine = [f for f in findings if f["check"] == check]
        fails = [f for f in mine if f["level"] == "fail"]
        passes = [f for f in mine if f["level"] == "pass"]
        known = [f for f in mine if f["level"] == "known"]
        warns = [f for f in mine if f["level"] == "warn"]
        head = f"{'FAIL' if fails else 'PASS'} {check}: {len(passes)} pass, {len(fails)} fail" + (f", {len(known)} known" if known else "") + (f", {len(warns)} warn" if warns else "")
        lines.append(head)
        for item in fails[:8]:
            lines.append("  FAIL " + item["message"])
        if len(fails) > 8:
            lines.append(f"  ... {len(fails) - 8} more in the report")
        for item in warns[:4]:
            lines.append("  warn " + item["message"])
        for item in [f for f in mine if f["level"] == "info"][:2]:
            lines.append("  info " + item["message"])
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--stage", required=True, help="A stage id from assets/build-stages.json")
    parser.add_argument("--pages", nargs="*", default=[], help="Pages to judge: a step (F01), a title, or <owner>:<index> as the manual chapters name them; "
                        "several as separate words or comma-separated (default: every page the stage fills)")
    parser.add_argument("--checks", default=",".join(CHECKS), help="Comma-separated subset of " + ",".join(CHECKS))
    parser.add_argument("--report", help="Where to write the JSON report")
    parser.add_argument("--snapshot", help="Check this snapshot JSON instead of taking one")
    parser.add_argument("--no-refresh", action="store_true", help="Skip the script-class/import refresh (done once per change of inputs otherwise)")
    args = parser.parse_args(argv)
    checks = [c for c in args.checks.split(",") if c]
    unknown = set(checks) - set(CHECKS)
    if unknown:
        parser.error("Unknown checks: " + ", ".join(sorted(unknown)))
    pages = [p.strip() for word in args.pages for p in word.split(",") if p.strip()]
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    logs = rs.PROJECT / "verification" / "geometry-review-logs"
    logs.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    if args.snapshot:
        snap, timing = json.loads(Path(args.snapshot).read_text()), {"snapshot": args.snapshot}
    else:
        stages = json.loads((rs.PROJECT / "assets" / "build-stages.json").read_text())["stages"]
        if args.stage not in [s["id"] for s in stages]:
            parser.error(f"Unknown stage {args.stage}")
        snap, timing = take_snapshot(args.stage, pages, checks, args.no_refresh, logs)
    findings, seconds = run_checks(snap, checks)
    timing["checks_s"] = round(seconds, 2)
    findings = apply_known(args.stage, findings, full=not pages and set(checks) == set(CHECKS))
    if snap.get("stage_error"):
        findings.append(finding("snapshot", "fail", "snapshot|stage", f"the stage runner stopped: {snap['stage_error']}"))
    for error in snap.get("engine_errors", [])[:5]:
        findings.append(finding("snapshot", "fail", "snapshot|engine", "engine error during the snapshot: " + error))
    failed = [f for f in findings if f["level"] == "fail"]
    snap_seconds = snap.get("timings", {}).get("total", 0) / 1000
    taken = timing.get("snapshot") or f"{timing.get('snapshot_s', 0)} s"
    print(f"GEOMETRY_REVIEW {args.stage}" + (f" pages {','.join(pages)}" if pages else f" ({len(snap.get('pages_seen', []))} pages)")
          + f": snapshot {taken} (in Godot {snap_seconds:.1f} s), checks {seconds:.2f} s"
          + "".join(f", {k[:-2].replace('_', ' ')} {v} s" for k, v in timing.items() if k in ("refresh_s", "stage_fixture_s")))
    for line in summary_lines(args.stage, pages, findings, checks + (["snapshot"] if any(f["check"] == "snapshot" for f in findings) else [])):
        print(line)
    report_path = Path(args.report) if args.report else rs.PROJECT / "verification" / f"geometry-review-{args.stage}-{stamp}.json"
    report = {"stage": args.stage, "pages": pages, "checks": checks, "passed": not failed, "timing": timing,
              "snapshot_timings": snap.get("timings", {}), "pages_seen": snap.get("pages_seen", []),
              "counts": {level: sum(1 for f in findings if f["level"] == level) for level in ("fail", "known", "warn", "pass", "info")},
              "findings": findings}
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=1) + "\n")
    print(f"GEOMETRY_REVIEW {'PASS' if not failed else 'FAIL'} {len(failed)} failing of {len(findings)} findings, {time.monotonic() - started:.1f} s; report {report_path}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
