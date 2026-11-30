#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generates characters, portraits, flags and their localisation.

    common/characters/<TAG>.txt
    gfx/leaders/kernow/<id>.tga        placeholder portraits (real paintings,
                                       where they exist, come from
                                       tools/make_portraits.py and are kept)
    gfx/flags/<TAG>.tga               country flags (82x52)
    gfx/flags/<TAG>_<ideology>.tga    ideology variants
    interface/kernow_portraits.gfx
    localisation/english/kernow_characters_l_english.yml

Run: python3 tools/build_characters.py
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data.characters import CHARACTERS  # noqa: E402
from data.portraits import PORTRAITS  # noqa: E402
from data.tga import write_tga  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TAGS = ["ENG", "ROY", "SCO", "SCT", "IRE", "IRL", "ULS"]
FLAG_SIZE = (82, 52)
PORTRAIT_SIZE = (156, 210)

# political power price of each cabinet slot
ADVISOR_COST = {
    "political_advisor": 150,
    "army_chief": 100,
    "navy_chief": 100,
    "theorist": 100,
    "high_command": 100,
}

# cosmetic tags: a second name and flag for the same tag after a decisive focus
COSMETIC_FLAGS = {
    "ENG_commonwealth": ("ormond", (150, 26, 34), (240, 240, 240)),
    "ENG_protectorate": ("ormond", (90, 60, 40), (226, 190, 90)),
    "SCO_covenant_kingdom": ("covenanter", (28, 62, 130), (240, 240, 240)),
    "IRE_confederation": ("confederate", (26, 110, 62), (226, 190, 90)),
    "ULS_protestant_kingdom": ("ulster", (238, 236, 230), (150, 26, 34)),
    "SCT_kings_scotland": ("royalist_scot", (28, 62, 130), (176, 34, 44)),
}

COSMETIC_LOC = {
    "ENG_commonwealth": ("The Commonwealth of England", "the Commonwealth", "English"),
    "ENG_protectorate": ("The Protectorate", "the Protectorate", "English"),
    "SCO_covenant_kingdom": ("The Covenanted Kingdom", "the Covenanted Kingdom", "Scottish"),
    "IRE_confederation": ("The Confederation of Kilkenny", "the Confederation", "Irish"),
    "ULS_protestant_kingdom": ("The Protestant Kingdom", "the Protestant Kingdom", "Ulster"),
    "SCT_kings_scotland": ("The King's Scotland", "the King's Scotland", "Scottish"),
}

FLAG_SPECS = {
    "ENG": ("parliament", (214, 122, 32), (245, 238, 220)),
    "ROY": ("royalist", (150, 26, 34), (232, 196, 90)),
    "SCO": ("covenanter", (28, 62, 130), (240, 240, 240)),
    "SCT": ("royalist_scot", (28, 62, 130), (176, 34, 44)),
    "IRE": ("confederate", (26, 110, 62), (226, 190, 90)),
    "IRL": ("ormond", (238, 236, 230), (150, 26, 34)),
    "ULS": ("ulster", (238, 236, 230), (150, 26, 34)),
}


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def make_flag(tag, kind, bg, fg):
    w, h = FLAG_SIZE
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    if kind in ("covenanter", "royalist_scot"):
        d.line([(0, 0), (w, h)], fill=fg, width=6)
        d.line([(0, h), (w, 0)], fill=fg, width=6)
        if kind == "royalist_scot":
            d.rectangle([28, 18, 54, 34], outline=fg, width=3)
    elif kind == "parliament":
        d.rectangle([0, 18, w, 34], fill=fg)
        d.rectangle([0, 0, w, 6], fill=(40, 40, 40))
    elif kind == "royalist":
        d.rectangle([0, 26, w, 30], fill=fg)
        # three crowns in a rough fess
        for cx in (20, 41, 62):
            d.polygon([(cx - 8, 30), (cx + 8, 30), (cx + 6, 20), (cx + 2, 25),
                       (cx, 19), (cx - 2, 25), (cx - 6, 20)], fill=fg)
    elif kind == "confederate":
        # harp
        d.arc([24, 10, 58, 44], 200, 340, fill=fg, width=3)
        d.line([(28, 14), (28, 44)], fill=fg, width=3)
        d.line([(24, 20), (34, 26)], fill=fg, width=3)
        d.line([(24, 30), (34, 36)], fill=fg, width=3)
        d.line([(24, 40), (34, 46)], fill=fg, width=3)
        d.line([(54, 16), (54, 44)], fill=fg, width=3)
    elif kind == "ormond":
        d.rectangle([0, 22, w, 30], fill=fg)
        d.rectangle([38, 0, 44, h], fill=fg)
    elif kind == "ulster":
        d.line([(0, 0), (w, h)], fill=fg, width=5)
        d.line([(0, h), (w, 0)], fill=fg, width=5)
        d.rectangle([0, 0, 26, 18], fill=(28, 62, 130))
    return img


