#!/usr/bin/env python3
"""Import Clawd 400 animations into the cmux workspaces-usage sidebar.

Art: "Clawd 400 by 风花叶 — CC BY 4.0 — https://github.com/khiqwq/clawd-400"
(unofficial fan art; the Clawd character belongs to Anthropic). Frames come from the
project's published 40x40 character grids (api/frames/NNN.txt), so no image decoding.

Writes the frames between the CLAWD-BEGIN / CLAWD-END markers of the sidebar file.
The sidebar shows one frame per second (its clock is its only timer), so each animation
is sampled down to at most MAX_FRAMES frames.

  clawd-import.py            import the default set below
  clawd-import.py 076 109    import these animation numbers instead
  clawd-import.py all        import all 400

Frames are run-length encoded to keep the sidebar file small: a run of 3+ equal pixels is
written "*" + pixel + count + ","; rows are joined with "|". The sidebar decodes one frame per tick.
"""
import json, os, re, sys, time, urllib.request

SIDEBAR = os.path.expanduser("~/.config/cmux/sidebars/workspaces-usage.js")
CACHE = os.path.expanduser("~/.claude/state/clawd-400")
BASE = "https://khiqwq.github.io/clawd-400/api/frames/"
DEFAULT = ["055", "213", "109", "056", "186", "173"]  # skip, hello world, yawn, dance, coffee, typing
WAVE = "213"            # played when Clawd is clicked ("Hello, World!")
# Animations that draw Chinese characters (found by tracing the artist's cjk()/sign() text
# helpers in the source): Cheering sign, Hello wave, Fu turned upside down. Never imported.
EXCLUDE = {"075", "076", "373"}
MAX_FRAMES = 12
BLOCK = re.compile(r"(// CLAWD-BEGIN\n)(.*?)(\n// CLAWD-END)", re.S)


def fetch(nnn):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, f"{nnn}.txt")
    if not os.path.exists(path):
        with urllib.request.urlopen(BASE + f"{nnn}.txt", timeout=20) as r:
            open(path, "wb").write(r.read())
        time.sleep(0.05)
    return open(path, encoding="utf-8").read()


def parse(nnn):
    txt = fetch(nnn)
    title = txt.splitlines()[0].split("/")[-1].strip()
    pal = dict(re.findall(r"([A-Za-z0-9])=(#[0-9a-fA-F]{6})", txt))
    frames, cur = [], None
    for line in txt.splitlines():
        if line.startswith("## frame"):
            cur = []
            frames.append(cur)
        elif cur is not None and len(line) == 40 and re.fullmatch(r"[.A-Za-z0-9]{40}", line):
            cur.append(line)
    frames = [f for f in frames if len(f) == 40]
    if not frames:
        raise SystemExit(f"{nnn}: no frames parsed")
    step = max(1, -(-len(frames) // MAX_FRAMES))  # ceil
    return {"n": nnn, "title": title, "pal": pal, "frames": frames[::step][:MAX_FRAMES]}


ORANGE = "#e37e52"
STANCE = (8, 21, 31, 35)  # Clawd's body box in the engine's default standing pose (most common)


def body(fr, pal):
    o = {k for k, v in pal.items() if v.lower() == ORANGE}
    pts = [(x, y) for y, row in enumerate(fr) for x, ch in enumerate(row) if ch in o]
    if not pts:
        return None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def parse_all(nnn):
    global MAX_FRAMES
    keep, MAX_FRAMES = MAX_FRAMES, 10**6
    try:
        return parse(nnn)
    finally:
        MAX_FRAMES = keep


def rle(rows):
    out = []
    for row in rows:
        enc, i = [], 0
        while i < len(row):
            j = i
            while j < len(row) and row[j] == row[i]:
                j += 1
            n = j - i
            enc.append(f"*{row[i]}{n}," if n >= 3 else row[i] * n)
            i = j
        out.append("".join(enc))
    return "|".join(out)


def main():
    ids = sys.argv[1:] or DEFAULT
    if ids == ["all"]:
        ids = [f"{n:03d}" for n in range(1, 401)]
    ids = [n for n in ids if n not in EXCLUDE]
    anims = [parse(n) for n in ids]
    # Resting pose: the hello wave's first frame with the speech bubble removed, keeping only
    # Clawd's own colours (orange body, black eyes).
    # Resting pose: the engine's default standing stance, taken from the first animation whose
    # first frame shows Clawd there with nothing else in the picture.
    def clawd_only(a, fr):
        keep = {k for k, v in a["pal"].items() if v.lower() in (ORANGE, "#000000")}
        return all(ch in keep or ch == "." for row in fr for ch in row)
    full = [parse_all(n) for n in ids]
    base = next(a for a in full if body(a["frames"][0], a["pal"]) == STANCE and clawd_only(a, a["frames"][0]))
    idle = {"n": "idle", "title": "Idle", "pal": base["pal"], "frames": [base["frames"][0]]}
    # Seamless = starts and ends in that stance, so it needs no blink-out around it.
    for a, f in zip(anims, full):
        a["s"] = int(body(f["frames"][0], f["pal"]) == STANCE and body(f["frames"][-1], f["pal"]) == STANCE)
    anims = [idle] + anims
    if not any(a["n"] == WAVE for a in anims):
        anims.append(parse(WAVE))
    wave = next(i for i, a in enumerate(anims) if a["n"] == WAVE)
    for a in anims:
        a["frames"] = [rle(f) for f in a["frames"]]
    data = "const CLAWD = " + json.dumps({"anims": anims, "wave": wave}, ensure_ascii=False, separators=(",", ":")) + ";"
    page = open(SIDEBAR, encoding="utf-8").read()
    if not BLOCK.search(page):
        raise SystemExit("CLAWD markers not found in the sidebar file")
    tmp = SIDEBAR + ".tmp"
    open(tmp, "w", encoding="utf-8").write(BLOCK.sub(lambda m: m.group(1) + data + m.group(3), page, count=1))
    os.replace(tmp, SIDEBAR)
    print(f"imported {len(anims)} animations: " + ", ".join(f"{a['n']} {a['title']} ({len(a['frames'])}f)" for a in anims))
    print(f"data: {len(data) // 1024} KB")


if __name__ == "__main__":
    main()
