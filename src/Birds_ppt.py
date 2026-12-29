#!/usr/bin/env python3
"""
Build two PowerPoint decks from the bird library made by download_birds.py:

    Outputs/Indian_Birds.pptx        (every bird in Outputs/Indian_Birds/)
    Outputs/Non_Indian_Birds.pptx    (every bird in Outputs/Non_Indian_Birds/)

One slide per bird. The call (mp3) is embedded in the slide and the bird photo is laid
over it, so in slideshow mode you click the photo to hear the call. Name, scientific
name and photo/sound credits sit in a caption strip under the photo.

Setup:  pip install python-pptx pillow
Run:    python build_ppt.py                  # uses ROOT below
        python build_ppt.py /path/to/Outputs
"""
import json
import re
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/ajai-krishna/work/raghav/Data/src/Outputs")
DECKS = [("Indian_Birds", "Indian Birds"), ("Non_Indian_Birds", "Non-Indian Birds")]

SLIDE_W, SLIDE_H = Inches(13.333), Inches(7.5)
PHOTO_H = Inches(6.2)
POSTER_PX = (2000, 930)            # same aspect as 13.333 x 6.2 in, so photos are not stretched
BG = RGBColor(0x12, 0x16, 0x14)
FG = RGBColor(0xF2, 0xF5, 0xF0)
MUTED = RGBColor(0xA9, 0xB5, 0xAD)
ACCENT = RGBColor(0x7F, 0xD6, 0xA6)

# True = store the call as a native PowerPoint "audio" object (what PowerPoint itself writes).
# If PowerPoint ever complains about a file, set False to fall back to python-pptx's plain media type.
NATIVE_AUDIO = True


