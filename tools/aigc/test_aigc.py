"""Run with python -m unittest discover -s tools/aigc -v."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

import gen_exlibris
import gen_paper_normals as normals
import gen_postmarks
import gen_prints
from ephemera_design import ticket
from _common import EVIDENCE, MANIFEST, PUBLIC, ROOT

SCRIPTS = (gen_prints, gen_exlibris, gen_postmarks)
EPHEMERA_EVIDENCE = ROOT / "交付/V18_视觉验收/18.4-r1b"


def hashes(root):
    return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
            for folder in (PUBLIC,EVIDENCE/"candidates",MANIFEST.parent)
            for p in (root/folder).rglob("*") if p.is_file()}


def normal_metrics(root=ROOT):
    values = {}
    for name,(_,_,seed) in normals.MATERIALS.items():
        path=root/PUBLIC/"normals"/(name+"-n.webp")
        with Image.open(path) as image:
            values[name]=normals.measure(normals.decoded(image),normals.field(name,seed))
    return values


class EditionTests(unittest.TestCase):
    def test_deterministic_rebuild(self):
        rows=json.loads((ROOT/MANIFEST).read_bytes())
        picks=[r["id"] for r in rows if r["params"].get("selected")]
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            for root in map(Path,(first,second)):
                gen_prints.generate(root,picks)
                for script in SCRIPTS[1:]:
                    script.generate(root)
            self.assertEqual(hashes(Path(first)),hashes(Path(second)))
            generated=json.loads((Path(first)/MANIFEST).read_bytes())
            self.assertEqual(generated,[row for row in rows if not row.get("retired")])

    def test_registry(self):
        manifest=json.loads((ROOT/MANIFEST).read_bytes())
        ids=[r["id"] for r in manifest]
        self.assertEqual(ids,sorted(set(ids)))
        outputs=set()
        for r in manifest:
            self.assertEqual(r["license"],"procedural-original")
            script=r["script"]
            self.assertEqual(r["scriptBlob"],subprocess.check_output(
                ["git","hash-object",script],cwd=ROOT,text=True).strip())
            self.assertGreaterEqual(r["seed"],0)
            for out in r["outputs"]:
                path=ROOT/out["path"]
                if r.get("retired"):
                    self.assertFalse(path.exists(),path)
                    continue
                self.assertNotIn(path,outputs)
                outputs.add(path)
                self.assertEqual(path.stat().st_size,out["bytes"])
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),out["sha256"])
        actual={p for folder in (PUBLIC,EVIDENCE/"candidates") for p in (ROOT/folder).rglob("*") if p.is_file()}
        self.assertEqual(outputs,actual)
        self.assertLessEqual(sum(p.stat().st_size for p in (ROOT/PUBLIC).rglob("*") if p.is_file()),1_500_000)

    def test_svg_and_source(self):
        for script in SCRIPTS:
            self.assertNotRegex(Path(script.__file__).read_text("utf8"),r"ImageDraw\.text|ImageFont|<text")
        for directory,count,box,slots,limit in (
            ("exlibris",12,"0 0 100 130",{"owner"},8000),
            ("postmarks",6,"0 0 220 100",{"place-top","place-bottom","date"},6000),
            ("stubs",4,None,{"title","no","date"},6000)):
            paths=list((ROOT/PUBLIC/directory).glob("*.svg"))
            self.assertEqual(len(paths),count)
            for p in paths:
                raw=p.read_text("utf8")
                self.assertLessEqual(p.stat().st_size,limit)
                self.assertNotRegex(raw.replace('xmlns="http://www.w3.org/2000/svg"',''),r"<text|<image|https?:|font-family")
                svg=ET.fromstring(raw)
                if directory=="stubs":
                    spec=ticket(1890+int(p.stem[-2:]))
                    self.assertEqual(svg.get("viewBox"),f'0 0 {spec["width"]} {spec["height"]}')
                    self.assertEqual(len([e for e in svg if e.get("data-cut")=="hole"]),6)
                else:
                    self.assertEqual(svg.get("viewBox"),box)
                self.assertEqual(svg.get("stroke"),"currentColor")
                self.assertEqual({e.get("data-slot") for e in svg.iter() if "data-slot" in e.attrib},slots)

    def test_normals(self):
        bounds={"paper-cotton":(2,4),"paper-laid":(2,4),"linen":(6,10),"kraft":(4,7)}
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            normals.generate(tmp)
            for name,m in normal_metrics(tmp).items():
                with self.subTest(name=name):
                    self.assertLessEqual(max(m["seamRows"],m["seamColumns"]),1.5)
                    self.assertLessEqual(m["errorDeg"],2)
                    self.assertTrue(bounds[name][0]<=m["slopeDeg"]<=bounds[name][1])
                    path=tmp/PUBLIC/"normals"/(name+"-n.webp")
                    self.assertLessEqual(path.stat().st_size,110000)
                    with Image.open(path) as im:
                        self.assertEqual(im.size,(512,512))
                    self.assertFalse((ROOT/PUBLIC/"normals"/path.name).exists())

    def test_prints(self):
        candidates=list((ROOT/EVIDENCE/"candidates").glob("*.webp"))
        live=list((ROOT/PUBLIC/"prints").glob("*.webp"))
        self.assertEqual(len(candidates),36)
        self.assertEqual(len(live),16)
        for p in candidates+live:
            with Image.open(p) as im:
                small=p.stem.endswith("-480")
                self.assertEqual(im.size,(480,600) if small else (960,1200))
                self.assertLessEqual(p.stat().st_size,28000 if small else 80000)
                # Pool similar antialiasing colors before applying the 1% area rule.
                sample=im.resize((160,200),Image.Resampling.NEAREST)
                indexed=sample.quantize(colors=32)
                palette=np.array(indexed.getpalette()).reshape(-1,3)
                groups=[]
                for count,index in sorted(indexed.getcolors(),reverse=True):
                    color=palette[index]
                    for group in groups:
                        if np.linalg.norm(color-group[0])<=36:
                            group[1]+=count
                            break
                    else:
                        groups.append([color,count])
                self.assertLessEqual(sum(n>=320 for _,n in groups),6,p.name)
                if "linocut" in p.name:
                    coverage=(np.asarray(sample).max(axis=2)<75).mean()
                    self.assertTrue(.35<=coverage<=.55,(p.name,coverage))

    def test_ephemera(self):
        report=json.loads((EPHEMERA_EVIDENCE/"renders.json").read_bytes())
        ocr=json.loads((EPHEMERA_EVIDENCE/"ocr.json").read_bytes())
        pairs=json.loads((EPHEMERA_EVIDENCE/"pairing.json").read_bytes())
        registered=json.loads((ROOT/"tools/curate/registry.json").read_bytes())["outputs"]
        assets=report["assets"]
        self.assertEqual(len(assets),14)
        self.assertEqual([sum(row["kind"]==kind for row in assets)
                          for kind in ("bookplate","postmark","ticket")],[6,4,4])
        self.assertEqual({row["id"] for row in assets},{row["id"] for row in ocr["items"]})
        self.assertEqual(sum(row["characters"] for row in ocr["items"]),0)
        self.assertEqual(len(pairs["pairs"]),14)
        self.assertEqual([row["zoom"] for row in pairs["details"]],[2,2,2])
        self.assertLessEqual(report["totalSiteBytes"],3_500_000)
        expected=report["encodingAttempts"][-1]
        self.assertIn((expected["quality"],expected["longEdge"]),((85,800),(75,800),(75,720)))
        self.assertEqual(assets,[row for row in registered if "/ephemera/" in row["path"]])
        for row,pair in zip(assets,pairs["pairs"]):
            with self.subTest(asset=row["id"]):
                self.assertEqual(pair["id"],row["id"])
                self.assertEqual(pair["svgSha256"],row["svgSha256"])
                self.assertEqual(pair["webpSha256"],row["sha256"])
                if row["kind"]!="ticket":
                    self.assertGreaterEqual(min(row[key]["rendered"] for key in ("contrast","rawContrast")),8.5)
                    for key in ("rawHighlights","highlights"):
                        values=row[key]
                        self.assertEqual(values["pixelsAtLeast250"],0)
                        self.assertLessEqual(values["peakChannel"],242)
                        self.assertLessEqual(values["diagonalMedianLumaDelta"],12)
                path=ROOT/row["path"]
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),row["sha256"])
                self.assertLessEqual(path.stat().st_size,80_000)
                self.assertEqual(row["originalSha256"],row["repeatSha256"])
                self.assertEqual(len(row["materials"]),3)
                with Image.open(path) as im:
                    self.assertEqual(im.mode,"RGBA")
                    self.assertEqual(max(im.size),expected["longEdge"])
                    alpha=im.getchannel("A")
                    self.assertEqual(alpha.getextrema(),(0,255))
                    x1,y1,x2,y2=alpha.getbbox()
                    self.assertTrue(0<x1<x2<im.width and 0<y1<y2<im.height)


if __name__=="__main__":
    unittest.main()
