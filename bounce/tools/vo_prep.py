"""Prepare an external voiceover: tighten pauses, speed to a target length, force-align every word.

    python bounce/tools/vo_prep.py <clip_dir> <script.txt> [target_seconds=89] [max_pause=0.22]

Reads <clip_dir>/audio/vo_raw.(mp3|wav). Writes <clip_dir>/audio/vo.wav (48 kHz mono) and
<clip_dir>/timings.json = {"words": [...], "times": [[start, end], ...]}.
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
import narrate as N  # noqa: E402

clip, script = sys.argv[1], sys.argv[2]
target = float(sys.argv[3]) if len(sys.argv) > 3 else 89.0
maxp = float(sys.argv[4]) if len(sys.argv) > 4 else 0.22
A = os.path.join(clip, "audio")
raw = [os.path.join(A, f) for f in os.listdir(A) if f.startswith("vo_raw")][0]
SR = N.SR


def read(path, sr):
    tmp = os.path.join(A, "_tmp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(sr), "-ac", "1", tmp], check=True)
    f = wave.open(tmp)
    a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    f.close()
    return a


def write(path, a, sr):
    w = wave.open(path, "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


a = read(raw, SR)
a = N.tidy(a, SR, maxp)
d0 = len(a) / SR
speed = min(1.25, max(1.0, d0 / target))
tight = os.path.join(A, "_tight.wav")
write(tight, a, SR)
out48 = os.path.join(A, "vo.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tight, "-filter:a", "atempo=%.4f" % speed, "-ar", "48000",
                "-ac", "1", out48], check=True)
a = read(out48, SR)
dur = len(a) / SR
toks = open(script, encoding="utf8").read().split()
align = N.aligner()
# A voice that was pitched up / sped up afterwards (the Fish voice, see make_voice.py) confuses the word-finder.
# make_voice.py leaves audio/vo_post.json saying what it did: undo that on a COPY so the word-finder hears a normal
# voice, then map the word times back onto the real (pitched, fast) audio. Any other voice file skips all of this.
a_al, ratio = a, 1.0
pj = os.path.join(A, "vo_post.json")
if os.path.exists(pj):
    try:
        import hashlib
        post = json.load(open(pj))
        if post.get("sha1") == hashlib.sha1(open(raw, "rb").read()).hexdigest():   # still the file that was processed
            k, sp = float(post["pitch"]), float(post["speed"])
            t, chain = k / sp, []
            while t > 2.0:
                chain.append("atempo=2.0"); t /= 2.0
            while t < 0.5:
                chain.append("atempo=0.5"); t /= 0.5
            chain.append("atempo=%.5f" % t)
            src, dst = os.path.join(A, "_undo_in.wav"), os.path.join(A, "_undo_out.wav")
            write(src, a, SR)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af",
                            ",".join(["asetrate=%d/%.4f" % (SR, k), "aresample=%d" % SR] + chain), dst], check=True)
            a_al = read(dst, SR)
            ratio = len(a_al) / len(a)
            print("this voice was pitched/sped up: undoing that on a copy to find the words (x%.2f)" % ratio)
            for f in (src, dst):
                os.remove(f)
    except Exception as e:  # noqa: BLE001  (never break the video over this: fall back to the plain way)
        print("could not undo the voice effect for timing (%s): using the plain way" % e)
        a_al, ratio = a, 1.0
T0 = align(a_al, toks)
miss = sum(1 for x in T0 if x is None)
T = N.fill([list(x) if x else None for x in T0], toks, len(a_al) / SR)
if ratio != 1.0:
    T = [[s_ / ratio, e_ / ratio] for s_, e_ in T]
json.dump(dict(words=toks, times=[[round(s, 3), round(e, 3)] for s, e in T], duration=round(dur, 3)),
          open(os.path.join(clip, "timings.json"), "w"), indent=0)
print("raw %.1fs  tidy %.1fs  speed %.3f  final %.1fs  words %d  unaligned %d" % (
    len(read(raw, SR)) / SR, d0, speed, dur, len(toks), miss))