# ------------------------------------------------------------------ helpers --
def make_poster(jpg: Path | None, label: str) -> bytes:
    """Photo fitted inside a 16:~7.4 frame, on a blurred copy of itself (nothing is cropped)."""
    W, H = POSTER_PX
    if jpg is None:
        canvas = Image.new("RGB", (W, H), (30, 38, 34))
        d = ImageDraw.Draw(canvas)
        try:
            from PIL import ImageFont
            font = ImageFont.load_default(size=60)
        except Exception:
            font = None
        d.text((W // 2, H // 2), f"{label}\n(no photo found)", fill=(169, 181, 173),
               anchor="mm", align="center", font=font)
    else:
        im = Image.open(jpg).convert("RGB")
        canvas = ImageOps.fit(im, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
        canvas = ImageEnhance.Brightness(canvas).enhance(0.45)
        fg = ImageOps.contain(im, (W, H), Image.LANCZOS)
        canvas.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    buf = BytesIO()
    canvas.save(buf, "JPEG", quality=88)
    return buf.getvalue()


def short_license(lic: str) -> str:
    m = re.search(r"licenses/([a-z\-]+)/([\d.]+)", lic or "")
    return f"CC {m.group(1).upper()} {m.group(2)}" if m else (lic or "")


def clip(text: str, n: int) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def credit_line(info: dict) -> str:
    parts = []
    im, snd = info.get("image", {}), info.get("sound", {})
    if im:
        lic = f" ({im['license']})" if im.get("license") else ""
        parts.append(f"Photo: {clip(im.get('credit', ''), 45)}{lic}, Wikimedia Commons")
    if snd:
        xc = re.search(r"xeno-canto\.org/(\d+)", snd.get("xc_url", ""))
        ref = f"xeno-canto XC{xc.group(1)}" if xc else "xeno-canto"
        lic = short_license(snd.get("license", ""))
        parts.append(f"Sound: {clip(snd.get('recordist', ''), 35)}, {ref}" + (f" ({lic})" if lic else ""))
    return "   |   ".join(parts)


def add_text(slide, text, left, top, width, height, size, color, bold=False, italic=False,
             align=PP_ALIGN.LEFT, name=None):
    box = slide.shapes.add_textbox(left, top, width, height)
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size, run.font.bold, run.font.italic = Pt(size), bold, italic
    run.font.color.rgb = color
    return box


def set_background(slide):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG


def make_native_audio(slide, shape):
    """python-pptx stores media as <a:videoFile>; PowerPoint's own audio uses <a:audioFile>."""
    nv = shape._element.nvPicPr.nvPr
    vf = nv.find(qn("a:videoFile"))
    if vf is None:
        return
    rel = slide.part.rels[vf.get(qn("r:link"))]
    rel._reltype = RT.AUDIO
    rel.__dict__.pop("reltype", None)      # drop python-pptx's cached value
    vf.tag = qn("a:audioFile")


# ------------------------------------------------------------------- slides --
def title_slide(prs, title, count):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(s)
    bar = s.shapes.add_shape(1, Inches(0.9), Inches(2.55), Inches(1.2), Inches(0.09))  # 1 = rectangle
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    add_text(s, title, Inches(0.9), Inches(2.8), Inches(11.5), Inches(1.3), 54, FG, bold=True, name="Title")
    add_text(s, f"Calls and faces  ·  {count} species", Inches(0.9), Inches(4.15), Inches(11.5),
             Inches(0.5), 24, MUTED, name="Subtitle")
    # add_text(s, "Slideshow mode: click a bird’s photo to hear its call.", Inches(0.9), Inches(5.0),
    #          Inches(11.5), Inches(0.4), 16, ACCENT, name="Hint")


def bird_slide(prs, folder: Path):
    info_file = folder / "source.json"
    info = json.loads(info_file.read_text(encoding="utf-8")) if info_file.exists() else {}
    name = info.get("common_name") or folder.name.replace("_", " ")
    sci = info.get("scientific_name", "")
    mp3, jpg = folder / f"{folder.name}.mp3", folder / f"{folder.name}.jpg"
    has_mp3, has_jpg = mp3.exists(), jpg.exists()
    if not (has_mp3 or has_jpg):
        return False

    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(s)
    poster = BytesIO(make_poster(jpg if has_jpg else None, name))

    if has_mp3:   # audio first, photo is its poster frame = photo overlays the sound
        shape = s.shapes.add_movie(str(mp3), 0, 0, SLIDE_W, PHOTO_H,
                                   poster_frame_image=poster, mime_type="audio/mpeg")
        if NATIVE_AUDIO:
            make_native_audio(s, shape)
        shape.name = f"{name} call (click to play)"
    else:
        shape = s.shapes.add_picture(poster, 0, 0, SLIDE_W, PHOTO_H)
        shape.name = f"{name} photo"
    shape._element.nvPicPr.cNvPr.set("descr", f"Photo of {name}" + (" - click to play its call" if has_mp3 else ""))

    add_text(s, name, Inches(0.6), Inches(6.27), Inches(8.4), Inches(0.5), 32, FG, bold=True, name="Bird name")
    add_text(s, sci, Inches(0.6), Inches(6.78), Inches(8.4), Inches(0.32), 16, MUTED, italic=True,
             name="Scientific name")
    # add_text(s, "▶  Click the photo to hear the call" if has_mp3 else "No recording available",
    #          Inches(8.6), Inches(6.4), Inches(4.13), Inches(0.35), 14, ACCENT if has_mp3 else MUTED,
    #          align=PP_ALIGN.RIGHT, name="Hint")
    add_text(s, clip(credit_line(info), 165), Inches(0.6), Inches(7.15), Inches(12.13), Inches(0.22), 9,
             MUTED, name="Credits")
    return True


def build_deck(region_dir: Path, title: str, out: Path):
    folders = sorted(p for p in region_dir.iterdir() if p.is_dir() and not p.name.startswith("_"))
    prs = Presentation()
    prs.slide_width, prs.slide_height = SLIDE_W, SLIDE_H
    prs.core_properties.title = title
    title_slide(prs, title, len(folders))
    added, no_sound, no_photo = 0, [], []
    for f in folders:
        if bird_slide(prs, f):
            added += 1
            no_sound += [] if (f / f"{f.name}.mp3").exists() else [f.name]
            no_photo += [] if (f / f"{f.name}.jpg").exists() else [f.name]
        else:
            print(f"  skipped (empty folder): {f.name}")
    # the title slide said len(folders); fix it if some were empty
    if added != len(folders):
        prs.slides[0].shapes[2].text_frame.paragraphs[0].runs[0].text = f"Calls and faces  ·  {added} species"
    prs.save(out)
    print(f"{out.name}: {added} bird slides"
          + (f" | no sound: {', '.join(no_sound)}" if no_sound else "")
          + (f" | no photo: {', '.join(no_photo)}" if no_photo else ""))


def main():
    for folder, title in DECKS:
        d = ROOT / folder
        if not d.is_dir():
            print(f"Missing folder {d} - run download_birds.py first.")
            continue
        build_deck(d, title, ROOT / f"{folder}.pptx")


if __name__ == "__main__":
    main()