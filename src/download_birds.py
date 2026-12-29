#!/usr/bin/env python3
"""
Build a bird library: for each of 100 species, a 10-second call (mp3) and a photo (jpg),
sorted into two top-level folders: Indian_Birds and Non_Indian_Birds.

Output layout
  Outputs/
    Indian_Birds/
      Common_Myna/ Common_Myna.mp3  Common_Myna.jpg  source.txt  source.json
      ...
    Non_Indian_Birds/
      Blue_Jay/ ...
    metadata.csv                      (credits for every sound and photo)

Pipeline
  1. Xeno-canto API v3  -> find + download a high-quality recording per species
  2. birdnetlib/BirdNET -> confirm the species is in it, find the best 3 s window
  3. librosa/soundfile  -> cut a 10 s mp3 centred on that window
  4. Wikipedia/Commons  -> download the species' lead photo + author/licence

Setup
  pip install birdnetlib tensorflow librosa resampy soundfile requests pillow
  (ffmpeg on PATH helps decode mp3)
  Free Xeno-canto key: https://xeno-canto.org/account
  export XENO_CANTO_API_KEY="your-key"

Run
  python download_birds.py     # safe to re-run: finished birds are skipped
  python build_ppt.py          # then build the two PowerPoint decks
"""
import csv
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
from io import BytesIO
from pathlib import Path

import librosa
import requests
import soundfile as sf
from PIL import Image
from birdnetlib import Recording
from birdnetlib.analyzer import Analyzer

API_URL = "https://xeno-canto.org/api/3/recordings"
OUT_DIR = Path("/home/ajai-krishna/work/raghav/Data/src/Outputs")
RAW_DIR = OUT_DIR / "_raw"
META_CSV = OUT_DIR / "metadata.csv"
WIKI_API = "https://en.wikipedia.org/w/api.php"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
IMAGE_WIDTH = 1600         # photo width requested from Wikipedia (px)

CLIP_SECONDS = 10          # length of final clip
MIN_LEN, MAX_LEN = 10, 60  # accepted source recording length (seconds)
MIN_CONF = 0.30            # BirdNET confidence threshold
TRIES_PER_SPECIES = 3      # recordings to try before giving up
PAUSE = 1.0                # polite delay between API calls (seconds)
# Xeno-canto blocks requests without a User-Agent (required since Nov 2026).
# Use something descriptive; add your contact so they can reach you if needed.
USER_AGENT = os.environ.get(
    "XC_USER_AGENT", "bird-clip-downloader/1.0 (personal project; contact: ajai.krishna@apu.edu.in)"
)
KEEP_RAW = False           # keep full-length downloads?