def make_portrait(cid, name, seed):
    w, h = PORTRAIT_SIZE
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    # period-ish backdrop
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=(int(52 + 40 * t), int(46 + 34 * t), int(38 + 26 * t)))
    cx = w // 2
    # shoulders
    d.ellipse([cx - 62, 120, cx + 62, 250], fill=(30, 28, 26))
    # ruff / collar
    d.ellipse([cx - 34, 96, cx + 34, 140], fill=(196, 190, 176))
    # head
    d.ellipse([cx - 30, 52, cx + 30, 124], fill=(188, 152, 118))
    # hair
    d.arc([cx - 34, 44, cx + 34, 108], 180, 360, fill=(60, 44, 32), width=12)
    # a little variety by seed
    if seed % 3 == 0:
        d.rectangle([cx - 34, 30, cx + 34, 44], fill=(24, 24, 24))  # hat
    if seed % 4 == 1:
        d.polygon([(cx - 20, 140), (cx + 20, 140), (cx, 120)], fill=(230, 226, 214))
    # initials
    initials = "".join(p[0] for p in name.replace(",", " ").split() if p[0].isupper())[:3]
    f = font(22)
    tw = d.textlength(initials, font=f)
    d.text((cx - tw / 2, 180), initials, font=f, fill=(226, 210, 170))
    # vignette border
    d.rectangle([0, 0, w - 1, h - 1], outline=(90, 74, 50), width=2)
    return img


