"""Only freshly constructed visuals may bypass render_masks.gd."""
import re
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
PROPERTY = r"(?:layers|light_cull_mask|shadow_caster_mask)"
WRITE = re.compile(
    rf"""(?:\b{PROPERTY}\b|\[\s*&?['"]{PROPERTY}['"]\s*\])\s*(?:[+*/%&|^-]|<<|>>)?=(?!=)"""
    rf"""|\bset(?:_deferred|_indexed)?\s*\(\s*&?['"]{PROPERTY}['"]"""
    rf"""|\btween_property\s*\([^,\n]*,\s*\^?['"]{PROPERTY}['"]"""
    r"""|\b(?:set_layer_mask_value|set_layer_mask|set_cull_mask|set_shadow_caster_mask|"""
    r"""instance_set_layer_mask|light_set_cull_mask|light_set_shadow_caster_mask)\b"""
)
# Constructor, assignment and first attachment must occur in order in one
# function. These are the batch proxy, window and aisle lights, slab, wall
# cladding and the sun. All other sites must go through the shared helper.
SETUP = {
    ("assembly_render_group.gd", "_process", "proxy.layers"): "MeshInstance3D",
    ("hangar_dressing.gd", "_environment", "window.light_cull_mask"): "DirectionalLight3D",
    ("hangar_dressing.gd", "_deep_aisle", "lamp.light_cull_mask"): "OmniLight3D",
    ("hangar_dressing.gd", "_floor", "node.layers"): "MeshInstance3D",
    ("hangar_shell.gd", "_cladding", "node.layers"): "MeshInstance3D",
    ("workshop_world.gd", "build", "sun.shadow_caster_mask"): "DirectionalLight3D",
}


def violations(path, source):
    # Strings first, so that a colour such as "#fff" doesn't start a comment.
    source = re.sub(r"""("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|#[^\n]*""",
                    lambda found: found[1] or "", source).replace("\\\n", " ")
    for body in re.split(r"(?m)^(?:static )?func ", source):
        name = body.partition("(")[0].strip()
        for match in WRITE.finditer(body):
            statement = re.split(r"[;\n]", body[:match.start()])[-1].strip() + match[0]
            field = statement.partition("=")[0].strip()
            kind = SETUP.get((path, name, field))
            if kind:
                node = field.split(".")[0]
                creation = re.search(rf"var {node}\s*:?=\s*{kind}\.new\(\)", body)
                attach = re.search(rf"add_child\s*\(\s*{node}\b", body)
                if creation and attach and creation.end() < match.start() < attach.start():
                    continue
            yield f"{path} {name[:60]} {statement}"


class RenderMasks(unittest.TestCase):
    def test_workshop(self):
        errors = [error for path in SCRIPTS.rglob("*.gd")
                  if path != SCRIPTS / "render_masks.gd"
                  for error in violations(path.relative_to(SCRIPTS).as_posix(), path.read_text())]
        self.assertEqual(errors, [])

    def test_planted_faults(self):
        for write in ("mesh.layers = 0", "lamp.light_cull_mask &= ~1",
                      "mesh.set_layer_mask_value(1,false)", 'lamp.set("light_cull_mask",1)',
                      'tween.tween_property(mesh, "layers", 0, 0.2)', "lamp.set_cull_mask(1)",
                      'mesh.tint = Color("#fff"); mesh.layers = 0',
                      "RenderingServer.instance_set_layer_mask(rid,0)",
                      "RenderingServer.light_set_cull_mask(rid,1)"):
            self.assertTrue(list(violations("live.gd", "func draw():\n\t" + write)), write)
        late = "func _deep_aisle():\n\tvar lamp := OmniLight3D.new()\n\troot.add_child(lamp)\n\tlamp.light_cull_mask = 1"
        self.assertTrue(list(violations("hangar_dressing.gd", late)))