# (common name, scientific name). Move a species between lists to re-sort it.
# Border cases: a few "non-Indian" birds (e.g. Common Cuckoo, Common Swift, Eurasian Skylark)
# also visit India as migrants; they are listed as non-Indian because they are mainly European.
INDIAN = [
    ("Common Myna", "Acridotheres tristis"), ("House Crow", "Corvus splendens"),
    ("Large-billed Crow", "Corvus macrorhynchos"), ("Rock Pigeon", "Columba livia"),
    ("Spotted Dove", "Spilopelia chinensis"), ("Eurasian Collared Dove", "Streptopelia decaocto"),
    ("Rose-ringed Parakeet", "Psittacula krameri"), ("Common Tailorbird", "Orthotomus sutorius"),
    ("Oriental Magpie-Robin", "Copsychus saularis"), ("Asian Koel", "Eudynamys scolopaceus"),
    ("Greater Coucal", "Centropus sinensis"), ("Indian Peafowl", "Pavo cristatus"),
    ("Red-vented Bulbul", "Pycnonotus cafer"), ("Red-whiskered Bulbul", "Pycnonotus jocosus"),
    ("Purple Sunbird", "Cinnyris asiaticus"), ("Indian Robin", "Copsychus fulicatus"),
    ("White-throated Kingfisher", "Halcyon smyrnensis"), ("Common Kingfisher", "Alcedo atthis"),
    ("Indian Roller", "Coracias benghalensis"), ("Green Bee-eater", "Merops orientalis"),
    ("Eurasian Hoopoe", "Upupa epops"), ("Barn Owl", "Tyto alba"),
    ("Spotted Owlet", "Athene brama"), ("Brown Fish Owl", "Ketupa zeylonensis"),
    ("Indian Eagle-Owl", "Bubo bengalensis"), ("Black Kite", "Milvus migrans"),
    ("Brahminy Kite", "Haliastur indus"), ("Shikra", "Accipiter badius"),
    ("Barn Swallow", "Hirundo rustica"), ("House Sparrow", "Passer domesticus"),
    ("Baya Weaver", "Ploceus philippinus"), ("Scaly-breasted Munia", "Lonchura punctulata"),
    ("Common Iora", "Aegithina tiphia"), ("Indian Pitta", "Pitta brachyura"),
    ("Brown-headed Barbet", "Psilopogon zeylanicus"), ("Coppersmith Barbet", "Psilopogon haemacephalus"),
    ("Rufous Treepie", "Dendrocitta vagabunda"), ("Jungle Babbler", "Argya striata"),
    ("Ashy Prinia", "Prinia socialis"), ("Zitting Cisticola", "Cisticola juncidis"),
    ("Black Drongo", "Dicrurus macrocercus"), ("Greater Racket-tailed Drongo", "Dicrurus paradiseus"),
    ("Indian Paradise-Flycatcher", "Terpsiphone paradisi"), ("Verditer Flycatcher", "Eumyias thalassinus"),
    ("Malabar Whistling-Thrush", "Myophonus horsfieldii"), ("White-rumped Shama", "Copsychus malabaricus"),
    ("Black-hooded Oriole", "Oriolus xanthornus"), ("Common Hawk-Cuckoo", "Hierococcyx varius"),
    ("Pied Cuckoo", "Clamator jacobinus"), ("Red-wattled Lapwing", "Vanellus indicus"),
    ("White-breasted Waterhen", "Amaurornis phoenicurus"), ("Little Grebe", "Tachybaptus ruficollis"),
    ("Purple Swamphen", "Porphyrio porphyrio"), ("Grey Heron", "Ardea cinerea"),
    ("Sarus Crane", "Antigone antigone"), ("Great Hornbill", "Buceros bicornis"),
    ("Lesser Whistling-Duck", "Dendrocygna javanica"), ("Indian Spot-billed Duck", "Anas poecilorhyncha"),
    ("Crested Serpent-Eagle", "Spilornis cheela"), ("Common Sandpiper", "Actitis hypoleucos"),
    ("Black-winged Stilt", "Himantopus himantopus"), ("Common Kestrel", "Falco tinnunculus"),
    ("Peregrine Falcon", "Falco peregrinus"), ("Osprey", "Pandion haliaetus"),
]

NON_INDIAN = [
    ("Eurasian Blackbird", "Turdus merula"), ("European Robin", "Erithacus rubecula"),
    ("Song Thrush", "Turdus philomelos"), ("Great Tit", "Parus major"),
    ("Eurasian Blue Tit", "Cyanistes caeruleus"), ("Common Nightingale", "Luscinia megarhynchos"),
    ("Eurasian Wren", "Troglodytes troglodytes"), ("Northern Cardinal", "Cardinalis cardinalis"),
    ("American Robin", "Turdus migratorius"), ("Blue Jay", "Cyanocitta cristata"),
    ("Black-capped Chickadee", "Poecile atricapillus"), ("Mourning Dove", "Zenaida macroura"),
    ("Northern Mockingbird", "Mimus polyglottos"), ("Red-winged Blackbird", "Agelaius phoeniceus"),
    ("Common Loon", "Gavia immer"), ("Great Horned Owl", "Bubo virginianus"),
    ("Barred Owl", "Strix varia"), ("Tawny Owl", "Strix aluco"),
    ("Bald Eagle", "Haliaeetus leucocephalus"), ("Red-tailed Hawk", "Buteo jamaicensis"),
    ("Sandhill Crane", "Antigone canadensis"), ("Common Raven", "Corvus corax"),
    ("Eurasian Magpie", "Pica pica"), ("Eurasian Jay", "Garrulus glandarius"),
    ("Common Starling", "Sturnus vulgaris"), ("Eurasian Skylark", "Alauda arvensis"),
    ("Yellowhammer", "Emberiza citrinella"), ("Common Chaffinch", "Fringilla coelebs"),
    ("European Goldfinch", "Carduelis carduelis"), ("Common Cuckoo", "Cuculus canorus"),
    ("Common Swift", "Apus apus"), ("Wood Thrush", "Hylocichla mustelina"),
    ("Eastern Whip-poor-will", "Antrostomus vociferus"), ("Laughing Kookaburra", "Dacelo novaeguineae"),
    ("Australian Magpie", "Gymnorhina tibicen"), ("Galah", "Eolophus roseicapilla"),
]

