"""Bake the workshop's card sheets and sign transfers. Requires Pillow and imported assets.

GODOT_BIN=/path/to/godot python3 game/workshop/tools/author_lettering.py [--check]
Use --sources PREFIX to reuse a card_sources.gd export when iterating on print.
"""
import argparse
import base64
import io
from collections import defaultdict
import json
import math
import os
from pathlib import Path
import random
import struct
import subprocess
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
OUT = ASSETS / 'lettering'
FONTS = ASSETS / 'fonts'
NUMBER = ImageFont.truetype(FONTS / 'SairaCondensed-SemiBold.ttf', 96)
# One 20 mm em on every physical card (about 14 mm capitals). Only the
# pixel density changes with the sheet's scale, never the type size by name.
NAME = {width: ImageFont.truetype(FONTS / 'SairaCondensed-Medium.ttf', round(20*288/width))
        for width in (160, 200, 300)}
CARD_NAMES = {
    'Hinge beam with moving lugs': 'Moving-lug hinge beam',
    'Crossmember two-hole nut plate': 'Crossmember nut plate',
    'Forefoot two-hole nut plate': 'Forefoot nut plate',
    'Pitch forward-limit stop': 'Forward pitch stop',
    'Captive armor-bolt retaining collar': 'Armor bolt collar',
    'Reduction gearbox cartridge': 'Reduction gearbox',
    'Rear radial/thrust bearing cartridge': 'Rear bearing cartridge',
    'Main input harness · left hand': 'Left input harness',
    'Main input harness · right hand': 'Right input harness',
    'Lean eye pin with captive keeper': 'Lean eye pin and keeper',
    'Shoulder screw-drive cartridge': 'Shoulder screw drive',
    'Left keyed neutral service brace': 'Left service brace',
    'Right keyed neutral service brace': 'Right service brace',
    'Prepared two-camera / range-sensor carrier': 'Camera and sensor carrier',
    'M16 × 30 low-head bolt': 'M16 × 30 low head bolt',
}
STENCIL = ImageFont.truetype(FONTS / 'SairaStencilOne-Regular.ttf', 144)
INK = '#14232b'
GUTTER = 8


def thumbnail(entry, geometry):
    if 'image' in entry:
        path = ASSETS / entry['image']
        if path.suffix == '.svg':
            payload = path.read_text().split('data:image/png;base64,')[1].split('"')[0]
            path = io.BytesIO(base64.b64decode(payload, validate=True))
        picture = Image.open(path).convert('RGBA')
        return picture.crop(picture.getbbox())
    # Orthographic catalogue view of generated parts. Sort the triangles back
    # to front and shade the steel from the upper left. Never use the SVG tile.
    geometry.seek(entry['offset'])
    mesh = geometry.read(entry['count'] * 36)
    faces = []
    for tri in struct.iter_unpack('<9f', mesh):
        a, b, c = [(0.86*x - 0.51*z, -.29*x + .83*y - .48*z, .42*x + .56*y + .71*z)
                   for x, y, z in zip(tri[::3], tri[1::3], tri[2::3])]
        u, v, w = (b[i]-a[i] for i in range(3))
        p, q, r = (c[i]-a[i] for i in range(3))
        nx, ny, nz = v*r-w*q, w*p-u*r, u*q-v*p
        if not nz:
            continue
        light = (-.55*nx+.64*ny+.54*nz) * math.copysign(1, nz) / math.hypot(nx, ny, nz)
        shade = int(85 + 91*light) if light > 0 else int(85 + 44*light)
        faces.append((a[2]+b[2]+c[2], (a, b, c), (shade-6, shade, shade+5)))
    xs, ys, _ = zip(*(point for _, face, _ in faces for point in face))
    left, top = min(xs), max(ys)
    scale = 315 / max(max(xs)-left, top-min(ys))
    image = Image.new('RGBA', (320, 320))
    draw = ImageDraw.Draw(image)
    for _, face, color in sorted(faces):
        draw.polygon([(2+(x-left)*scale, 2+(top-y)*scale) for x, y, _ in face], color)
    return image.crop(image.getbbox())


def type_mask(text, font, width, height):
    x, y, right, bottom = font.getbbox(text)
    mask = Image.new('L', (right-x, bottom-y))
    ImageDraw.Draw(mask).text((-x, -y), text, font=font, fill=255)
    size = min(height, round(mask.height*width/mask.width))
    return mask.resize((min(width, round(mask.width*height/mask.height)), size), Image.Resampling.LANCZOS)


