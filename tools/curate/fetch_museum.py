"""Fetch only official open-access museum records and their print-resolution images."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(os.environ.get("V18_SOURCES", ROOT.parent / "v18-sources")) / "museum"
REGISTRY = Path(__file__).with_name("registry.json")
ALLOWED = {"openaccess-api.clevelandart.org", "openaccess-cdn.clevelandart.org",
           "id.rijksmuseum.nl", "iiif.micr.io"}
CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"
PDM = "https://creativecommons.org/publicdomain/mark/1.0/"

# Ordered by the selection sheet rather than by the museum API ranking.
GROUPS = {
    "study": (
        "cma:151976@4", "cma:151978@4", "cma:151988@3", "cma:151989@2", "cma:151989@4",
        "cma:126723", "rijks:200126294", "rijks:200284161", "rijks:200180468",
        "cma:679376", "cma:679377", "cma:133041",
    ),
    "flora": (
        "cma:151981@1", "cma:151982@4", "cma:151986@4", "cma:151987@4",
        "cma:123249", "rijks:200413562", "rijks:200136110", "rijks:200508811", "rijks:200510286",
        "cma:152492", "cma:132620", "cma:380082",
    ),
    "stars": (
        "rijks:200548786", "rijks:200719938", "rijks:200719943", "rijks:200719982",
        "rijks:200728674", "rijks:200728677", "rijks:200728678", "rijks:200728697",
        "rijks:200509161", "rijks:200728690", "rijks:200728694", "rijks:200907416",
    ),
    "objects": (
        "rijks:200147746", "rijks:200147757", "rijks:200191180", "rijks:200659181",
        "cma:159429", "cma:159431", "cma:159442", "cma:159438", "cma:159419",
        "cma:159417", "cma:159428", "cma:159444",
    ),
}



def digest(data):
    return sha256(data).hexdigest()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def download(url):
    if urlsplit(url).scheme != "https" or urlsplit(url).hostname not in ALLOWED:
        raise ValueError(f"Unapproved museum URL: {url}")
    req = Request(url, headers={"Accept": "application/ld+json, application/json, image/jpeg",
                                "User-Agent": "V18 open access collection review"})
    with urlopen(req, timeout=28) as response:
        if urlsplit(response.geturl()).hostname not in ALLOWED:
            raise ValueError("Museum response redirected off the approved hosts")
        data = response.read()
    return data


def cached(url, path):
    if path.is_file():
        return path.read_bytes()
    data = download(url)
    write(path, data)
    return data


def original_bytes(row):
    path = SOURCE / "originals" / row["original"]
    return path.read_bytes() if path.is_file() else download(row["imageUrl"])


def cleveland(meta, leaf=None):
    d = meta["data"]
    if d["share_license_status"] != "CC0":
        raise ValueError("The museum does not mark this object CC0")
    artists = [x["description"] for x in d["creators"] if x.get("use_in_caption")]
    photo = d["images"]["print"] if leaf is None else d["alternate_images"][leaf]["print"]
    return dict(institution="Cleveland Museum of Art", accession=d["accession_number"], title=d["title"] + (f" / 内页 · 馆方图档 {leaf+1:02}" if leaf is not None else ""),
                artist="; ".join(artists) or "Unknown", date=d["creation_date"], medium=d["technique"],
                pageUrl=d["url"], imageUrl=photo["url"], sourceRights=CC0)


def rijks(d):
    titles = [x["content"] for x in d["identified_by"] if x["type"] == "Name" and x.get("content")]
    accession = next(x["content"] for x in d["identified_by"] if x["type"] == "Identifier" and
                     any(t["id"].endswith("/300312355") for t in x.get("classified_as", [])))
    p = d["produced_by"]
    medium = sorted({n["@value"] for part in p["part"] for v in part.get("technique", [])
                     for n in v.get("notation", []) if isinstance(n, dict) and n.get("@language") == "en"})
    statements = [n["content"] for part in p["part"] for n in part.get("referred_to_by", [])
                  if n.get("language", [{}])[0].get("id", "").endswith("388277") and n.get("content")]
    artist = next((n.removeprefix("printmaker: ") for n in statements if n.startswith("printmaker: ")), "Unknown")
    if artist in {"anonymous", "unknown", "Unknown"}:
        credit = next((n for n in statements if n.startswith(("after design by ", "publisher: "))), None)
        if credit:
            artist += " (" + credit + ")"
    dates = p.get("timespan", [])
    dates = dates if isinstance(dates, list) else [dates]
    date = "; ".join(dict.fromkeys(next(v["content"] for v in x["identified_by"] if v.get("content")) for x in dates))
    image_url = page_url = source_rights = None
    for obj in (o for s in d["subject_of"] for o in s.get("digitally_carried_by", [])):
        for u in obj.get("access_point", []):
            url = u["id"]
            rights = [v.get("content") for v in obj.get("referred_to_by", [])]
            if "iiif.micr.io/" in url and url.endswith("/default.jpg") and (PDM in rights or CC0 in rights):
                image_url, source_rights = url, CC0 if CC0 in rights else PDM
            if "www.rijksmuseum.nl/" in url:
                page_url = url
    if not (image_url and page_url and source_rights):
        raise ValueError("No museum image with a public-domain statement")
    return dict(institution="Rijksmuseum", accession=accession, title=titles[0], artist=artist,
                date=date, medium="; ".join(medium) or "print", pageUrl=page_url, imageUrl=image_url,
                sourceRights=source_rights)


def fetch_one(group, source, key):
    key, _, leaf = key.partition("@")
    leaf = int(leaf) if leaf else None
    meta_url = f"https://openaccess-api.clevelandart.org/api/artworks/{key}" if source == "cma" else f"https://id.rijksmuseum.nl/{key}"
    record = json.loads(cached(meta_url, SOURCE / "metadata" / f"{source}-{key}.json"))
    m = cleveland(record, leaf) if source == "cma" else rijks(record)
    id = "print-" + source + "-" + re.sub(r"[^a-z0-9]+", "", m["accession"].lower())
    if leaf is not None:
        id += f"-p{leaf+1:02}"
    local = SOURCE / "originals" / f"{id}.jpg"
    data = original_bytes({"original":local.name, "imageUrl":m["imageUrl"]})
    with Image.open(BytesIO(data)) as image:
        size = list(image.size)
    if max(size) < 1600:
        raise ValueError(f"{id}: resolution {size} is below 1600")
    m.update(id=id, group=group, museumKey=key, museumImageIndex=leaf, metadataUrl=meta_url, original=local.name,
             originalDimensions=size, originalSha256=digest(data), originalBytes=len(data),
             license=dict(kind="CC0-1.0", source=m["institution"],
                          attribution=" · ".join(m[k] for k in ("artist","date","institution","accession")),
                          url=m["pageUrl"]))
    return m


def collect(groups=GROUPS):
    def run(item):
        group, value = item
        try:
            return fetch_one(group, *value.split(":")), None
        except (ValueError, OSError, KeyError, StopIteration) as error:
            return None, {"source": value, "error": str(error)}

    with ThreadPoolExecutor(max_workers=7) as pool:
        results = list(pool.map(run, ((group,value) for group,values in groups.items() for value in values)))
    return [row for row, error in results if row], [error for row,error in results if error]


def main():
    rows, errors = collect()
    existing = json.loads(REGISTRY.read_bytes()) if REGISTRY.exists() else {}
    # Keep the independent texture-review records if a museum download is repeated.
    existing.update(schema="v18/curated@1",prints=rows,rejected=errors)
    write(REGISTRY, (json.dumps(existing,
                                ensure_ascii=False,indent=2)+"\n").encode())
    for group in GROUPS:
        print(group,sum(row["group"]==group for row in rows))
    for error in errors:
        print(error)


if __name__ == "__main__":
    main()
