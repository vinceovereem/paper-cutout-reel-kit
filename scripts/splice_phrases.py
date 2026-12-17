#!/usr/bin/env python3
"""Swap a few phrases of an approved voiceover for the same phrases from a new take.

Use this when only a word or two changes (e.g. the character is renamed) after the
edit is locked. A fully regenerated take drifts in timing (up to ~0.6 s on the tutor
reel), which would push the visuals out of sync; splicing only the changed phrases
keeps everything else sample-for-sample identical.

  python scripts/splice_phrases.py <old.wav> <old_words.json> <new.wav> <new_words.json> \
      <splices.json> <out.wav> <out_words.json>

splices.json lists the phrases, in order, as they appear in the word lists:
  [{"old": ["This", "Alex."], "new": ["This", "Suzy."], "absorb": "after"},
   {"old": ["So", "Alex", "sends", "Vcents", "one", "message", "on", "WhatsApp."],
    "new": ["So", "Suzy", "sends", "Vcents", "one", "message", "on", "WhatsApp."],
    "absorb": "both"}]
Words are matched on letters only (case-insensitive), so punctuation does not matter.
Each phrase is cut at the midpoint of the silence before its first word and after its
last word. If the new phrase has a different length, the difference is taken back from
the pause after the phrase ("absorb": "after", the default), the pause before
("before"), or half from each ("both"). Absorption never removes more than the silent part of a pause, so speech is
never cut; if there is not enough silence the later audio shifts and a warning is printed.
Cut points are placed in the middle of the silent stretch around each phrase, so timestamp
errors from Whisper do not clip words. Joins get 6 ms crossfades.
The output word list is the old list with the spliced words replaced, shifted to match.
Always listen to every join, and re-run align_words.py on the output if in doubt.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import SR, decode, write_wav  # noqa: E402

XF = int(0.006 * SR)


def norm(w):
    return re.sub(r"[^\w]", "", w).lower()


def find(words, phrase, start=0):
    p = [norm(x) for x in phrase]
    for i in range(start, len(words) - len(p) + 1):
        if [norm(w["w"]) for w in words[i:i + len(p)]] == p:
            return i, i + len(p) - 1
    sys.exit(f"phrase not found: {phrase}")


def gap_mid(words, i, j, dur):
    a = 0.0 if i == 0 else (words[i - 1]["e"] + words[i]["s"]) / 2
    b = dur if j == len(words) - 1 else (words[j]["e"] + words[j + 1]["s"]) / 2
    return a, b


def xfade_concat(parts):
    parts = [p for p in parts if len(p)]
    out = parts[0]
    for p in parts[1:]:
        n = min(XF, len(out), len(p))
        ramp = np.linspace(0, 1, n, dtype=np.float32)
        mid = out[-n:] * (1 - ramp) + p[:n] * ramp
        out = np.concatenate([out[:-n], mid, p[n:]])
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ["old", "old_words", "new", "new_words", "splices", "out", "out_words"]:
        ap.add_argument(k)
    a = ap.parse_args()
    old, new = decode(a.old), decode(a.new)
    OW, NW = json.load(open(a.old_words)), json.load(open(a.new_words))
    S = json.load(open(a.splices))
    od, nd = len(old) / SR, len(new) / SR

    # plan each splice in "old" seconds
    def sil_runs(x):
        w = int(0.01 * SR)
        rms = np.array([np.sqrt(np.mean(x[i:i + w] ** 2) + 1e-12) for i in range(0, len(x) - w, w)])
        sil = 20 * np.log10(rms) < -46
        runs, i = [], 0
        while i < len(sil):
            if sil[i]:
                j = i
                while j < len(sil) and sil[j]:
                    j += 1
                runs.append((i * 0.01, j * 0.01)); i = j
            else:
                i += 1
        return runs

    def pause_bounds(words, x, i, j):
        """Cut points around words[i..j]: middle of the silent run before word i / after word j.
        Falls back to the midpoint between word timestamps when there is no silent run."""
        runs = sil_runs(x)
        dur = len(x) / SR
        if i == 0:
            a = 0.0
        else:
            lo, hi = words[i - 1]["e"] - 0.05, words[i]["s"] + 0.05
            c = [r for r in runs if r[1] > lo and r[0] < hi]
            a = (max(c[0][0], lo) + min(c[-1][1], hi)) / 2 if c else (words[i - 1]["e"] + words[i]["s"]) / 2
        if j == len(words) - 1:
            b = dur
        else:
            lo, hi = words[j]["e"] - 0.05, words[j + 1]["s"] + 0.05
            c = [r for r in runs if r[1] > lo and r[0] < hi]
            b = (max(c[0][0], lo) + min(c[-1][1], hi)) / 2 if c else (words[j]["e"] + words[j + 1]["s"]) / 2
        return a, b

    def pause_room(x, a, b):
        """Seconds that can safely be removed from old[a:b] (the silent part minus 80 ms)."""
        seg = x[int(a * SR):int(b * SR)]
        w = int(0.01 * SR)
        if len(seg) < w:
            return 0.0
        rms = np.array([np.sqrt(np.mean(seg[i:i + w] ** 2) + 1e-12) for i in range(0, len(seg) - w, w)])
        return max(0.0, float((20 * np.log10(rms) < -46).sum()) * 0.01 - 0.08)

    plan, oi, ni = [], 0, 0
    for sp in S:
        i0, i1 = find(OW, sp["old"], oi)
        j0, j1 = find(NW, sp["new"], ni)
        oa, ob = pause_bounds(OW, old, i0, i1)
        na, nb = pause_bounds(NW, new, j0, j1)
        plan.append(dict(i0=i0, i1=i1, j0=j0, j1=j1, oa=oa, ob=ob, na=na, nb=nb,
                         delta=(nb - na) - (ob - oa), absorb=sp.get("absorb", "after")))
        oi, ni = i1 + 1, j1 + 1

    # How much each splice takes back from the pause before / after it. Never remove more than
    # the silent part of that pause, so speech is never cut.
    for k, p in enumerate(plan):
        prev_end = plan[k - 1]["ob"] if k else 0.0
        next_start = plan[k + 1]["oa"] if k + 1 < len(plan) else od
        room_before = pause_room(old, prev_end, p["oa"])
        room_after = pause_room(old, p["ob"], next_start)
        d = max(p["delta"], 0.0)   # a shorter new phrase just leaves a slightly longer pause
        if p["absorb"] == "before":
            pre, post = d, 0.0
        elif p["absorb"] == "both":
            pre, post = d / 2, d / 2
        else:
            pre, post = 0.0, d
        pre_c, post_c = min(pre, room_before), min(post, room_after)
        # spill any remainder into the other pause if it has room
        left = d - pre_c - post_c
        if left > 1e-4:
            extra = min(left, room_after - post_c); post_c += extra; left -= extra
        if left > 1e-4:
            extra = min(left, room_before - pre_c); pre_c += extra; left -= extra
        if left > 0.02:
            print(f"warning: only {d - left:.2f}s of {d:.2f}s could be absorbed around splice {k + 1}; "
                  "the timeline after it shifts")
        p["pre"], p["post"] = pre_c, post_c

    keep, pieces, cursor = [], [], 0.0
    for p in plan:
        end = p["oa"] - p["pre"]
        keep.append((cursor, end))
        pieces.append(old[int(cursor * SR):int(end * SR)])
        pieces.append(new[int(p["na"] * SR):int(p["nb"] * SR)])
        cursor = p["ob"] + p["post"]
    keep.append((cursor, od))
    pieces.append(old[int(cursor * SR):])
    y = xfade_concat(pieces)
    write_wav(a.out, y)

    # map a time in the old audio to the output timeline
    def mp(t):
        o = 0.0
        for s0, e0 in keep:
            if t <= s0:
                return o
            if t <= e0:
                return o + (t - s0)
            o += e0 - s0
        return o

    res, k = [], 0
    spans = {p["i0"]: p for p in plan}
    i = 0
    while i < len(OW):
        if i in spans:
            p = spans[i]
            base = mp(p["oa"])
            for w in NW[p["j0"]:p["j1"] + 1]:
                res.append({"w": w["w"], "s": round(base + (w["s"] - p["na"]), 3),
                            "e": round(base + (w["e"] - p["na"]), 3)})
            i = p["i1"] + 1
        else:
            w = OW[i]
            res.append({"w": w["w"], "s": round(mp(w["s"]), 3), "e": round(mp(w["e"]), 3)})
            i += 1
    json.dump(res, open(a.out_words, "w"), ensure_ascii=False, indent=0)
    for p in plan:
        print(f"spliced '{' '.join(OW[x]['w'] for x in range(p['i0'], p['i1']+1))}' -> "
              f"'{' '.join(NW[x]['w'] for x in range(p['j0'], p['j1']+1))}': "
              f"old {p['ob']-p['oa']:.2f}s, new {p['nb']-p['na']:.2f}s")
    print(f"wrote {a.out} ({len(y)/SR:.2f}s; old {od:.2f}s)")


if __name__ == "__main__":
    main()
