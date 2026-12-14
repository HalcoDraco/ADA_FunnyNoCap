"""Write similarity_636_safe.json: caption text only for a hand-read allowlist (A3, 2026-12-14)."""
import json
W = "/Users/zhiqian/Desktop/Master/Class/ADA/Project/ch3_website_artifact/assets/data"
src = json.load(open(f"{W}/similarity_636.json"))
# Indices into src["points"], 6 per density decile (1..10), each read and judged safe by A3.
ALLOW = [52, 53, 141, 165, 179, 182, 8, 56, 75, 137, 185, 198, 15, 96, 127, 128, 146, 154,
         1, 2, 11, 18, 62, 78, 3, 26, 36, 46, 106, 110, 13, 55, 113, 126, 151, 207,
         0, 27, 48, 112, 122, 149, 10, 16, 21, 30, 82, 98, 9, 43, 58, 63, 70, 73,
         4, 6, 23, 50, 54, 66]
# Allowlisted captions whose NEAREST caption was read and judged not safe/neutral enough -> nearest text nulled.
NEAREST_BLOCK = {1, 9, 16, 18, 27}
assert len(ALLOW) == len(set(ALLOW)) <= 60
pts = []
for i, p in enumerate(src["points"]):
    ok = i in ALLOW
    pts.append(dict(id=p["id"], x=p["x"], y=p["y"], density=p["density"], density_decile=p["density_decile"],
                    mean_rating=p["mean_rating"], z=p["z"], votes=p["votes"], n_words=p["n_words"],
                    nearest_similarity=p["nearest_similarity"],
                    text=p["caption"] if ok else None,
                    nearest_caption=p["nearest_caption"] if ok and i not in NEAREST_BLOCK else None,
                    allowlisted=ok))
meta = dict(src["meta"])
meta["derived_from"] = "assets/data/similarity_636.json (same 600 points, same order; numbers unchanged)"
out = dict(text_policy=("Caption text is shown ONLY for allowlisted points (60 of 600, 6 per density decile). Each allowlisted caption "
    "(and its nearest caption, unless nulled) was read by A3 and judged free of profanity, slurs, sexual content, violence against "
    "real groups, real-person insults and gibberish. Real-person names/politics were excluded. All other points have text=null and "
    "nearest_caption=null; the page must not display raw text from similarity_636.json. Allowlist choice used density decile and "
    "content only, not ratings."), meta=meta, points=pts)
json.dump(out, open(f"{W}/similarity_636_safe.json", "w"), ensure_ascii=False, indent=0)
from collections import Counter
print(sum(p["allowlisted"] for p in pts), Counter(p["density_decile"] for p in pts if p["allowlisted"]),
      sum(p["nearest_caption"] is not None for p in pts))