REGIONS = {"Indian_Birds": INDIAN, "Non_Indian_Birds": NON_INDIAN}
assert len(INDIAN) + len(NON_INDIAN) == 100

MP3_RATES = {8000, 11025, 12000, 16000, 22050, 24000, 32000, 44100, 48000}


def safe_name(name: str) -> str:
    """'Black-capped Chickadee' -> 'Black-capped_Chickadee' (safe for folders/files)."""
    return re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")


def write_mp3(path: Path, y, sr: int):
    """Write mono audio as mp3. Use libsndfile; fall back to ffmpeg if unsupported."""
    try:
        sf.write(str(path), y, sr, format="MP3")
    except Exception:
        tmp = path.with_suffix(".tmp.wav")
        sf.write(str(tmp), y, sr)
        try:
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp),
                 "-codec:a", "libmp3lame", "-q:a", "2", str(path)],
                check=True,
            )
        finally:
            tmp.unlink(missing_ok=True)


def fix_url(u: str) -> str:
    return "https:" + u if u.startswith("//") else u


def seconds(length: str) -> float:
    """Convert Xeno-canto '1:23' style length to seconds."""
    total = 0.0
    for part in str(length).split(":"):
        total = total * 60 + float(part)
    return total


def xc_search(session, key, query):
    r = session.get(API_URL, params={"query": query, "key": key}, timeout=30)
    r.raise_for_status()
    data = r.json()
    if data.get("error"):
        raise RuntimeError(f"Xeno-canto error: {data}")
    return data.get("recordings", [])


def find_candidates(session, key, common, sci):
    genus, species = sci.split()[:2]
    queries = [
        f"gen:{genus} sp:{species} q:A",
        f'en:"{common}" q:A',            # fallback if taxonomy names differ
        f"gen:{genus} sp:{species} q:B",
    ]
    for q in queries:
        recs = xc_search(session, key, q)
        time.sleep(PAUSE)
        recs = [
            r for r in recs
            if r.get("file") and MIN_LEN <= seconds(r.get("length", "0:00")) <= MAX_LEN
        ]
        if recs:
            def rank(r):
                t = r.get("type", "").lower()
                return 0 if "song" in t else 1 if "call" in t else 2
            recs.sort(key=rank)
            return recs[:TRIES_PER_SPECIES]
    return []


def download(session, url, dest: Path):
    with session.get(fix_url(url), stream=True, timeout=60, allow_redirects=True) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(1 << 16):
                f.write(chunk)


def best_window(analyzer, path: Path, sci: str):
    """Return (start_time, confidence) of BirdNET's best hit for this species, or (None, 0)."""
    rec = Recording(analyzer, str(path), min_conf=MIN_CONF)
    rec.analyze()
    hits = [d for d in rec.detections if d["scientific_name"].lower() == sci.lower()]
    if not hits:
        return None, 0.0
    best = max(hits, key=lambda d: d["confidence"])
    return best["start_time"], best["confidence"]


def cut_clip(src: Path, start, dest: Path):
    y, sr = librosa.load(str(src), sr=None, mono=True)
    if sr not in MP3_RATES:  # mp3 only supports certain sample rates
        y = librosa.resample(y, orig_sr=sr, target_sr=44100)
        sr = 44100
    total = len(y) / sr
    if start is None:
        begin = 0.0
    else:
        begin = start - (CLIP_SECONDS - 3) / 2   # centre the 3 s BirdNET window
        begin = max(0.0, min(begin, total - CLIP_SECONDS))
    seg = y[int(begin * sr): int((begin + CLIP_SECONDS) * sr)]
    write_mp3(dest, seg, sr)
    return begin


def make_row(common, sci, clip_path, rec, verified, conf, begin):
    return {
        "common_name": common, "scientific_name": sci, "clip_file": clip_path.name,
        "xc_id": rec["id"], "type": rec.get("type", ""), "recordist": rec.get("rec", ""),
        "country": rec.get("cnt", ""), "license": fix_url(rec.get("lic", "")),
        "xc_url": fix_url(rec.get("url", "")), "source_length": rec.get("length", ""),
        "birdnet_verified": verified, "birdnet_confidence": round(conf, 3),
        "clip_start_s": round(begin, 2),
    }


