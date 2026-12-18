#!/usr/bin/env python3
"""Drawings of the hand-checked families (s07 gallery "Every family we checked by hand").

Each card of the s07 gallery (src/sections/s07/FamilyGallery.astro) shows the drawing its family was written for:
the `cartoon` column of reports/review/family_review.csv (a file id, read by p3_update.py into
src/data/family_review.json as `drawing`). Four of those drawings already ship (649, 659, 774, 783); this script adds
the others, so the user's request for drawings in the gallery overrides AGENTS §2.5 ("only the 22 study drawings").

For every distinct `cartoon` id of the worksheet that src/data/drawings.json does not hold yet, it:
  - reads data/raw/course/images/<id>.jpg (the course ZIP unpacked by src/scripts/prepare_course_data.py; not in Git),
  - applies the EXIF orientation, resizes to 480 px wide (LANCZOS, aspect kept, never upscaled), keeps mode L or RGB
    (any other mode is converted to RGB), and writes a JPEG (quality 85, optimised, no EXIF or ICC metadata; the
    sources' profiles are sRGB or plain grey ones, and the v1 drawings carry none either) to src/assets/cartoons/<id>.jpg;
  - adds {"alt", "file", "h", "official_contest", "uniform": false, "w"} to src/data/drawings.json. `alt` comes from
    ALT below, one plain sentence per drawing describing the scene only, written from the drawing itself and its scene
    description in reports/ch3_extension/image/descriptions.csv (591 has none). `official_contest` is the `official`
    column of reports/ch3_extension/contests.csv (the credit "Contest N", AGENTS §6), never the file id.
An id already in drawings.json is left as it is (if its JPEG is missing and the id is one of ALT, only the JPEG is
rebuilt, and its size must match the entry). drawings.json is re-dumped with export_data.py's compact serializer
(dumps_compact), so the existing entries stay byte-identical. A second run changes nothing.

NOTE: export_data.py (the v1 converter) rebuilds drawings.json with its own 24 drawings only and deletes every other
JPEG in src/assets/cartoons/, so re-run this script after it.

Inputs (repository root): reports/review/family_review.csv, reports/ch3_extension/contests.csv,
data/raw/course/images/<id>.jpg, website/src/data/drawings.json.
Outputs: website/src/assets/cartoons/<id>.jpg (new ids only), website/src/data/drawings.json.

Standard library + Pillow; run from anywhere with the system Python:
    python3 -I website/scripts/review_drawings.py            # writes what is missing
    python3 -I website/scripts/review_drawings.py --check    # writes nothing; exit 1 if something is missing
Exit 0 OK, 1 failure (nothing is written) or, with --check, stale outputs.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit('review_drawings.py: Pillow is missing (install python3-pil or `pip install pillow`)')

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / 'website'
REVIEW_CSV = ROOT / 'reports/review/family_review.csv'
CONTESTS_CSV = ROOT / 'reports/ch3_extension/contests.csv'
IMAGES = ROOT / 'data/raw/course/images'
CARTOONS = WEB / 'src/assets/cartoons'
DRAWINGS = WEB / 'src/data/drawings.json'
WIDTH = 480
QUALITY = 85

# One plain sentence per drawing: the scene only, no joke and no interpretation (style of drawings.json).
ALT = {
    520: 'A therapist with a notepad sits in an armchair facing a couch on which lies only a banana peel.',
    540: 'A doctor listens with a stethoscope to a large safe sitting on an examination table.',
    542: 'Outside some Tudor houses, two gentlemen in period dress look at a woman wearing an enormous ruff collar.',
    573: 'A man in a hospital bed wears a two-can headband whose tubes run into his arms, while a woman glares at him.',
    581: 'On a mountain top, a man holding two stone tablets looks up at a giant hand in the clouds holding a small sweater.',
    582: 'Two cyclists, each talking on a phone, ride a tandem bicycle so long that they are far apart.',
    591: 'In an office, a bearded man in an armchair holds a bath brush and a sponge beside a man in a steaming bathtub.',
    612: 'At a crime scene, police stand by a row of body outlines that shrink from a person through ape-like figures to a fish.',
    613: 'In an interrogation room, an officer leans towards a suspect while another, in a clown wig and nose, holds a balloon animal.',
    662: 'At a wedding, the couple before the officiant are dressed as Vikings, between bridesmaids and groomsmen in formal wear.',
    689: 'A knight in armour on a horse, with a car door skewered on his lance, faces a police officer writing in a notepad.',
    717: 'A couple on a sofa in a city apartment look at a giraffe whose head and neck stick up through a hole in the floor.',
    741: 'On a hillside at night, a couple holding glasses of wine look up at a moon drawn as a winking smiley face.',
    742: "In an art museum, a man in a chef's hat grills burgers on a barbecue while a boy waits with a plate.",
    824: 'In the undergrowth, a snake faces a shelled creature, part tortoise and part snake, that flicks a forked tongue at it.',
    840: 'In a laundry room, a woman and her cat look at a man lying on an ironing board, head hanging off the end, holding an iron.',
    873: 'A doctor with a clipboard examines a patient: a giant potato with a face, a moustache and a bowler hat.',
    882: 'In the desert, two cowboys by their horses watch a third cowboy swing his legs over a gymnastics pommel horse.',
}


def fail(msg: str) -> None:
    sys.exit(f'review_drawings.py: FAIL {msg} (nothing written)')


def dumps_compact(obj) -> str:  # identical to export_data.py dumps_compact
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), sort_keys=True, allow_nan=False) + '\n'


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        fail(f'{path.relative_to(ROOT)} not found')
    with path.open(encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def official_numbers() -> dict[int, int]:
    out: dict[int, int] = {}
    for r in read_csv(CONTESTS_CSV):
        cid = int(r['cartoon'])
        if cid in out:
            fail(f'{CONTESTS_CSV.relative_to(ROOT)}: cartoon {cid} appears twice')
        if str(r.get('official', '')).strip().isdigit():
            out[cid] = int(r['official'])
    return out


def render(cid: int) -> tuple[bytes, int, int]:
    """The 480 px JPEG of drawing `cid` and its width and height."""
    src = IMAGES / f'{cid}.jpg'
    if not src.exists():
        fail(f'{src.relative_to(ROOT)} not found (unpack the course ZIP with src/scripts/prepare_course_data.py)')
    with Image.open(src) as im:
        im.load()
        im = ImageOps.exif_transpose(im)
    if im.mode not in ('L', 'RGB'):
        im = im.convert('RGB')
    if im.width > WIDTH:
        im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.Resampling.LANCZOS)
    im.info = {}  # carry no EXIF, ICC or other metadata over from the source
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=QUALITY, optimize=True)
    data = buf.getvalue()
    with Image.open(io.BytesIO(data)) as chk:
        if 'exif' in chk.info or 'icc_profile' in chk.info or chk.size != im.size:
            fail(f'drawing {cid}: the written JPEG still carries metadata or changed size')
    return data, im.width, im.height


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n', 1)[0])
    ap.add_argument('--check', action='store_true', help='write nothing; exit 1 if an output is missing or stale')
    check = ap.parse_args().check

    ids = sorted({int(r['cartoon']) for r in read_csv(REVIEW_CSV)})
    if not ids:
        fail(f'{REVIEW_CSV.relative_to(ROOT)} has no rows')
    stale = sorted(set(ALT) - set(ids))
    if stale:
        fail(f'ALT has ids that are not in {REVIEW_CSV.relative_to(ROOT)}: {stale}')
    official = official_numbers()
    raw = DRAWINGS.read_text(encoding='utf-8')
    drawings = json.loads(raw)
    if dumps_compact(drawings) != raw:
        fail(f'{DRAWINGS.relative_to(ROOT)} is not in export_data.py\'s compact format; re-dumping it would change other entries')

    files: dict[Path, bytes] = {}
    added = []
    for cid in ids:
        key, jpg = str(cid), CARTOONS / f'{cid}.jpg'
        if official.get(cid) is None:
            fail(f'drawing {cid}: no official contest number in {CONTESTS_CSV.relative_to(ROOT)}')
        entry = drawings.get(key)
        if entry is not None:
            if entry.get('official_contest') != official[cid]:
                fail(f'drawing {cid}: drawings.json says contest {entry.get("official_contest")}, contests.csv says {official[cid]}')
            if jpg.exists():
                continue
            if cid not in ALT:
                fail(f'drawing {cid} is in drawings.json but {jpg.relative_to(ROOT)} is missing (re-run export_data.py)')
            data, w, h = render(cid)
            if (w, h) != (entry['w'], entry['h']):
                fail(f'drawing {cid}: rebuilt JPEG is {w}x{h}, drawings.json says {entry["w"]}x{entry["h"]}')
            files[jpg] = data
            continue
        alt = ALT.get(cid, '').strip()
        if not alt:
            fail(f'drawing {cid}: no alt text in ALT')
        data, w, h = render(cid)
        files[jpg] = data
        drawings[key] = {'alt': alt, 'file': f'{cid}.jpg', 'h': h, 'official_contest': official[cid], 'uniform': False, 'w': w}
        added.append(cid)

    new_raw = dumps_compact(drawings)
    old = json.loads(raw)
    if any(dumps_compact(json.loads(new_raw)[k]) != dumps_compact(v) for k, v in old.items()):
        fail('an existing drawings.json entry would change')
    if new_raw != raw:
        files[DRAWINGS] = new_raw.encode('utf-8')

    print(f'review_drawings: {len(ids)} worksheet drawings; {len(added)} new entries {added}; '
          f'{sum(p.suffix == ".jpg" for p in files)} JPEGs to write; drawings.json now has {len(drawings)} entries')
    if check:
        for p in sorted(files):
            print(f'STALE {p.relative_to(ROOT)}')
        print('== review_drawings ' + ('STALE' if files else 'OK (up to date)'))
        return 1 if files else 0
    for p, b in sorted(files.items()):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)
        print(f'wrote {p.relative_to(ROOT)} ({len(b):,} bytes)')
    print('== review_drawings OK' + ('' if files else ' (nothing to do)'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