def centre(image, mask, x, y, ink):
    image.paste(ink, (x-mask.width//2, y-mask.height//2, x+(mask.width+1)//2, y+(mask.height+1)//2), mask)


def name_lines(name, font):
    text = CARD_NAMES.get(name, name)
    if font.getlength(text) <= 170:
        return [text]
    words = text.split()
    if ' × ' in text:
        dimensions = (' '.join(words[:3]), ' '.join(words[3:]))
        if dimensions[1] and max(map(font.getlength, dimensions)) <= 170:
            return dimensions
    pairs = [(' '.join(words[:i]), ' '.join(words[i:])) for i in range(1, len(words))]
    lines = min(pairs, key=lambda pair: max(map(font.getlength, pair)))
    if max(map(font.getlength, lines)) > 170:
        raise ValueError(f'Supply a shorter card name for {name}')
    return lines


def card(family, entry, geometry, width):
    small = width in (90, 120)
    height = 96 if small else 144
    image = Image.new('RGB', (288, height), '#423d38')
    draw = ImageDraw.Draw(image)
    for inset, color in enumerate(['#6d6b65', '#f3ebd9', '#b2a999', '#8f887b', '#fff9ea', '#efe7d6'], 1):
        draw.rounded_rectangle((inset, inset, 287-inset, height-1-inset), 7, color)
    for x in (13, 274):
        for y in (13, height-14):
            for radius, offset, color in [(6, 1, '#655f54'), (5, -1, '#fff7e7'), (4, 0, '#b2aa9d')]:
                draw.ellipse((x-radius, y+offset-radius, x+radius, y+offset+radius), color)
            draw.line((x-3, y+1, x+3, y-1), '#534f48', 2)
    if width == 90:
        # A slot of eight is 89 mm wide: the number alone, read from the aisle's middle.
        centre(image, type_mask(family, NUMBER, 256, 62), 144, 48, INK)
        return image.resize((216, 72), Image.Resampling.LANCZOS)
    picture = thumbnail(entry, geometry)
    picture.thumbnail((74, height-32), Image.Resampling.LANCZOS)
    image.paste(picture, (53-picture.width//2, (height-picture.height)//2), picture)
    number = type_mask(family, NUMBER, 171, 56 if small else 54)
    # Preserve cap height on long codes by using the full width of the type area.
    if number.height < 40:
        number = number.resize((number.width, 40), Image.Resampling.LANCZOS)
    centre(image, number, 181, 48 if small else 39, INK)
    if not small:
        font = NAME[width]
        lines = name_lines(entry['name'], font)
        # Centre the ink below the number. Allow for actual descenders so
        # even a p over a tall ascender leaves a clear gap.
        boxes = [font.getbbox(line, anchor='ms') for line in lines]
        block = sum(bottom-top for _, top, _, bottom in boxes) + 4*(len(lines)-1)
        y = 101 - block//2
        if y < 39 + (number.height+1)//2 + 3 or y+block > 136:
            raise ValueError(f'No clearance for the name on {family}')
        for line, (_, top, _, bottom) in zip(lines, boxes):
            draw.text((181, y-top), line, INK, font=font, anchor='ms')
            y += bottom-top+4
    # Supersample the screws and the print. A 216 px card covers the widest
    # drawer at 1.5 m, with mipmaps for oblique and distant views.
    return image.resize((216, height*3//4), Image.Resampling.LANCZOS)


def transfer(text, stencil=False, enamel=False):
    mask = type_mask(text, STENCIL if stencil else NUMBER, 496, 112 if stencil else 76)
    if stencil:
        # Dry breaks in the paint plus isolated chips. Seed by legend for stable bakes.
        rng = random.Random(text)
        draw = ImageDraw.Draw(mask)
        for _ in range(mask.width*mask.height//150):
            x, y = rng.randrange(mask.width), rng.randrange(mask.height)
            draw.ellipse((x, y, x+rng.choice([1, 1, 2, 4]), y+rng.choice([0, 1, 2])), 0)
        image = Image.new('RGBA', mask.size, '#222526' if text == 'LEG CART' else '#f6efdd')
        image.putalpha(mask)
        return image
    if enamel:
        # Cream-filled engraving on the same dark ground as the aisle headers.
        image = Image.new('RGBA', (512, 112), '#1b2932')
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, 511, 111), outline='#64717a', width=2)
        centre(image, mask.filter(ImageFilter.MaxFilter(3)), 256, 59, '#889196')
        centre(image, mask.filter(ImageFilter.MaxFilter(3)), 256, 53, '#090f15')
        centre(image, mask, 256, 56, '#fff4db')
        return image
    # An ivory metal insert. The top lip shades the cut and the lower bevel
    # catches light below the dark fill. Both follow the letters' contours.
    image = Image.new('RGBA', (512, 112), '#c2baab')
    draw = ImageDraw.Draw(image)
    rng = random.Random(47)
    for y in range(112):
        value = 223 - y//6 + rng.randrange(-3, 4)
        draw.line((0, y, 511, y), (value, value-6, value-17))
    draw.rectangle((0, 0, 511, 111), outline='#948979', width=2)
    centre(image, mask.filter(ImageFilter.MaxFilter(3)), 256, 59, '#fffdf3')
    centre(image, mask.filter(ImageFilter.MaxFilter(3)), 256, 54, '#776e60')
    centre(image, mask, 256, 56, INK)
    return image


def write_sheet(key, images, cell, check):
    columns = min(len(images), math.ceil(math.sqrt(len(images)*cell[1]/cell[0])))
    dx, dy = [span+2*GUTTER for span in cell]
    sheet = Image.new('RGBA' if key == 'signs' else 'RGB',
                      (columns*dx, math.ceil(len(images)/columns)*dy))
    regions = {}
    for i, (name, image) in enumerate(sorted(images.items())):
        x, y = (i % columns)*dx+GUTTER, (i // columns)*dy+GUTTER
        # Edge colour in the gutter keeps dark seams out of distant mips.
        if image.mode == 'RGB':
            sheet.paste('#918878', (x-GUTTER, y-GUTTER, x+image.width+GUTTER, y+image.height+GUTTER))
        sheet.paste(image, (x, y))
        regions[name] = [x, y, image.width, image.height]
    path = OUT / (key+'.png')
    if check:
        assert ImageChops.difference(sheet, Image.open(path)).getbbox(alpha_only=False) is None, path
    else:
        sheet.save(path)
    return regions


def bake(prefix, check):
    layout = json.loads((ASSETS / 'workshop-layout.json').read_text())
    workshop = layout['workshop']
    hall = workshop['parts_hall']
    catalogue = json.loads(prefix.with_suffix('.json').read_text())
    orders = defaultdict(dict)
    enamel = {'FASTENERS'}
    plates = {'WAIST BEARING', 'HEAVY MODULE RIG', *workshop['plates'].values()}
    for task in layout['crane']['tasks'].values():
        if task.get('payload') != 'assembly' and task.get('sign', True) and task.get('rack_contacts'):
            plates.add(task['title'].upper())
    # A finished build's own deck has no card (part_storage.gd _rest).
    bare = {build.get('finished_rest') for path in ASSETS.glob('**/*-build.json')
            for build in json.loads(path.read_text()).get('builds', [])}
    for column in hall['columns'] + hall['end_bays'] + workshop['orientation']['columns']:
        if column['label']:
            enamel.add(column['label'])
        for family in column['families'] + [rest for rest in column.get('rests', {}).values() if rest not in bare]:
            if family:
                wide = column['type'] == 'd' or (column['type'] == 'c' and column['section'] in hall['furniture']['sections'])
                orders[column['section']][family] = 300 if wide else 90 if column['type'] == 'g' else 120 if column['type'] in ('h', 'w', 'f') else 200
    # The chest's racks on the open floor: a slot has the narrow card.
    for place in workshop['chest_racks']['places']:
        orders['chest'][place['number']] = 120 if place['bed'] == 'slot' else 200
    for place in workshop['engine_hand_rack']['places']:
        orders['booster_engines'][place['number']] = 200
    for drawer in hall['fasteners']['drawers']:
        if drawer['family']:
            orders['fasteners'][drawer['family']] = {'small': 120, 'medium': 160, 'large': 300}[drawer['size']]
    index = {}
    with prefix.with_suffix('.bin').open('rb') as geometry:
        for aisle, order in orders.items():
            cards = {f: card(f, catalogue[f], geometry, width) for f, width in order.items()}
            index[aisle] = write_sheet(aisle, cards, (216, 108), check)
    signs = {text: transfer(text, enamel=text in enamel) for text in plates | enamel}
    for text in ['8.4 m HIP', '20.6 m ROPE ACCESS', 'LEG CART', 'FOOT CRADLE']:
        signs[text] = transfer(text, stencil=True)
    index['signs'] = write_sheet('signs', signs, (512, 112), check)
    path = OUT / 'regions.json'
    if check:
        assert json.loads(path.read_text()) == index, path
    else:
        path.write_text(json.dumps(index, sort_keys=True, ensure_ascii=False, separators=(',', ':'))+'\n')
    print(sum(map(len, orders.values())), 'cards on', len(orders), 'sheets and', len(signs), 'signs')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--sources', type=Path)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        sources = args.sources or Path(folder)/'catalogue'
        if not args.sources:
            subprocess.run([os.environ.get('GODOT_BIN', 'godot'), '--headless', '--path', ROOT,
                            '--script', 'res://tools/card_sources.gd', '--', sources], check=True)
        bake(sources, args.check)
