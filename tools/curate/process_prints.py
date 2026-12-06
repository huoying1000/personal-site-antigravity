"""Generate the metadata-only museum catalog and originals-preserving preview thumbnails."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
import numpy as np
from PIL import Image, ImageCms

from fetch_museum import GROUPS, REGISTRY, ROOT, digest, original_bytes, write

LABELS = {"study": "书房 · 文房清供", "flora": "花房 · 花鸟草木",
          "stars": "档案馆 · 星图", "objects": "长廊 · 器物"}
EVIDENCE = ROOT / "交付/V18_视觉验收/18.4-r1a"
CATALOG = ROOT / "交付/V18_素材候选/prints.md"
LOCK = CATALOG.with_name("prints.lock.json")


def open_original(row):
    raw = original_bytes(row)
    if digest(raw) != row["originalSha256"]:
        raise ValueError("Museum original checksum mismatch: " + row["id"])
    with Image.open(BytesIO(raw)) as image:
        # Preserve the same sRGB appearance when an official file embeds its own profile.
        profile = image.info.get("icc_profile")
        if profile:
            return ImageCms.profileToProfile(image, BytesIO(profile), ImageCms.createProfile("sRGB"), outputMode="RGB")
        return image.convert("RGB")


def compressed(image, side, minimum_side, budget, floor=75):
    for bound in dict.fromkeys((side, minimum_side)):
        resized = image.copy()
        resized.thumbnail((bound, bound), Image.Resampling.LANCZOS)
        for quality in range(85, floor-1, -1):
            buf = BytesIO()
            resized.save(buf, "WEBP", quality=quality, method=6)
            if buf.tell() <= budget:
                return buf.getvalue(), dict(dimensions=list(resized.size), quality=quality, bytes=buf.tell())
    raise ValueError(f"Cannot encode {side}px image within {budget} bytes")


def measure_color(original, content):
    """Compare decoded WebP against a same-size, lossless Lanczos reference."""
    rgb, lab = ImageCms.createProfile("sRGB"), ImageCms.createProfile("LAB")
    transform = ImageCms.buildTransform(rgb, lab, "RGB", "LAB")
    with Image.open(BytesIO(content)) as encoded:
        output = encoded.convert("RGB")
    reference = original.resize(output.size, Image.Resampling.LANCZOS)
    lossless = BytesIO()
    reference.save(lossless, "PNG")
    with Image.open(BytesIO(lossless.getvalue())) as png:
        a,b = [np.asarray(ImageCms.applyTransform(im,transform),dtype=np.int16)
               for im in (png,output)]
    for tile in (a,b):
        chroma = tile[:,:,1:]
        chroma[chroma>127] -= 256
    d = (a-b).astype(np.float64)
    d[:,:,0] *= 100/255
    return dict(deltaE=float(np.linalg.norm(d,axis=2).mean()),
                meanLabDeltaE=float(np.linalg.norm(d.mean(axis=(0,1)))),
                referenceSha256=digest(lossless.getvalue()))



def prepare_print(row):
    if row["usage"] != "wall":
        raise ValueError(f"Print is ineligible for full-frame preview: {row['id']}")
    image = open_original(row)
    records = []
    for width,floor,budget in ((1200,1080,160_000),(600,540,50_000)):
        content,meta = compressed(image,width,floor,budget)
        color = measure_color(image,content)
        records.append(dict(**meta,path=f"site/public/v18/curated/prints/{row['id']}-{width}.webp",
                            sha256=digest(content),originalSha256=row["originalSha256"],originalUrl=row["imageUrl"],
                            id=row["id"],crop=None,**color,accepted=color["deltaE"]<=3 and color["meanLabDeltaE"]<=1,content=content))
    return records


def prepare_wall(ledger):
    selected = ledger["wallSelection"]
    rows = [row for row in ledger["prints"] if row["id"] in selected]
    for group in GROUPS:
        if sum(row["group"]==group for row in rows) != 2:
            raise ValueError(f"{group} requires exactly two wall prints")
    if len(selected)!=8:
        raise ValueError("Wall preview requires eight prints")
    with ThreadPoolExecutor(max_workers=4) as pool:
        return [record for group in pool.map(prepare_print,rows) for record in group]


USAGE = {"wall":"整幅挂墙","detail":"局部特写","accent":"小尺寸点缀","excluded":"不建议用"}


def markdown_field(s):
    return str(s).replace("\n", " ").replace("|", r"\|")


def preview(row):
    if existing := row.get("preview"):
        canonical = (EVIDENCE / "thumbs" / (row["id"]+".webp")).relative_to(ROOT).as_posix()
        if existing["path"] == canonical:
            path = ROOT / canonical
            if path.is_file() and digest(path.read_bytes()) == existing["sha256"]:
                return existing
    raw, out = compressed(open_original(row), 360, 360, 43_000)
    path = EVIDENCE / "thumbs" / (row["id"]+".webp")
    write(path, raw)
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=digest(raw), **out)


def generate(minimum=12):
    ledger = json.loads(REGISTRY.read_bytes())
    rows = ledger["prints"]
    with ThreadPoolExecutor(max_workers=6) as pool:
        for row, result in zip(rows, pool.map(preview, rows)):
            row["preview"] = result
    lines = ["# V18 馆藏版画候选库", "",
             "48 件全部入库。库内登记元数据、官方原图地址和 SHA-256，预览缩略图仅供审阅。题注按馆方资料登记。克利夫兰馆藏标注 CC0，荷兰国立博物馆逐件核对公有领域标识。馆方标识、原图散列及缩略图证据见登记表。", "",
             "[打开 2400 px 总览](../V18_视觉验收/18.4-r1a/contact-sheet.webp) · [下载候选库清单](prints.lock.json) · [查看许可登记](../../tools/curate/registry.json)", ""]
    recommended = ledger.get("wallSelection", {})
    for group in GROUPS:
        subset = [row for row in rows if row["group"]==group]
        if len(subset) < minimum:
            raise ValueError(f"{group}: {len(subset)} verified candidates below {minimum}")
        lines += [f"## {LABELS[group]}（{len(subset)} 件）", ""]
        for row in subset:
            name = row["id"]+".webp"
            dims = " × ".join(map(str,row["originalDimensions"]))
            id = row["id"]
            title = markdown_field(row["title"])
            credit = markdown_field(row["license"]["attribution"])
            lines += [f"- **入库** · `{id}` · {title}",
                      f"  {credit} · 原图 {dims} px · [馆藏页]({row['pageUrl']})",
                      f"  ![{title}](../V18_视觉验收/18.4-r1a/thumbs/{name})",""]
            if "usage" in row:
                lines += [f"  **{USAGE[row['usage']]}** · {row['scene']} · {'、'.join(row['palettes'])}",
                          f"  {markdown_field(row['note'])}", ""]
    lines += [
        "## Gate 18 挂墙预览",
        "",
        "Antigravity 推荐、作者认可的 8 件整幅上墙。标为「不建议用」的 11 件保留登记，后续场景检索跳过。",
        "",
        "| 分组 | 推荐 ID | 推荐理由 |",
        "|---|---|---|",
        *[f"| {LABELS[row['group']]} | `{row['id']}` | {markdown_field(recommended[row['id']])} |"
          for row in rows if row["id"] in recommended],
        "",
    ]
    fields = ("id", "group", "title", "imageUrl", "originalSha256", "sourceRights", "license",
              "scene", "palettes", "usage", "note")
    catalog = {"schema": "v18/prints-lock@1", "prints": [
        {key: row[key] for key in fields if key in row} for row in sorted(rows, key=lambda row: row["id"])
    ]}
    write(LOCK, (json.dumps(catalog, ensure_ascii=False, indent=2) + "\n").encode())
    write(CATALOG,"\n".join(lines).encode())
    write(REGISTRY,(json.dumps(ledger,ensure_ascii=False,indent=2)+"\n").encode())
    return rows


if __name__ == "__main__":
    generate()
