"""Record eligible ambientCG and Poly Haven material references before artist selection."""
from io import BytesIO
import json
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from PIL import Image

from fetch_museum import REGISTRY, ROOT, digest, write
from process_prints import EVIDENCE

CHOICES = {
    "paper-cotton": (("Paper001","浅底细纤维，适合与原棉浆纸比较"),
                     ("Paper003","浅色并带折痕，需判断折痕是否抢画面"),
                     ("Paper006","暖米色纸面，核对实际纤维与纸厚观感")),
    "paper-laid": (("Paper006","纸面较平整，待核直纹可见性"),
                   ("Paper004","包装纸表面，暖灰构图下对照纵向纹理"),
                   ("Paper005","棕纸纤维对照，待核是否能呈现直纹纸")),
    "linen": (("rough_linen","馆方素材页标注 Rough Linen"),
              ("Fabric082A","细织纹作为亚麻近似对照"),
              ("Fabric061","粗织纹作为亚麻近似对照")),
    "kraft": (("Paper004","棕色包装纸"),
              ("Paper005","棕纸板，比较纤维颗粒及平坦程度"),
              ("Paper002","偏深纸色，比较暖暗时段层次")),
}


def get(url):
    with urlopen(Request(url, headers={"User-Agent":"V18 local material reference"}),timeout=30) as response:
        return response.read()


def candidate(id):
    if id == "rough_linen":
        icon="https://cdn.polyhaven.com/asset_img/thumbs/rough_linen.png?width=512"
        page="https://polyhaven.com/a/rough_linen"
        license="https://polyhaven.com/license"
        raw=get(icon)
    else:
        endpoint="https://ambientcg.com/api/v2/full_json?"+urlencode({"id":id})
        asset=next(a for a in json.loads(get(endpoint))["foundAssets"] if a["assetId"]==id)
        icon=asset["previewImage"]["512-PNG"]
        page=f"https://ambientcg.com/view?id={id}"
        license="https://ambientcg.com/license"
        raw=get(icon)
    with Image.open(BytesIO(raw)) as image:
        image.thumbnail((430,430),Image.Resampling.LANCZOS)
        out=BytesIO()
        image.convert("RGB").save(out,"WEBP",quality=86,method=6)
    preview=EVIDENCE / "texture-thumbs" / (id+".webp")
    write(preview,out.getvalue())
    return dict(id=id,url=page,sourceLicense=license,license="CC0-1.0",originalPreview=icon,
                preview=preview.relative_to(ROOT).as_posix(),sha256=digest(out.getvalue()))


def generate():
    ids=dict.fromkeys(n for group in CHOICES.values() for n,_ in group)
    with ThreadPoolExecutor(5) as pool:
        records=dict(zip(ids,pool.map(candidate,ids)))
    lines=["# V18 实拍材质候选","","每种由 Antigravity 选 1 款。以下为官方预览，选定后下载 2K Color、OpenGL Normal、Roughness，复核材质和无缝，再做两角度实物渲染。",""]
    for group,choices in CHOICES.items():
        lines.extend((f"## {group}",""))
        for id,reason in choices:
            row=records[id]
            lines.extend((f"- [ ] **{id}** · {reason}。 [官方素材页]({row['url']})",
                          f"  ![{id}](../V18_视觉验收/18.4-r1a/texture-thumbs/{id}.webp)",""))
    path=ROOT/"交付/V18_素材候选/textures.md"
    write(path,"\n".join(lines).encode())
    ledger=json.loads(REGISTRY.read_bytes())
    ledger["textureCandidates"]={group:[dict(records[id],note=note) for id,note in values]
                                 for group,values in CHOICES.items()}
    write(REGISTRY,(json.dumps(ledger,ensure_ascii=False,indent=2)+"\n").encode())


if __name__ == "__main__":
    generate()
