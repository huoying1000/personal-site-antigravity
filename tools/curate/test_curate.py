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
        self.assertEqual(sum(row["usage"]=="excluded" for row in rows),11)
        self.assertTrue(all(row["scene"] and row["palettes"] and row["note"] for row in rows))
        source = {row["id"]:row for row in self.registry["prints"]}
        for row in rows:
            self.assertEqual(set(row), {"id","group","title","imageUrl","originalSha256","sourceRights","license","scene","palettes","usage","note"})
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

    def test_only_validated_selected_outputs_are_installed(self):
        folder = ROOT/"site/public/v18/curated"
        records = self.registry.get("outputs", [])
        self.assertEqual({p.relative_to(ROOT).as_posix() for p in folder.rglob("*") if p.is_file()},
                         {row["path"] for row in records})
        picks = self.registry["wallSelection"]
        self.assertEqual(len(picks),8)
        for group in GROUPS:
            self.assertEqual(sum(row["id"] in picks for row in self.registry["prints"] if row["group"]==group),2)
        for row in records:
            path=ROOT/row["path"]
            self.assertEqual(digest(path.read_bytes()),row["sha256"])
            self.assertEqual(path.stat().st_size,row["bytes"])
            if "/prints/" in row["path"]:
                self.assertIn(row["id"],picks)
                self.assertIsNone(row["crop"])
                self.assertLessEqual(row["deltaE"],3)
                self.assertLessEqual(row["meanLabDeltaE"],1)
            elif "/textures/" in row["path"]:
                self.assertLessEqual(max(row["seamRatios"]),1.5)
                self.assertLessEqual(row["bytes"],160_000 if row["dimensions"][0]==1024 else 50_000)
                if row["slot"] in ("paper-laid","kraft"):
                    self.assertEqual(row["asset"],"Paper002" if row["slot"]=="paper-laid" else "Paper004")
                if row["slot"]=="paper-laid":
                    if row["map"]=="color":
                        self.assertNotIn("overlay",row)
                        self.assertEqual(row["colorTreatment"],"Official RGB; resize and WebP encoding only")
                    else:
                        overlay=row["overlay"]
                        self.assertEqual(overlay["kind"],"procedural laid-line overlay")
                        self.assertEqual((overlay["laidPitchMm"],overlay["chainPitchMm"]),(1,25))
                        self.assertLess(overlay["laidDepthMm"],overlay["chainDepthMm"])
        counts = {kind:sum(f"/{kind}/" in row["path"] for row in records) for kind in ("prints","textures")}
        self.assertIn(counts["prints"],(0,16))
        self.assertIn(counts["textures"],(0,24))
        total = sum(p.stat().st_size for base in (folder,folder.with_name("aigc")) for p in base.rglob("*") if p.is_file())
        self.assertLessEqual(total,3_500_000)


if __name__ == "__main__":
    unittest.main()