def process_species(session, key, analyzer, common, sci, clip_path: Path):
    """Try up to TRIES_PER_SPECIES recordings. Prefer one BirdNET confirms;
    otherwise keep the first usable one (flagged unverified). Returns metadata row or None."""
    fallback = None  # (rec, tmp_clip, begin)
    tmp_clip = clip_path.with_suffix(".unverified.mp3")
    for rec in find_candidates(session, key, common, sci):
        raw = RAW_DIR / f"XC{rec['id']}{Path(rec.get('file-name', '')).suffix or '.mp3'}"
        try:
            download(session, rec["file"], raw)
            time.sleep(PAUSE)
            start, conf = best_window(analyzer, raw, sci)
            if start is not None:
                begin = cut_clip(raw, start, clip_path)
                tmp_clip.unlink(missing_ok=True)
                return make_row(common, sci, clip_path, rec, True, conf, begin)
            if fallback is None:
                fallback = (rec, cut_clip(raw, None, tmp_clip))
        except Exception as e:
            print(f"    recording XC{rec['id']} failed: {e}")
        finally:
            if not KEEP_RAW:
                raw.unlink(missing_ok=True)
    if fallback:
        rec, begin = fallback
        tmp_clip.replace(clip_path)
        return make_row(common, sci, clip_path, rec, False, 0.0, begin)
    return None


# ---------------------------------------------------------------- photos ----
def fetch_image(session, common, sci, dest: Path):
    """Download the species' lead photo from Wikipedia. Returns credit dict or None."""
    fname = thumb = None
    for title in (sci, common):  # scientific name first, English name as fallback
        r = session.get(WIKI_API, params={
            "action": "query", "titles": title, "redirects": 1, "prop": "pageimages",
            "piprop": "thumbnail|name", "pithumbsize": IMAGE_WIDTH,
            "format": "json", "formatversion": 2,
        }, timeout=30)
        r.raise_for_status()
        pages = r.json().get("query", {}).get("pages", [])
        page = pages[0] if pages else {}
        thumb = page.get("thumbnail", {}).get("source")
        fname = page.get("pageimage")
        time.sleep(PAUSE)
        if thumb and fname:
            break
    else:
        return None

    img = session.get(thumb, timeout=60)
    img.raise_for_status()
    Image.open(BytesIO(img.content)).convert("RGB").save(dest, "JPEG", quality=90)
    time.sleep(PAUSE)

    credit = {"credit": "Wikimedia Commons", "license": "",
              "page": "https://commons.wikimedia.org/wiki/File:" + fname.replace(" ", "_")}
    try:  # author + licence of the photo
        r = session.get(COMMONS_API, params={
            "action": "query", "titles": "File:" + fname, "prop": "imageinfo",
            "iiprop": "extmetadata", "format": "json", "formatversion": 2,
        }, timeout=30)
        meta = r.json()["query"]["pages"][0]["imageinfo"][0]["extmetadata"]
        clean = lambda k: html.unescape(re.sub(r"<[^>]+>", "", meta.get(k, {}).get("value", ""))).strip()
        credit["credit"] = clean("Artist") or credit["credit"]
        credit["license"] = clean("LicenseShortName")
        time.sleep(PAUSE)
    except Exception:
        pass
    return credit


# ------------------------------------------------- per-bird folder / info ----
def load_info(bird_dir: Path) -> dict:
    jf = bird_dir / "source.json"
    if jf.exists():
        return json.loads(jf.read_text(encoding="utf-8"))
    txt = bird_dir / "source.txt"      # folder made by the previous script version
    if txt.exists() and (bird_dir / f"{bird_dir.name}.mp3").exists():
        t = txt.read_text(encoding="utf-8")
        g = lambda pat: (re.search(pat, t) or [None, ""])[1].strip()
        return {"sound": {
            "xc_url": g(r"Xeno-canto: (.+)"), "recordist": g(r"Recordist: (.+)"),
            "license": g(r"License: (.+)"), "type": g(r"Type: (.*?)\s+\|"),
            "country": g(r"Country: (.+)"),
            "birdnet_verified": g(r"BirdNET verified: (\w+)") == "True",
        }}
    return {}


def save_info(bird_dir: Path, info: dict):
    (bird_dir / "source.json").write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
    s, im = info.get("sound", {}), info.get("image", {})
    (bird_dir / "source.txt").write_text(
        f"{info['common_name']} ({info['scientific_name']}) - {info['region']}\n\n"
        f"SOUND (Xeno-canto)\n  Link: {s.get('xc_url', '')}\n  Recordist: {s.get('recordist', '')}\n"
        f"  License: {s.get('license', '')}\n  Type: {s.get('type', '')} | Country: {s.get('country', '')}\n"
        f"  BirdNET verified: {s.get('birdnet_verified', '')}\n\n"
        f"PHOTO (Wikipedia / Wikimedia Commons)\n  Author: {im.get('credit', '')}\n"
        f"  License: {im.get('license', '')}\n  Page: {im.get('page', '')}\n",
        encoding="utf-8")


