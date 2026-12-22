"""Standard hardware, FA-01 source identity (the identity map's input) and
recipe order independence over the FA-02 foot sources.

Run: python3 -B -m unittest discover -s game/workshop/tests -p test_source_assets.py
"""
import json
import random
import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'models/foot-fa01/src'))
sys.path.insert(0, str(ROOT / 'game/workshop/tools'))
from standard_hardware import CATALOGUE, canonical_part, audit_standard_hardware
from source_identity import SourceRegistry
from source_connections import pitch_pairs, pitch_instance_ids


class StandardHardwareTests(unittest.TestCase):
    def test_prefixed_duplicate_rejected_even_without_canonical_overlay(self):
        for key in CATALOGUE:
            with self.subTest(kind=key):
                duplicate = canonical_part(key)
                duplicate['family'] = 'NEW-' + duplicate['family']
                duplicate['standard_hardware'] = {name: float(value) if isinstance(value, int) else value
                                                   for name, value in duplicate['standard_hardware'].items()}
                with self.assertRaisesRegex(AssertionError, 'Duplicate standard hardware'):
                    audit_standard_hardware({'new-component-hardware': duplicate})

    def test_real_fit_difference_is_retained_and_duplicate_new_spec_rejected(self):
        longer = canonical_part('h-12050')
        longer['family'] = 'PV-H12060'
        longer['standard_hardware']['length'] = 60
        audit_standard_hardware({'pv-m12-60': longer})
        with self.assertRaisesRegex(AssertionError, 'Duplicate standard hardware'):
            audit_standard_hardware({'pv-m12-60': longer, 'other-m12-60': longer})
        changed = canonical_part('w-12')
        changed['standard_hardware']['thickness'] = 4
        with self.assertRaisesRegex(AssertionError, 'Changed canonical specification'):
            audit_standard_hardware({'w-12': changed})


class StableSourceTests(unittest.TestCase):
    def assert_authored_equal(self, authored, current, path="asset"):
        """Keep authored structure exact; libm can differ at float roundoff."""
        if isinstance(authored, dict) and isinstance(current, dict):
            self.assertEqual(authored.keys(), current.keys(), path)
            for key in authored:
                self.assert_authored_equal(authored[key], current[key], path + "/" + key)
        elif isinstance(authored, list) and isinstance(current, list):
            self.assertEqual(len(authored), len(current), path)
            for index, (value, expected) in enumerate(zip(authored, current)):
                self.assert_authored_equal(value, expected, path + "/" + str(index))
        elif isinstance(authored, float) and isinstance(current, float):
            self.assertAlmostEqual(authored, current, delta=1e-12,
                                   msg=f"{path}: authored {authored!r}, current {current!r}")
        else:
            self.assertEqual(authored, current, path)

    def test_all_existing_ids_and_pairing_are_registered(self):
        registry = SourceRegistry()
        parts = json.loads((ROOT / 'models/foot-fa01/output/parts-manifest.json').read_text())['parts']
        self.assertEqual(len(parts), 745)
        self.assertEqual(set(registry.identities.values()), {p['instance_id'] for p in parts})
        by_id = {p['instance_id']: p for p in parts}
        for part in parts:
            self.assertEqual(registry.resolve(part['source_role'], part['part_id']), part['instance_id'])
            if 'paired_instance_id' in part:
                paired = by_id[part['paired_instance_id']]
                self.assertEqual(paired['paired_instance_id'], part['instance_id'])
                self.assertEqual(paired['hardware_use'], part['hardware_use'])
        self.assertEqual(len(pitch_instance_ids()), 109)

    def test_reordering_and_deliberate_addition_never_renumbers(self):
        original = SourceRegistry().identities
        expanded = dict(original, **{'FA-510/Test_addition': 'FA-510__004'})
        registry = SourceRegistry(expanded)
        roles = list(expanded); random.Random(147).shuffle(roles)
        emitted = {role: registry.claim(role, expanded[role].split('__')[0]) for role in roles}
        self.assertEqual({role: emitted[role] for role in original}, original)

    def test_unknown_duplicate_wrong_family_and_reused_id_fail(self):
        registry = SourceRegistry({'frame/rear': 'FA-100__001'})
        with self.assertRaisesRegex(ValueError, 'Unknown source role'): registry.claim('frame/new', 'FA-100')
        with self.assertRaisesRegex(ValueError, 'not FA-200'): registry.claim('frame/rear', 'FA-200')
        registry.claim('frame/rear', 'FA-100')
        with self.assertRaisesRegex(ValueError, 'Duplicate source role'): registry.claim('frame/rear', 'FA-100')
        with self.assertRaisesRegex(ValueError, 'Duplicate source IDs'):
            SourceRegistry({'a': 'FA-100__001', 'b': 'FA-100__001'})

    def test_named_hardware_sites_match_explicit_manifest_pairs(self):
        manifest = json.loads((ROOT / 'models/foot-fa01/output/parts-manifest.json').read_text())['parts']
        by_id = {p['instance_id']: p for p in reversed(manifest)}
        for connection in ('motor', 'gearbox', 'cradle', 'ring', 'base-keeper', 'rod-keeper'):
            for screw, washer in pitch_pairs(connection):
                self.assertEqual(by_id[screw]['paired_instance_id'], washer)
        normal = pitch_pairs('motor')
        reversed_pairs = pitch_pairs('motor', ('y-negative', 'x-negative', 'y-positive', 'x-positive'))
        self.assertEqual(reversed_pairs, list(reversed(normal)))
        with self.assertRaises(ValueError): pitch_pairs('motor', ('unknown-site',))
        with self.assertRaises(ValueError): pitch_pairs('motor', ('x-positive', 'x-positive'))

    def test_recipe_survives_reordered_sources(self):
        """The pitch author reads the FA-02 foot sources (sources.json); their
        order must not change the authored recipe."""
        sources_path = ROOT / 'game/workshop/assets/foot-fa02/sources.json'
        data = json.loads(sources_path.read_text())
        data['sources'] = dict(reversed(list(data['sources'].items())))
        read_text, writes = Path.read_text, {}
        def read(path, *args, **kwargs):
            return json.dumps(data) if Path(path) == sources_path else read_text(path, *args, **kwargs)
        def write(path, text, *args, **kwargs): writes[path.name] = json.loads(text); return len(text)
        saved = sys.modules.pop('foot_sources', None)
        try:
            with patch.object(Path, 'read_text', read), patch.object(Path, 'write_text', write):
                runpy.run_path(str(ROOT / 'game/workshop/tools/author_pitch_actuator.py'))
        finally:
            sys.modules.pop('foot_sources', None)
            if saved is not None: sys.modules['foot_sources'] = saved
        self.assertEqual(set(writes), {'pitch-actuator-definitions.json', 'pitch-workshop.json'})
        for name, authored in writes.items():
            current = json.loads((ROOT / 'game/workshop/assets' / name).read_text())
            if name == 'pitch-workshop.json':
                authored['parts'].sort(key=lambda p: p['instance_id']); current['parts'].sort(key=lambda p: p['instance_id'])
            self.assert_authored_equal(authored, current, name)


if __name__ == '__main__': unittest.main()
