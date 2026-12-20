"""Blender entry point and shared calibrated orthographic projection."""

import argparse
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
VIEWS = json.loads((ROOT / "views.json").read_text())["views"]
ROBOT_FRAME = ("robot", "hip", "hipturn")


def robot_frame(key):
    return key.split("_")[0] in ROBOT_FRAME


def axis(code):
    return Vector(tuple((1 if code[0] == "+" else -1) if k == code[1] else 0 for k in "XYZ"))


def projection(v, border=0):
    right, up, look = map(axis, v["right_up_look"])
    left, top, end, bottom = v["crop_px"]
    sx, sy = v["px_per_m"]
    centre = (
        right * ((left + end) / 2 - v["centre_x_px"]) / sx
        + up * (v["zero_row_px"] - (top + bottom) / 2) / sy
    )
    rotation = Matrix((right, up, -look)).transposed().to_quaternion()
    w, h = end - left + 2 * border, bottom - top + 2 * border
    return centre, rotation, look, w, h, w / sx, h / sy


def camera(col, key, border=0):
    centre, rot, look, w, h, width, height = projection(VIEWS[key], border)
    data = bpy.data.cameras.new("Ortho " + key)
    data.type = "ORTHO"
    data.sensor_fit = "HORIZONTAL"
    data.ortho_scale = width
    data.clip_end = 250
    obj = bpy.data.objects.new(data.name, data)
    col.objects.link(obj)
    obj.location = centre - look * 60
    obj.rotation_euler = rot.to_euler()
    obj["reference_view"] = key
    obj["resolution"] = [w, h]
    obj["pixel_ratio_y_over_x"] = (height / h) / (width / w)
    return obj


def activate(scene, cam):
    scene.camera = cam
    r = scene.render
    r.resolution_x, r.resolution_y = cam["resolution"]
    r.resolution_percentage = 100
    ratio = cam["pixel_ratio_y_over_x"]
    r.pixel_aspect_x, r.pixel_aspect_y = max(1, 1 / ratio), max(1, ratio)
    r.use_border = False


def setup(keys):
    scene = bpy.context.scene
    if len({robot_frame(k) for k in keys}) > 1:
        raise ValueError("Choose either robot or leg-local coordinates")
    parent = scene.collection.children.get("presentation")
    if parent is None:
        parent = bpy.data.collections.new("presentation")
        scene.collection.children.link(parent)
    col = bpy.data.collections.new("Tracing references")
    parent.children.link(col)
    col.hide_render = True
    col["exclude_from_export"] = True
    cameras = []
    for key in keys:
        v = VIEWS[key]
        centre, rot, look, w, h, width, height = projection(v)
        ref = bpy.data.objects.new("Trace " + key, None)
        col.objects.link(ref)
        ref.empty_display_type = "IMAGE"
        ref.data = bpy.data.images.load(str(ROOT / "masks" / f"{key}_trace.png"), check_existing=True)
        if not ref.data.packed_file:
            ref.data.pack()
        ref.empty_display_size = max(w, h)
        ref.empty_image_offset = (-0.5, -0.5)
        ref.scale = (width / w, height / h, 1)
        ref.rotation_euler = rot.to_euler()
        ref.location = centre + look * (6 if robot_frame(key) else 3)
        ref.empty_image_side = "FRONT"
        ref.empty_image_depth = "BACK"
        ref.use_empty_image_alpha = True
        ref.color[3] = 0.65
        ref["reference_view"] = key
        cameras.append(camera(col, key))
    activate(scene, cameras[0])
    bpy.context.view_layer.update()
    return col


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--views", nargs="+", choices=VIEWS, required=True)
    parser.add_argument(
        "--output", type=Path, help="New scene path. Defaults to work/<source>-trace.blend"
    )
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    source = Path(bpy.data.filepath)
    path = (args.output or ROOT / "work" / (source.stem + "-trace.blend")).resolve()
    if (
        path == source.resolve()
        or path.suffix != ".blend"
        or path == ROOT.parent / "leg-lg01/output/leg-lg01.blend"
    ):
        parser.error("Use a separate .blend output")
    path.parent.mkdir(exist_ok=True, parents=True)
    setup(args.views)
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