def main():
    os.makedirs(os.path.join(ROOT, "common", "characters"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "gfx", "leaders", "kernow"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "gfx", "flags"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "interface"), exist_ok=True)

    # ------------------------------------------------------------------ flags
    for tag in TAGS:
        kind, bg, fg = FLAG_SPECS[tag]
        img = make_flag(tag, kind, bg, fg)
        write_tga(img, os.path.join(ROOT, "gfx", "flags", f"{tag}.tga"))
        for ideol in ("absolutist_royalist", "moderate_parliamentarian",
                      "radical_parliamentarian", "covenanter", "catholic_confederate"):
            write_tga(img, os.path.join(ROOT, "gfx", "flags", f"{tag}_{ideol}.tga"))

    # -------------------------------------------------------- cosmetic flags
    for ctag, (kind, bg, fg) in COSMETIC_FLAGS.items():
        img = make_flag(ctag, kind, bg, fg)
        write_tga(img, os.path.join(ROOT, "gfx", "flags", f"{ctag}.tga"))
        for ideol in ("absolutist_royalist", "moderate_parliamentarian",
                      "radical_parliamentarian", "covenanter", "catholic_confederate"):
            write_tga(img, os.path.join(ROOT, "gfx", "flags", f"{ctag}_{ideol}.tga"))

    # -------------------------------------------------------------- portraits
    sprites = []
    loc = ['l_english:']
    for i, c in enumerate(CHARACTERS):
        fn = f"{c['id']}.tga"
        seed = sum(ord(ch) * (j + 1) for j, ch in enumerate(c["id"]))
        if c["id"] not in PORTRAITS:
            # a real painting lives here; tools/make_portraits.py owns the file
            write_tga(make_portrait(c["id"], c["name"], seed),
                      os.path.join(ROOT, "gfx", "leaders", "kernow", fn))
        sprites.append(
            f'\tspriteType = {{\n\t\tname = "GFX_portrait_{c["id"]}"\n'
            f'\t\ttexturefile = "gfx/leaders/kernow/{fn}"\n\t}}')
        loc.append(f' {c["id"]}:0 "{c["name"]}"')

    with open(os.path.join(ROOT, "interface", "kernow_portraits.gfx"), "w") as f:
        f.write("spriteTypes = {\n" + "\n".join(sprites) + "\n}\n")

    # ------------------------------------------------------------- characters
    by_tag = {t: [] for t in TAGS}
    for c in CHARACTERS:
        by_tag[c["tag"]].append(c)

    for tag, chars in by_tag.items():
        lines = ["characters = {"]
        for c in chars:
            lines.append(f"\t{c['id']} = {{")
            lines.append(f"\t\tname = {c['id']}")
            lines.append("\t\tportraits = {")
            lines.append(f"\t\t\tcivilian = {{ large = GFX_portrait_{c['id']} }}")
            lines.append(f"\t\t\tarmy = {{ large = GFX_portrait_{c['id']} }}")
            lines.append(f"\t\t\tnavy = {{ large = GFX_portrait_{c['id']} }}")
            lines.append("\t\t}")
            if "leader" in c["roles"]:
                lines.append("\t\tcountry_leader = {")
                lines.append(f"\t\t\tideology = {c['ideology']}")
                if c.get("expire"):
                    lines.append(f'\t\t\texpire = "{c["expire"]}"')
                lines.append("\t\t}")
            if "general" in c["roles"]:
                s, a, de, p, l = c["skills"]
                lines.append("\t\tcorps_commander = {")
                lines.append(f"\t\t\tskill = {s}")
                lines.append(f"\t\t\tattack_skill = {a}")
                lines.append(f"\t\t\tdefense_skill = {de}")
                lines.append(f"\t\t\tplanning_skill = {p}")
                lines.append(f"\t\t\tlogistics_skill = {l}")
                if c.get("traits"):
                    lines.append(f"\t\t\ttraits = {{ {' '.join(c['traits'])} }}")
                lines.append("\t\t}")
            if ("advisor" in c["roles"] and "leader" not in c["roles"]
                    and c.get("advisor_slot")):
                cost = ADVISOR_COST.get(c["advisor_slot"], 100)
                lines.append("\t\tadvisor = {")
                lines.append(f"\t\t\tslot = {c['advisor_slot']}")
                lines.append(f"\t\t\tidea_token = {c['id']}_advisor")
                lines.append(f"\t\t\ttraits = {{ {c['advisor_trait']} }}")
                lines.append(f"\t\t\tcost = {cost}")
                lines.append("\t\t}")
            if "admiral" in c["roles"]:
                s, a, de, p, l = c["skills"]
                lines.append("\t\tnavy_leader = {")
                lines.append(f"\t\t\tskill = {s}")
                lines.append(f"\t\t\tattack_skill = {a}")
                lines.append(f"\t\t\tdefense_skill = {de}")
                lines.append(f"\t\t\tplanning_skill = {p}")
                lines.append(f"\t\t\tcoordination_skill = {l}")
                if c.get("traits"):
                    lines.append(f"\t\t\ttraits = {{ {' '.join(c['traits'])} }}")
                lines.append("\t\t}")
            lines.append("\t}")
        lines.append("}")
        with open(os.path.join(ROOT, "common", "characters", f"{tag}.txt"), "w") as f:
            f.write("\n".join(lines) + "\n")

    with open(os.path.join(ROOT, "localisation", "english",
                           "kernow_characters_l_english.yml"), "w", encoding="utf-8-sig") as f:
        f.write("\n".join(loc) + "\n")

    cloc = ["l_english:"]
    for ctag, (name, definite, adj) in COSMETIC_LOC.items():
        cloc.append(f' {ctag}:0 "{name}"')
        cloc.append(f' {ctag}_DEF:0 "{definite}"')
        cloc.append(f' {ctag}_ADJ:0 "{adj}"')
    with open(os.path.join(ROOT, "localisation", "english",
                           "kernow_cosmetic_l_english.yml"), "w", encoding="utf-8-sig") as f:
        f.write("\n".join(cloc) + "\n")

    print(f"flags: {len(TAGS)} (+ ideology variants)")
    print(f"characters: {len(CHARACTERS)} across {len(TAGS)} tags")
    print(f"portraits: {len(CHARACTERS)}")
    print(f"cosmetic tags: {len(COSMETIC_FLAGS)}")


if __name__ == "__main__":
    main()
