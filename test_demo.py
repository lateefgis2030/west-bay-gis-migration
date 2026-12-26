import unittest
from dataclasses import replace
from demo import fixture, migrate


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.target, self.rows = fixture()

    def test_inventory(self):
        result, actions = migrate(self.target, self.rows)
        self.assertEqual(actions, dict(geometry=200, attribute=250, both=150,
                                       skip=150, protect=250, insert=100))
        self.assertEqual(len(result), 1100)
        self.assertEqual(len({a.gid for a in result.values()}), 1100)
        for key, asset in self.target.items():
            self.assertEqual(result[key].gid, asset.gid)
        for row in self.rows:
            actual = result[row.asset_id]
            self.assertEqual((actual.xy, actual.condition), (row.xy, row.condition))
            self.assertNotEqual(actual.gid, row.gid)
        for key in list(self.target)[600:]:
            self.assertEqual(result[key], self.target[key])

    def test_bad_reference_leaves_target_unchanged(self):
        before = dict(self.target)
        self.rows[570] = replace(self.rows[570], original_gid="wrong")
        with self.assertRaises(ValueError):
            migrate(self.target, self.rows)
        self.assertEqual(before, self.target)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            migrate(self.target, self.rows + [self.rows[0]])

    def test_unknown_existing_asset(self):
        with self.assertRaises(ValueError):
            migrate(self.target, [replace(self.rows[0], asset_id="unknown")])

    def test_repeat_insertion_blocked(self):
        result, _ = migrate(self.target, self.rows)
        with self.assertRaises(ValueError):
            migrate(result, self.rows)
