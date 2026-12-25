"""Generate lively narrator voiceover, exact word timings (words.json), and light SFX/music mix.

Follows references/pipeline.md section 7 & viral_patterns.md section 6:
- Lively storyteller (~3.5-4.7 words/s, no pause > 0.8s)
- Output: video/audio/voice.wav, video/audio/mix.wav, video/words.json
- Reports WPS, duration, longest pause, and anchor lookup table (word -> all times)
"""
import asyncio
import json
import os
import subprocess
import numpy as np
from scipy.io import wavfile
import edge_tts

ROOT = "/home/antigravity/vermashreyansh580-jpg/studio"
SCRIPT_PATH = os.path.join(ROOT, "video/script.txt")
AUDIO_DIR = os.path.join(ROOT, "video/audio")
WORDS_PATH = os.path.join(ROOT, "video/words.json")
ANCHORS_PATH = os.path.join(ROOT, "video/word_anchors.txt")
os.makedirs(AUDIO_DIR, exist_ok=True)

SR = 48000
VOICE = "en-US-AndrewMultilingualNeural"
RATE = "+30%"
PITCH = "+3Hz"

def load_wav(path):
    sr, d = wavfile.read(path)
    if d.dtype == np.int16:
        d = d.astype(np.float32) / 32768.0
    if d.ndim > 1:
        d = d.mean(axis=1)
    return d

def sfx_boing(dur=0.45, f0=170, f1=620):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = f0 + (f1 - f0) * (1.0 - np.exp(-t * 9.0)) + 28 * np.sin(2 * np.pi * 24 * t) * np.exp(-t * 5.0)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    return s * 0.65

def sfx_pop(dur=0.14):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = 320 * np.exp(-t * 18) + 120
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28) * 0.6

def sfx_boom(dur=0.85):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = 130 * np.exp(-t * 4.2) + 42
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.0)
    rng = np.random.default_rng(7)
    punch = rng.normal(0, 0.35, len(t)) * np.exp(-t * 24)
    return np.tanh((sub + punch) * 1.4) * 0.72

def sfx_whoosh(dur=0.55):
    rng = np.random.default_rng(9)
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.sin(np.pi * t / dur) ** 1.3
    noise = rng.normal(0, 0.5, len(t))
    # Simple moving average filter sweep approximation
    from scipy.signal import butter, lfilter
    b, a = butter(3, [400 / (0.5 * SR), 3200 / (0.5 * SR)], btype="band")
    return lfilter(b, a, noise) * env * 0.6

def sfx_ding(dur=0.55):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (0.55 * np.sin(2 * np.pi * 1046.5 * t) + 0.45 * np.sin(2 * np.pi * 1568 * t)) * np.exp(-t * 5.2) * 0.5

def build_cheerful_bed(total_dur):
    """Light royalty-free quirky marimba/pluck comedy background loop (10 dB under voice)."""
    n = int(SR * total_dur)
    bed = np.zeros(n, dtype=np.float32)
    # C - G - Am - F quirky town loop @ 126 BPM (eighth notes = 0.238s)
    notes_hz = [
        261.63, 329.63, 392.00, 329.63, 293.66, 392.00, 493.88, 392.00,
        220.00, 261.63, 329.63, 261.63, 174.61, 220.00, 261.63, 329.63,
    ]
    step = 0.238
    k = 0
    while k * step < total_dur:
        f = notes_hz[k % len(notes_hz)]
        i0 = int(k * step * SR)
        blen = int(0.22 * SR)
        t = np.arange(blen) / SR
        # Warm soft marimba pluck + subtle bass on beat 1
        tone = (np.sin(2 * np.pi * f * t) + 0.22 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t * 14.0)
        if k % 4 == 0:
            tone += 0.55 * np.sin(2 * np.pi * (f * 0.5) * t) * np.exp(-t * 8.5)
        end = min(n, i0 + blen)
        bed[i0:end] += tone[:end - i0] * 0.14
        k += 1
    fi, fo = int(0.3 * SR), int(1.0 * SR)
    bed[:fi] *= np.linspace(0, 1, fi)
    bed[-fo:] *= np.linspace(1, 0, fo)
    return bed

