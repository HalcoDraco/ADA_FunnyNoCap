"""A10: verify W/story.md against W/facts.json and the data files; print a report.

    /Users/zhiqian/miniconda3/envs/ada/bin/python a10_check_story.py [--render]

Checks: placeholders exist in facts.json and have `display`; canonical ids used; no bare digits in
reader-facing text; quoted captions exist verbatim in assets/data/*.json; post-hoc facts tagged;
Ch1-2 pool counts and extension contest counts never share a sentence; word counts per scene.
With --render it also writes W/story_rendered.md (placeholders replaced by display strings).
"""
import glob
import json
import os
import re
import sys

W = os.path.dirname(os.path.abspath(__file__))
facts = json.load(open(os.path.join(W, "facts.json"), encoding="utf-8"))
story = open(os.path.join(W, "story.md"), encoding="utf-8").read()
PH = re.compile(r"\{\{([A-Za-z0-9_]+)\}\}")
GAME_PARAMS = {"a6_game_hook_pairs", "a6_game_vs_pairs"}          # design counts, not results
DIGIT_WHITELIST = ["Hessel et al. (2023)", "SmolLM2", "zhiqian_ch3_extension.ipynb", "§0", "§1", "§2", "§3"]  # citation, model, notebook section tags              # citation year, model name
CH12_SCOPE = {"a2_course_pools", "a2_course_captions", "a2_all_captions", "a2_random540_captions", "a2_raw_rows"}
EXT_SCOPE = {"a8_n_contests", "a8_n_captions", "a8_q3_all_above", "a8_q3_all_cartoons", "a8_q2_cartoons"}


def norm(s):
    return (s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')).strip()


# all caption-like strings in the data files
captions = set()
def walk(o):
    if isinstance(o, dict):
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
    elif isinstance(o, str):
        captions.add(norm(o))
for p in glob.glob(os.path.join(W, "assets", "data", "*.json")):
    walk(json.load(open(p, encoding="utf-8")))

# split into sections
sections, cur = [], None
for line in story.splitlines():
    m = re.match(r"^## (.+)$", line)
    if m:
        cur = {"title": m.group(1), "lines": []}
        sections.append(cur)
    elif cur is not None:
        cur["lines"].append(line)


def render(text):
    return PH.sub(lambda m: facts[m.group(1)].get("display", f"[[{m.group(1)}]]") if m.group(1) in facts else f"[[MISSING {m.group(1)}]]", text)


def words(text):
    return len(re.findall(r"[A-Za-z0-9−+\-.,%'’]+", render(text).replace("> ", " ")))


problems = []
used = {}
for sec in sections:
    for line in sec["lines"]:
        for fid in PH.findall(line):
            used.setdefault(fid, []).append(sec["title"].split(" · ")[0])
for line in sections and []:
    pass

# 1. existence, display, canonical
print("## 1. Placeholders vs facts.json\n")
print("| fact id | exists | display | post hoc | canonical? | used in |")
print("|---|---|---|---|---|---|")
for fid in sorted(used):
    f = facts.get(fid)
    ok = f is not None
    disp = f.get("display") if ok else None
    canon = "yes" if ok and "canonical_id" not in f else (f"NO -> {f['canonical_id']}" if ok else "-")
    if not ok:
        problems.append(f"missing fact {fid}")
    elif disp is None:
        problems.append(f"no display for {fid}")
    if ok and "canonical_id" in f:
        problems.append(f"non-canonical id used: {fid} (use {f['canonical_id']})")
    scenes = ", ".join(sorted(set(used[fid]), key=lambda s: (len(s), s)))
    print(f"| `{fid}` | {'yes' if ok else '**NO**'} | {disp} | {f.get('post_hoc') if ok else ''} | {canon} | {scenes} |")
print(f"\n{len(used)} distinct ids, {sum(len(v) for v in used.values())} placeholder uses; "
      f"all exist: {all(u in facts for u in used)}; all have display: {all(facts.get(u, {}).get('display') for u in used)}")

# 2-5. reader-text checks
print("\n## 2. Reader-text checks\n")
reader_lines = [(sec["title"], l[1:].strip()) for sec in sections for l in sec["lines"] if l.startswith(">")]
for title, text in reader_lines:
    bare = PH.sub("", text)
    for w in DIGIT_WHITELIST:
        bare = bare.replace(w, "")
    if re.search(r"\d", bare):
        problems.append(f"bare digit in reader text [{title}]: {text[:90]}")
    for q in re.findall(r'"([^"]+)"', text):
        if norm(q) not in captions:
            problems.append(f"quoted caption not found in data [{title}]: {q}")
        else:
            print(f"- caption verified in assets/data: \"{q}\" ({title.split(' · ')[0]})")
    for fid in PH.findall(text):
        f = facts.get(fid, {})
        if f.get("post_hoc") and fid not in GAME_PARAMS and "(post hoc)" not in text:
            problems.append(f"post-hoc fact without '(post hoc)' tag [{title}]: {fid}")
    for sent in re.split(r"(?<=[.!?:;])\s+", text):
        ids = set(PH.findall(sent))
        if ids & CH12_SCOPE and ids & EXT_SCOPE:
            problems.append(f"Ch1-2 and extension counts in one sentence [{title}]: {sent[:90]}")

# 6. word counts
print("\n## 3. Word counts (reader-facing text, placeholders rendered)\n")
print("| Section | body words | all reader words |")
print("|---|---|---|")
total = 0
for sec in sections:
    body, allw, inbody = 0, 0, False
    for l in sec["lines"]:
        if l.startswith("**"):
            inbody = l.startswith("**(b) Body")
        if l.startswith(">"):
            n = words(l[1:])
            allw += n
            if inbody:
                body += n
    total += allw
    flag = " (over 150)" if body > 150 else ""
    print(f"| {sec['title']} | {body}{flag} | {allw} |")
    if body > 150:
        problems.append(f"body over 150 words: {sec['title']} ({body})")
print(f"\nTotal reader-facing words: {total} (target 2,200-2,950 after G3; the methods block may exceed 2,800)")
if not 2200 <= total <= 2950:
    problems.append(f"total words {total} outside 2,200-2,950")

print("\n## 4. Problems\n")
print("\n".join(f"- {p}" for p in problems) if problems else "None.")

if "--render" in sys.argv:
    with open(os.path.join(W, "story_rendered.md"), "w", encoding="utf-8") as f:
        f.write("<!-- generated by a10_check_story.py --render: placeholders replaced by facts.json display strings -->\n")
        f.write(render(story))
