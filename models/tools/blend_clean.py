"""Take home paths out of .blend files before committing them (the repository is public).

  blender --background --factory-startup --python models/tools/blend_clean.py -- FILE.blend ...

Run from the repository root. Blender stores where packed textures, linked files and renders
came from, and the last folder its file browser showed. Only absolute paths change: to the same
file in the repository, relative to the .blend, or to the bare name if it isn't there. Paths that
are already relative stay. Each file is saved again in place, without a backup; geometry is untouched.
Old letters stay in the file behind a shorter path, so each is overwritten in full first. One field
can't be reached: where an appended material came from. So the saved file is searched for this
computer's user name at the end, and the tool fails if it is anywhere in it.
"""
import os
import sys
import tempfile

import bpy

ROOT = os.path.realpath('.')
FILL = '-'*1000
USER = os.path.basename(os.path.expanduser('~')).encode()
left = []


def clean(owner, field, folder):
    old = getattr(owner, field)
    if not old.startswith('/') or old.startswith('//'):
        return False
    marks = [i for i in range(len(old)) if old.startswith('/models/', i) or old.startswith('/design/', i)]
    here = next((p for p in (ROOT+old[i:] for i in marks) if os.path.exists(p)), None)
    new = '//'+(os.path.relpath(here, folder) if here else os.path.basename(old))
    setattr(owner, field, FILL)
    setattr(owner, field, new)
    print('  ', type(owner).__name__, field, '->', new)
    return True


for name in sys.argv[sys.argv.index('--')+1:]:
    path = os.path.abspath(name)
    folder = os.path.dirname(os.path.realpath(path))
    bpy.ops.wm.open_mainfile(filepath=path)
    bpy.context.preferences.filepaths.save_version = 0
    for library in bpy.data.libraries:
        clean(library, 'filepath', folder)
    for image in bpy.data.images:
        if image.library:
            continue
        clean(image, 'filepath_raw', folder)
        for packed in image.packed_files:
            clean(packed, 'filepath', folder)
    for text in bpy.data.texts:
        clean(text, 'filepath', folder)
    for scene in bpy.data.scenes:
        clean(scene.render, 'filepath', folder)
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == 'FILE_BROWSER' and space.params:
                    space.params.directory = FILL.encode()
                    space.params.directory = b'//'
    bpy.ops.wm.save_as_mainfile(filepath=path, relative_remap=False)
    with tempfile.TemporaryDirectory() as spare:        # the same data, unpacked, only to search it
        plain = os.path.join(spare, 'plain.blend')
        bpy.ops.wm.save_as_mainfile(filepath=plain, copy=True, compress=False, relative_remap=False)
        with open(plain, 'rb') as f:
            found = USER in f.read()
    left += [name]*found
    print('FAIL: the user name is still in' if found else 'CLEANED', name)
if left:
    sys.exit(1)
