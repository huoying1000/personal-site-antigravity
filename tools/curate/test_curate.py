"""Validate the author-review state. Selected site outputs have a later acceptance step."""
from collections import Counter
import re
from urllib.parse import urlsplit
import json
import unittest
from PIL import Image

from fetch_museum import GROUPS, REGISTRY, ROOT, CC0, PDM, digest
from process_prints import CATALOG, EVIDENCE, LOCK


class CandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads(REGISTRY.read_bytes())

    def test_each_group_has_twelve_distinct_official_prints(self):
        records = self.registry["prints"]
        counts = Counter(row["group"] for row in records)
        self.assertEqual(set(counts), set(GROUPS))
        self.assertTrue(all(value >= 12 for value in counts.values()))
        self.assertEqual(len(records),len({row["id"] for row in records}))
        self.assertEqual(len(records),len({row["originalSha256"] for row in records}))
        for row in records:
            self.assertIn(row["sourceRights"], (CC0,PDM))
            self.assertEqual(row["license"]["kind"],"CC0-1.0")
            self.assertTrue(row["license"]["attribution"] and row["license"]["url"])
            self.assertIn(row["institution"], ("Cleveland Museum of Art","Rijksmuseum"))
            self.assertGreaterEqual(max(row["originalDimensions"]),1600)

    def test_traceable_thumbnails_and_catalog_status(self):
        md = CATALOG.read_text("utf8")
        for row in self.registry["prints"]:
            p = row["preview"]
            file = ROOT/p["path"]
            self.assertTrue(file.is_relative_to(EVIDENCE/"thumbs"))
            self.assertEqual(digest(file.read_bytes()),p["sha256"])
            self.assertEqual(file.stat().st_size,p["bytes"])
            with Image.open(file) as image:
                self.assertEqual(list(image.size),p["dimensions"])
                self.assertLessEqual(max(image.size),360)
            self.assertIn("- **入库** · `"+row["id"]+"`",md)
        self.assertEqual(md.count("- **入库**"),len(self.registry["prints"]))
        self.assertNotIn("- [ ] ",md)
        self.assertEqual({file.name for file in (EVIDENCE/"thumbs").glob("*.webp")},
                         {row["id"]+".webp" for row in self.registry["prints"]})
        with Image.open(EVIDENCE/"contact-sheet.webp") as sheet:
            self.assertEqual(sheet.width,2400)

    def test_metadata_lock_matches_all_48_records(self):
        data = json.loads(LOCK.read_bytes())
        rows = data["prints"]
        self.assertEqual(data["schema"], "v18/prints-lock@1")
        self.assertEqual(len(rows), 48)
        self.assertEqual([row["id"] for row in rows], sorted({row["id"] for row in rows}))
        source = {row["id"]:row for row in self.registry["prints"]}
        for row in rows:
            self.assertEqual(set(row), {"id","group","title","imageUrl","originalSha256","sourceRights","license"})
            self.assertEqual(row, {key:source[row["id"]][key] for key in row})
            self.assertTrue(re.fullmatch(r"[0-9a-f]{64}", row["originalSha256"]))
            self.assertEqual(urlsplit(row["imageUrl"]).scheme, "https")
            self.assertIn(urlsplit(row["imageUrl"]).hostname, {"openaccess-cdn.clevelandart.org","iiif.micr.io"})

    def test_three_material_references_per_material(self):
        rows = self.registry["textureCandidates"]
        self.assertEqual(set(rows),{"paper-cotton","paper-laid","linen","kraft"})
        for group in rows.values():
            self.assertEqual(len({row["id"] for row in group}),3)
            for row in group:
                self.assertEqual(row["license"],"CC0-1.0")
                self.assertEqual(digest((ROOT/row["preview"]).read_bytes()),row["sha256"])

    def test_no_candidate_is_installed_in_site(self):
        self.assertFalse((ROOT/"site/public/v18/curated").exists())


if __name__ == "__main__":
    unittest.main()