def adopt_old_folder(bird: str, bird_dir: Path):
    """Move a folder from the previous flat layout (Outputs/<bird>) into its region folder."""
    old = OUT_DIR / bird
    if old.is_dir() and not bird_dir.exists():
        bird_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(old), str(bird_dir))


def write_metadata_csv():
    fields = ["region", "common_name", "scientific_name", "mp3", "jpg", "xc_url", "recordist",
              "sound_license", "birdnet_verified", "birdnet_confidence", "photo_author",
              "photo_license", "photo_page"]
    with open(META_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for jf in sorted(OUT_DIR.glob("*/*/source.json")):
            i = json.loads(jf.read_text(encoding="utf-8"))
            s, im, d = i.get("sound", {}), i.get("image", {}), jf.parent
            mp3, jpg = d / f"{d.name}.mp3", d / f"{d.name}.jpg"
            w.writerow({
                "region": i.get("region", jf.parent.parent.name),
                "common_name": i.get("common_name", d.name), "scientific_name": i.get("scientific_name", ""),
                "mp3": mp3.relative_to(OUT_DIR) if mp3.exists() else "",
                "jpg": jpg.relative_to(OUT_DIR) if jpg.exists() else "",
                "xc_url": s.get("xc_url", ""), "recordist": s.get("recordist", ""),
                "sound_license": s.get("license", ""), "birdnet_verified": s.get("birdnet_verified", ""),
                "birdnet_confidence": s.get("birdnet_confidence", ""),
                "photo_author": im.get("credit", ""), "photo_license": im.get("license", ""),
                "photo_page": im.get("page", ""),
            })


SOUND_KEYS = ("xc_id", "type", "recordist", "country", "license", "xc_url", "source_length",
              "birdnet_verified", "birdnet_confidence", "clip_start_s")


def main():
    key = os.environ.get("XENO_CANTO_API_KEY")
    if not key:
        key_file = Path(__file__).with_name("xc_api_key.txt")
        if key_file.exists():
            key = key_file.read_text().strip()
    if not key:
        sys.exit("No key. Set XENO_CANTO_API_KEY or create xc_api_key.txt next to this script.")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print("Loading BirdNET model...")
    analyzer = Analyzer()
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    total = sum(len(v) for v in REGIONS.values())
    n = 0
    no_sound, no_photo = [], []

    for region, species in REGIONS.items():
        for common, sci in species:
            n += 1
            bird = safe_name(common)
            bird_dir = OUT_DIR / region / bird
            adopt_old_folder(bird, bird_dir)
            bird_dir.mkdir(parents=True, exist_ok=True)
            mp3, jpg = bird_dir / f"{bird}.mp3", bird_dir / f"{bird}.jpg"
            info = load_info(bird_dir)
            info.update(common_name=common, scientific_name=sci, region=region)
            print(f"[{n:3}/{total}] {region}: {common} ({sci})")

            if not mp3.exists():
                try:
                    row = process_species(session, key, analyzer, common, sci, mp3)
                except Exception as e:  # keep going on any per-species failure
                    print(f"    sound failed: {e}")
                    row = None
                if row:
                    info["sound"] = {k: row[k] for k in SOUND_KEYS}
                else:
                    no_sound.append(common)

            if not jpg.exists():
                try:
                    credit = fetch_image(session, common, sci, jpg)
                except Exception as e:
                    print(f"    photo failed: {e}")
                    credit = None
                if credit:
                    info["image"] = credit
                else:
                    no_photo.append(common)

            if mp3.exists() or jpg.exists():
                save_info(bird_dir, info)
            else:
                shutil.rmtree(bird_dir, ignore_errors=True)

    write_metadata_csv()
    try:
        RAW_DIR.rmdir()
    except OSError:
        pass

    print(f"\nDone. Missing sound: {len(no_sound)} | missing photo: {len(no_photo)}")
    if no_sound:
        print("No sound:", ", ".join(no_sound))
    if no_photo:
        print("No photo:", ", ".join(no_photo))
    print(f"Library in {OUT_DIR}/ - credits in {META_CSV}")
    print("Next: python build_ppt.py")


if __name__ == "__main__":
    main()