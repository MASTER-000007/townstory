"""Make the narration for a video: <clip>/audio/vo_raw.(mp3|wav), from the clip's script.txt.

    python audio_tools/make_voice.py <clip_dir>                 use the voice picked in settings.json
    python audio_tools/make_voice.py <clip_dir> --provider kokoro --voice am_puck
    python audio_tools/make_voice.py --list [provider]          show some voices you can pick

Three ways to make the voice (pick one in settings.json -> "voice" -> "provider"):

    edge        FREE. Microsoft's online voices (no account, no key). Needs internet.     (default)
    kokoro      FREE. Runs on your own computer, works offline. Downloads ~340 MB the first time.
    elevenlabs  The best voices. Needs an ElevenLabs key in keys.env (free plan: about 10 minutes a month).
    fish        Fish Audio voices (the voice is a reference_id). Needs FISH_API_KEY in keys.env. Tune it with
                "fish_pitch" and "fish_speed" in settings.json -> "voice".

If the picked one fails, the free ones are tried next, so you always get a voice.
"""
import argparse
import asyncio
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import settings  # noqa: E402

DEFAULT_VOICE = {"edge": "en-US-AndrewNeural", "kokoro": "am_puck", "elevenlabs": "TX3LPaxmHKxFdv7VOQHJ",
                 "fish": "daee5f57846a41b09706e5d6d2adbb35"}
SOME_VOICES = {
    "edge": ["en-US-AndrewNeural (young man, default)", "en-US-BrianNeural (relaxed man)",
             "en-US-ChristopherNeural (deep man)", "en-US-EricNeural (bright man)", "en-US-AvaNeural (young woman)",
             "en-US-JennyNeural (friendly woman)", "en-US-AnaNeural (kid girl)", "en-GB-RyanNeural (British man)",
             "...all of them: python -m edge_tts --list-voices"],
    "kokoro": ["am_puck (young man, default)", "am_michael (man)", "am_adam (deep man)", "am_echo (man)",
               "af_heart (woman)", "af_bella (woman)", "af_nicole (soft woman)", "bm_george (British man)"],
    "elevenlabs": ["TX3LPaxmHKxFdv7VOQHJ (Liam, default)", "pNInz6obpgDQGcFmaJgB (Adam)",
                   "ErXwobaYiN019PkySvjV (Antoni)", "...or paste any voice id from elevenlabs.io/app/voice-library"],
}
KOKORO_DIR = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
KOKORO_FILES = {
    "kokoro-v1.0.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
    "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}


def edge(text, voice, speed, out_dir):
    import edge_tts
    rate = "%+d%%" % round((speed - 1.0) * 100)
    path = os.path.join(out_dir, "vo_raw.mp3")
    asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(path))
    if os.path.getsize(path) < 2000:
        raise RuntimeError("Microsoft sent back an empty voice file")
    # "pitch_shift" in settings.json -> "voice": raises the whole voice (pitch AND brightness, like CapCut's pitch
    # control) without changing how long it takes. 1.0 = off, 1.3 = clearly higher, 1.4 = higher still.
    k = float(settings.load().get("voice", {}).get("pitch_shift", 1.0))
    if abs(k - 1.0) > 0.005:
        import subprocess
        tmp = os.path.join(out_dir, "vo_shift_tmp.mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-af",
                        "asetrate=24000*%.4f,aresample=24000,atempo=%.5f" % (k, 1.0 / k), tmp], check=True)
        os.replace(tmp, path)
    return path


def kokoro_ready():
    return all(os.path.exists(os.path.join(KOKORO_DIR, f)) for f in KOKORO_FILES)


def kokoro_download():
    os.makedirs(KOKORO_DIR, exist_ok=True)
    for name, url in KOKORO_FILES.items():
        dst = os.path.join(KOKORO_DIR, name)
        if not os.path.exists(dst):
            print("downloading the free Kokoro voice model (%s, one time only)..." % name)
            urllib.request.urlretrieve(url, dst + ".part")
            os.replace(dst + ".part", dst)


def kokoro(text, voice, speed, out_dir):
    import numpy as np
    import soundfile as sf
    from kokoro_onnx import Kokoro
    kokoro_download()
    tts = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
    samples, sr = tts.create(text, voice=voice, speed=float(speed), lang="en-us")
    path = os.path.join(out_dir, "vo_raw.wav")
    sf.write(path, np.asarray(samples, dtype=np.float32), sr)
    return path


def elevenlabs(text, voice, speed, out_dir):
    key = settings.key("ELEVENLABS_API_KEY")
    if not key:
        raise RuntimeError("no ELEVENLABS_API_KEY in keys.env")
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/text-to-speech/%s" % voice,
        data=json.dumps(dict(text=text, model_id="eleven_multilingual_v2",
                             voice_settings=dict(stability=0.45, similarity_boost=0.8,
                                                 speed=max(0.7, min(1.2, speed))))).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    path = os.path.join(out_dir, "vo_raw.mp3")
    try:
        data = urllib.request.urlopen(req, timeout=300).read()
    except urllib.error.HTTPError as e:
        raise RuntimeError("ElevenLabs said no (HTTP %d): %s" % (e.code, e.read()[:300].decode("utf8", "replace")))
    open(path, "wb").write(data)
    return path