async def main():
    with open(SCRIPT_PATH) as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    full_text = " ".join(lines)
    mp3_path = os.path.join(AUDIO_DIR, "voice_raw.mp3")
    voice_wav = os.path.join(AUDIO_DIR, "voice.wav")

    comm = edge_tts.Communicate(full_text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
    words = []
    with open(mp3_path, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({
                    "w": ch["text"],
                    "s": round(ch["offset"] / 1e7, 4),
                    "e": round((ch["offset"] + ch["duration"]) / 1e7, 4),
                })

    # Convert to clean 48kHz mono wav with light compression
    subprocess.run(
        ["ffmpeg", "-y", "-i", mp3_path, "-af", "highpass=f=85,acompressor=threshold=-16dB:ratio=2.8:attack=6:release=90", "-ar", str(SR), "-ac", "1", voice_wav],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )
    voice = load_wav(voice_wav)
    # Add short 0.8s tail for ending hold
    pad = int(0.8 * SR)
    total_samples = len(voice) + pad
    total_dur = total_samples / SR
    v_full = np.pad(voice, (0, pad))

    # Align punctuation from script.txt back onto words.json so captions break cleanly
    s_tokens = full_text.split()
    if len(s_tokens) == len(words):
        for i, st in enumerate(s_tokens):
            words[i]["w"] = st
    else:
        # Preserve original edge-tts tokens if split differs slightly (e.g. "I'm")
        import re
        norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
        si = 0
        for w in words:
            nw = norm(w["w"])
            for j in range(si, min(len(s_tokens), si + 4)):
                if norm(s_tokens[j]) == nw:
                    w["w"] = s_tokens[j]
                    si = j + 1
                    break

    with open(WORDS_PATH, "w") as f:
        json.dump(words, f, indent=2)

    # Anchor lookup helper table ("word#n -> time")
    occ = {}
    for w in words:
        key = w["w"].lower().strip(".,!?;:\"'“”()—-")
        occ.setdefault(key, []).append(w["s"])
    with open(ANCHORS_PATH, "w") as f:
        for k in sorted(occ):
            times = ", ".join(f"{t:.2f}s" for t in occ[k])
            f.write(f"{k}: {times}\n")

    def find_t(word, n=1):
        arr = occ.get(word.lower(), [])
        if n <= len(arr):
            return arr[n - 1]
        return arr[-1] if arr else 0.0

    # Place synced SFX on visible gag beats
    sfx_events = [
        (find_t("grow", 1), sfx_boing(0.45, 180, 560), 0.38),
        (find_t("boom", 1), sfx_boom(0.55), 0.55),
        (find_t("ceiling", 1), sfx_pop(0.14), 0.45),
        (find_t("ninety", 1), sfx_boing(0.55, 150, 680), 0.38),
        (find_t("golden", 1), sfx_ding(0.55), 0.35),
        (find_t("boom", 2), sfx_boom(0.85), 0.65),
        (find_t("hundred", 1), sfx_boing(0.65, 140, 820), 0.45),
        (find_t("broke", 1), sfx_pop(0.16), 0.5),
        (find_t("trophy", 3), sfx_ding(0.55), 0.42),
        (find_t("left", 1), sfx_whoosh(0.5), 0.48),
        (find_t("ten", 1), sfx_boing(0.35, 220, 560), 0.42),
        (find_t("fifty", 1), sfx_boing(0.45, 260, 780), 0.46),
        (find_t("clouds", 1), sfx_whoosh(0.65), 0.52),
    ]
    sfx = np.zeros(total_samples, dtype=np.float32)
    for t0, buf, vol in sfx_events:
        i0 = max(0, int(t0 * SR))
        i1 = min(total_samples, i0 + len(buf))
        if i1 > i0:
            sfx[i0:i1] += buf[:i1 - i0] * vol

    bed = build_cheerful_bed(total_dur)
    # Duck music slightly under voice
    v_env = np.convolve(np.abs(v_full), np.ones(int(0.06 * SR)) / int(0.06 * SR), mode="same")
    duck = np.clip(1.0 - v_env * 1.8, 0.55, 1.0)
    mix_l = v_full * 0.96 + sfx * 0.55 + bed * duck
    mix_r = v_full * 0.96 + np.roll(sfx, int(0.004 * SR)) * 0.55 + np.roll(bed, int(0.009 * SR)) * duck
    stereo = np.stack([mix_l, mix_r], axis=1)
    peak = float(np.max(np.abs(stereo))) + 1e-6
    stereo = (stereo / peak) * 0.90

    raw_mix = os.path.join(AUDIO_DIR, "mix_raw.wav")
    final_mix = os.path.join(AUDIO_DIR, "mix.wav")
    wavfile.write(raw_mix, SR, (stereo * 32767).astype(np.int16))
    subprocess.run(
        ["ffmpeg", "-y", "-i", raw_mix, "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", final_mix],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )

    # Stats per pipeline.md section 7
    pauses = [round(words[i]["s"] - words[i - 1]["e"], 3) for i in range(1, len(words))]
    max_pause = max(pauses) if pauses else 0.0
    speech_dur = words[-1]["e"] - words[0]["s"]
    wps = len(words) / max(0.01, speech_dur)
    print(f"Words: {len(words)} | Speech: {speech_dur:.2f}s | Total: {total_dur:.2f}s | WPS: {wps:.2f} | Max pause: {max_pause:.2f}s")
    print("Key anchors:")
    for key in ["in", "dog", "baker", "mayor", "thirty", "except", "mia", "golden", "hall", "first", "second", "third", "boom", "reporter", "yep", "blink", "ten", "fifty", "clouds", "comments"]:
        print(f"  {key}: {occ.get(key, [])}")

if __name__ == "__main__":
    asyncio.run(main())
