"""Use the shared calibrated mask worker with a square-pixel raster.

Apply the px/m calibration to projected coordinates in the measurement
scene only. No image resampling or scaling on the comparison boards.
"""

import sys
from pathlib import Path

ref = Path(__file__).resolve().parents[2] / "reference/src"
sys.path.insert(0, str(ref))
import trace_setup

activate = trace_setup.activate


def calibrated(scene, cam):
    activate(scene, cam)
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    from mathutils import Matrix

    ratio = cam["pixel_ratio_y_over_x"]
    q = cam.rotation_euler.to_matrix().to_4x4()
    centre = Matrix.Translation(cam.location)
    transform = (
        centre
        @ q
        @ Matrix.Diagonal((1, 1 / ratio, 1, 1))
        @ q.inverted()
        @ centre.inverted()
    )
    for o in scene.objects:
        if o.type == "MESH":
            o.matrix_world = transform


trace_setup.activate = calibrated
import runpy

runpy.run_path(str(ref / "render_masks.py"))