def fish(text, voice, speed, out_dir):
    """Fish Audio voice. `voice` is the voice's reference_id. The key is FISH_API_KEY in keys.env (never printed).
    Then, like CapCut's pitch control, settings.json -> "voice": "fish_pitch" raises the whole voice (1.0 = off) and
    "fish_speed" is the overall speed (1.0 = as made). Example: fish_pitch 1.55 + fish_speed 1.4."""
    import subprocess
    key = settings.key("FISH_API_KEY")
    if not key:
        raise RuntimeError("no FISH_API_KEY in keys.env")
    cfg = settings.load().get("voice", {})
    req = urllib.request.Request(
        "https://api.fish.audio/v1/tts",
        data=json.dumps(dict(text=text, reference_id=voice, format="mp3")).encode(),
        headers={"Authorization": "Bearer " + key, "model": str(cfg.get("fish_model", "s3-pro-free")),
                 "Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (town-story-engine)"})
    raw = os.path.join(out_dir, "vo_fish_raw.mp3")
    try:
        data = urllib.request.urlopen(req, timeout=300).read()
    except urllib.error.HTTPError as e:
        raise RuntimeError("Fish Audio said no (HTTP %d): %s" % (e.code, e.read()[:300].decode("utf8", "replace")))
    if len(data) < 2000:
        raise RuntimeError("Fish Audio sent back an empty voice file")
    open(raw, "wb").write(data)
    path = os.path.join(out_dir, "vo_raw.mp3")
    k, s = float(cfg.get("fish_pitch", 1.0)), float(cfg.get("fish_speed", 1.0))
    if abs(k - 1.0) < 0.005 and abs(s - 1.0) < 0.005:
        os.replace(raw, path)
        return path
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate",
                            "-of", "default=nw=1:nk=1", raw], capture_output=True, text=True, check=True)
    sr = int(probe.stdout.strip() or 44100)
    t, chain = s / k, []                       # asetrate makes it k times faster; atempo brings it to speed s
    while t > 2.0:
        chain.append("atempo=2.0")
        t /= 2.0
    while t < 0.5:
        chain.append("atempo=0.5")
        t /= 0.5
    chain.append("atempo=%.5f" % t)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    ",".join(["asetrate=%d*%.4f" % (sr, k), "aresample=%d" % sr] + chain), path], check=True)
    os.remove(raw)
    # tell bounce/tools/vo_prep.py what was done, so it can undo it when finding the words (see there)
    import hashlib
    json.dump(dict(pitch=k, speed=s, sha1=hashlib.sha1(open(path, "rb").read()).hexdigest()),
              open(os.path.join(out_dir, "vo_post.json"), "w"))
    return path


PROVIDERS = dict(edge=edge, kokoro=kokoro, elevenlabs=elevenlabs, fish=fish)


def make(clip, provider=None, voice=None, speed=None):
    cfg = settings.load()["voice"]
    provider = provider or cfg.get("provider", "edge")
    speed = float(speed or cfg.get("speed", 1.1))
    text = open(os.path.join(clip, "script.txt"), encoding="utf8").read().strip()
    out_dir = os.path.join(clip, "audio")
    os.makedirs(out_dir, exist_ok=True)
    for old in ("vo_raw.mp3", "vo_raw.wav", "vo_post.json"):
        if os.path.exists(os.path.join(out_dir, old)):
            os.remove(os.path.join(out_dir, old))
    order = [provider] + [p for p in ("edge", "kokoro") if p != provider]
    for i, p in enumerate(order):
        v = (voice or cfg.get(p + "_voice")) if i == 0 else cfg.get(p + "_voice")
        v = (v or DEFAULT_VOICE[p]).split(" ")[0]
        try:
            path = PROVIDERS[p](text, v, speed, out_dir)
            print("voice made with %s (%s) -> %s" % (p, v, path))
            return path
        except Exception as e:  # noqa: BLE001  (try the next free one)
            print("the %s voice did not work: %s" % (p, e))
    sys.exit("No voice could be made. Check your internet, or record yourself and save it as "
             + os.path.join(out_dir, "vo_raw.mp3"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip", nargs="?")
    ap.add_argument("--provider", choices=list(PROVIDERS))
    ap.add_argument("--voice")
    ap.add_argument("--speed", type=float)
    ap.add_argument("--list", nargs="?", const="all")
    a = ap.parse_args()
    if a.list:
        for p, vs in SOME_VOICES.items():
            if a.list in ("all", p):
                print(p + ":")
                for v in vs:
                    print("   " + v)
        return
    if not a.clip:
        ap.error("give the clip folder, e.g. bounce/clips/my_video")
    make(a.clip, a.provider, a.voice, a.speed)


if __name__ == "__main__":
    main()
