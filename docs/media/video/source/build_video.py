"""Render the Simplified SLP case-study portfolio video (1920x1080, 30 fps, H.264 + AAC).

Run from the repository root:

    python docs/media/video/source/build_video.py            # full render
    python docs/media/video/source/build_video.py --stills   # key frames only, as PNG, for review

Inputs: narration.json (script); the tables transcribed from the article in data/ (read through
scripts/slpdata.py; every figure on screen and every spoken number is checked against them); the
redrawn figures in docs/figures (scripts/make_figures.py); CITATION.cff and docs/case-study.md
(citation and the qualitative statements); and assets/sa-monogram-1024.png (SA monogram).

Narration: for each scene, narration/scene_<id>.mp3 with its character timings is used when
present (ElevenLabs take). Otherwise a draft clip per cue is made with the Windows System.Speech
voice named by --draft-voice. Timing, subtitles and motion follow the takes.

Needs: Python 3.11+, Pillow, numpy, imageio-ffmpeg; IBM Plex Sans, IBM Plex Mono and Newsreader
installed (Windows font folders are searched).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import wave
from dataclasses import dataclass, field
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SRC = Path(__file__).resolve().parent
OUT = SRC.parent
ROOT = SRC.parents[3]
FIGS = ROOT / "docs" / "figures"
CACHE = SRC / ".cache"
NARR = SRC / "narration"
FF = imageio_ffmpeg.get_ffmpeg_exe()

W, H, FPS, SR = 1920, 1080, 30, 48000
NAME = "tcc-simplified-slp-portfolio"
PROJECT = "Simplified SLP · Marble Shop"

# SA Design System 2.0 (brief values; text, muted and grid from the design system tokens)
FOREST, SAGE, IVORY, BRONZE = "#06402B", "#8FAF9E", "#F6F3E8", "#C97A3A"
TEXT, MUTED, GRID, APPBG = "#2B2F2E", "#4F615A", "#E2DCCB", "#FBF9F4"
MINUS = "−"

# timing (seconds)
LEAD, GAP, TAIL, XFADE = 0.4, 0.25, 0.45, 0.4
# narration clean-up: rumble high-pass at 80 Hz, light non-local-means denoise (removes the
# clone's mic hiss in pauses without dulling speech), loudness to -16 LUFS. The denoiser is
# ffmpeg's anlmdn (s=0.0005, p=0.002, r=0.006, m=15) reimplemented in numpy (`nlmeans`), because
# anlmdn in the bundled ffmpeg 9.0.2 crashes intermittently with heap corruption on Windows.
NLM = {"s": 0.0005, "p": 0.002, "r": 0.006, "m": 15.0}


# ----------------------------------------------------------------------------- helpers
def hexrgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def mix(c1: str, c2: str, a: float) -> tuple[int, int, int]:
    """Colour c1 blended over c2 with opacity a."""
    a = max(0.0, min(1.0, a))
    x, y = hexrgb(c1), hexrgb(c2)
    return tuple(round(y[i] + (x[i] - y[i]) * a) for i in range(3))  # type: ignore[return-value]


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)  # smootherstep


def fade(t: float, t0: float, dur: float = 0.45) -> float:
    return ease((t - t0) / dur)


def lerp(a: float, b: float, e: float) -> float:
    return a + (b - a) * e


def ffpipe(args: list, data: np.ndarray | None) -> bytes:
    """Run ffmpeg with mono float32 PCM on stdin (when data is given) or stdout (when not)."""
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error"]
    if data is not None:
        cmd += ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", *map(str, args)]
        stdin = data.astype(np.float32).tobytes()
    else:
        cmd += [*map(str, args), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
        stdin = None
    return subprocess.run(cmd, input=stdin, capture_output=True, check=True).stdout


def nlmeans(
    x: np.ndarray,
    s: float = NLM["s"],
    p: float = NLM["p"],
    r: float = NLM["r"],
    m: float = NLM["m"],
) -> np.ndarray:
    """Audio non-local means, as ffmpeg's anlmdn computes it (libavfilter/af_anlmdn.c).

    Each sample becomes a weighted mean of the samples within +/- r seconds whose surrounding
    patch (+/- p seconds) is similar: weight exp(-ssd * sw), sw = 65536 / (4K + 2) / sqrt(s),
    dropped when ssd * sw >= m. Checked against anlmdn's own output on the FlowForge narration:
    correlation 0.99999, residual -52 dB, same pause noise (anlmdn adds an 8 ms delay, this
    does not).
    """
    k, srch = round(p * SR), round(r * SR)
    sw = (65536.0 / (4 * k + 2)) / math.sqrt(s)
    pad = k + srch
    xp = np.concatenate([np.zeros(pad), x.astype(np.float64), np.zeros(pad)])
    n = len(xp)
    num, den = xp.copy(), np.ones(n)
    for d in range(1, srch + 1):
        c = np.concatenate([[0.0], np.cumsum((xp[: n - d] - xp[d:]) ** 2)])
        i = np.arange(k, n - d - k)
        w = np.zeros(n - d)
        ssd = (c[i + k + 1] - c[i - k]) * sw
        w[k : n - d - k] = np.where(ssd < m, np.exp(-np.minimum(ssd, m)), 0.0)
        num[: n - d] += w * xp[d:]
        den[: n - d] += w
        num[d:] += w * xp[: n - d]
        den[d:] += w
    return (num / den)[pad : pad + len(x)].astype(np.float32)


def ffrun(*args: object) -> None:
    subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", *map(str, args)], check=True)


_FONT_DIRS = [
    Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts",
    Path("C:/Windows/Fonts"),
    Path.home() / ".fonts",
    Path("/usr/share/fonts"),
    Path("/Library/Fonts"),
]
_font_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(file: str, size: int) -> ImageFont.FreeTypeFont:
    key = (file, size)
    if key not in _font_cache:
        for d in _FONT_DIRS:
            hits = list(d.rglob(file)) if d.is_dir() else []
            if hits:
                _font_cache[key] = ImageFont.truetype(str(hits[0]), size)
                break
        else:
            sys.exit(f"Font {file} not found; install IBM Plex Sans/Mono and Newsreader.")
    return _font_cache[key]


def serif(s: int) -> ImageFont.FreeTypeFont:
    return font("Newsreader-Medium.ttf", s)


def serif_i(s: int) -> ImageFont.FreeTypeFont:
    return font("Newsreader-Italic.ttf", s)


def sans(s: int) -> ImageFont.FreeTypeFont:
    return font("IBMPlexSans-Regular.ttf", s)


def sans_m(s: int) -> ImageFont.FreeTypeFont:
    return font("IBMPlexSans-Medium.ttf", s)


def sans_sb(s: int) -> ImageFont.FreeTypeFont:
    return font("IBMPlexSans-SemiBold.ttf", s)


def mono(s: int) -> ImageFont.FreeTypeFont:
    return font("IBMPlexMono-Regular.ttf", s)


def mono_m(s: int) -> ImageFont.FreeTypeFont:
    return font("IBMPlexMono-Medium.ttf", s)


def wrap(text: str, f: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        trial = f"{cur} {w}".strip()
        if f.getlength(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def tracked(d: ImageDraw.ImageDraw, xy, text, f, fill, track=0.12, anchor="l"):
    """Letter-spaced text (mono kickers). anchor: l, m or r on the x axis; y is the top."""
    x, y = xy
    total = sum(f.getlength(c) for c in text) + track * f.size * (len(text) - 1)
    x = x - total / 2 if anchor == "m" else x - total if anchor == "r" else x
    for c in text:
        d.text((x, y), c, font=f, fill=fill)
        x += f.getlength(c) + track * f.size
    return total




# ----------------------------------------------------------------------------- data
sys.path.insert(0, str(ROOT / "scripts"))
from slpdata import Study, load  # noqa: E402


@dataclass
class Facts:
    s: Study
    cff: str  # CITATION.cff
    case: str  # docs/case-study.md
    method: str  # docs/methodology.md

    @property
    def flows(self) -> list[float]:
        return [v for row in self.s.from_to for v in row if v]


def load_facts() -> Facts:
    return Facts(
        s=load(),
        cff=(ROOT / "CITATION.cff").read_text(encoding="utf-8"),
        case=(ROOT / "docs" / "case-study.md").read_text(encoding="utf-8"),
        method=(ROOT / "docs" / "methodology.md").read_text(encoding="utf-8"),
    )


def check_narration(f: Facts) -> None:
    """The narration states these facts; stop if the transcribed data no longer supports them."""
    s = f.s
    spec = json.loads((SRC / "narration.json").read_text(encoding="utf-8"))
    caps = " ".join(c.get("caption", c["text"]) for sc in spec["scenes"] for c in sc["cues"])
    ft = s.from_to
    near = [
        (a, b, code)
        for (a, b), (r, code) in s.chart.items()
        if r == "X" and (a in (9, 10) or b in (9, 10))
    ]
    legs = [r for r in s.distances if r["leg"] != "total"]
    facs = [r for r in s.evaluation if r["factor_no"] != "total"]
    pct = {k: float(np.percentile(f.flows, k * 100, method="linear")) for k in s.percentiles}
    checks = {
        "marble shop in Poté, no defined layout": "marble shop" in f.case
        and "Poté, Minas Gerais" in f.case
        and "no defined layout" in f.case,
        "six people, 205 m2 (96 m2 production on screen)": (
            s.facts["employees_total"],
            s.facts["total_area"],
            s.facts["production_area"],
        )
        == ("6", "205", "96")
        and "Six people, 205 square meters" in caps,
        "slabs stored outdoors, tools mixed up at crowded benches": "slabs stored outdoors" in f.case
        and "mixed up" in f.case
        and "close together" in f.case,
        "records July to December 2021": s.facts["production_records_start"] == "2021-07-06"
        and s.facts["production_records_end"] == "2021-12-22"
        and "July to December 2021" in caps,
        "Simplified SLP, six steps": "six steps" in f.method,
        "percentiles 136.00 / 138.20 / 189.40 / 281.20": all(
            round(pct[k], 2) == s.percentiles[k] for k in pct
        )
        and [s.percentiles[k] for k in (0.2, 0.4, 0.6, 0.8)] == [136.0, 138.2, 189.4, 281.2],
        "heaviest flow 283 on sizing>marble saw and marble saw>bench saw, both A": ft[0][1]
        == ft[1][2]
        == 283
        == max(f.flows)
        and s.rel_prod[0][1] == s.rel_prod[1][2] == "A"
        and "283 items per move" in caps,
        "office and break room X for noise and dirt (reason 6)": len(near) == 8
        and all(code == 6 for *_, code in near),
        "three layouts, five weighted factors, four legs": sorted(s.positions) == ["A", "B", "C"]
        and len(facs) == 5
        and len(legs) == 4,
        "C 139, B 116, A 106": (s.total("C"), s.total("B"), s.total("A")) == (139, 116, 106)
        and "139 points, against 116 for B and 106 for A" in caps,
        "shortest route 25.47 m (A 26.23, B 39.34 on screen)": (
            s.distance("C"),
            s.distance("A"),
            s.distance("B"),
        )
        == (25.47, 26.23, 39.34)
        and min("ABC", key=s.distance) == "C"
        and "25.47 meters" in caps,
        "proposed, no implementation reported": s.facts["implementation_status"].startswith(
            "proposed"
        )
        and "does not report that it was implemented" in f.case,
        "Revista FT, 2023": 'journal: "Revista FT"' in f.cff and "year: 2023" in f.cff,
        "later grew into FlowForge SLP": "FlowForge SLP" in f.method,
    }
    bad = [k for k, ok in checks.items() if not ok]
    if bad:
        sys.exit(f"Narration no longer matches the data: {bad}")
    print(f"narration facts verified against the transcribed data ({len(checks)} checks)")


# ----------------------------------------------------------------------------- audio
def draft_tts(text: str, voice: str, rate: int) -> Path:
    key = hashlib.sha1(f"{voice}|{rate}|{text}".encode()).hexdigest()[:16]
    out = CACHE / f"tts_{key}.wav"
    if out.exists():
        return out
    CACHE.mkdir(exist_ok=True)
    txt = CACHE / f"tts_{key}.txt"
    txt.write_text(text, encoding="utf-8")
    ps = (
        "Add-Type -AssemblyName System.Speech;"
        "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
        f"$s.SelectVoice('{voice}');$s.Rate={rate};"
        f"$s.SetOutputToWaveFile('{out}');"
        f"$s.Speak([IO.File]::ReadAllText('{txt}'));$s.Dispose()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    return out


def decode(path: Path) -> np.ndarray:
    """Decode any audio file to 48 kHz mono float32 (cached)."""
    key = hashlib.sha1(f"{path}|{path.stat().st_mtime_ns}".encode()).hexdigest()[:16]
    wav = CACHE / f"pcm_{key}.wav"
    if not wav.exists():
        CACHE.mkdir(exist_ok=True)
        ffrun("-i", path, "-ac", 1, "-ar", SR, "-sample_fmt", "s16", wav)
    with wave.open(str(wav)) as w:
        return (
            np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        )


def edge_fades(a: np.ndarray, ms: float = 25) -> np.ndarray:
    """Short raised-cosine fades so no clip starts or stops on a non-zero sample."""
    n = min(int(SR * ms / 1000), len(a) // 2)
    if n:
        r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n, dtype=np.float32))
        a = a.copy()
        a[:n] *= r
        a[-n:] *= r[::-1]
    return a


def trim_quiet(a: np.ndarray, thr_db: float = -50, pad: float = 0.12) -> np.ndarray:
    """Trim leading/trailing silence with a low threshold and a generous pad (draft clips)."""
    loud = np.flatnonzero(np.abs(a) > 10 ** (thr_db / 20))
    if len(loud):
        p = int(pad * SR)
        a = a[max(0, loud[0] - p) : loud[-1] + p]
    return edge_fades(a)


@dataclass
class Cue:
    id: str
    text: str
    caption: str
    start: float = 0.0
    end: float = 0.0
    show_end: float = 0.0  # subtitle end: 0.15 s after speech, never past the next cue


@dataclass
class Scene:
    id: str
    cues: list[Cue]
    start: float = 0.0
    end: float = 0.0
    segments: list[tuple[float, np.ndarray]] = field(default_factory=list)
    text: str = ""
    char_t: list[float] = field(default_factory=list)  # absolute start time of each character

    def c(self, i: int) -> float:
        """Start time of the scene's i-th cue, relative to the scene."""
        return self.cues[i].start - self.start

    def at(self, word: str) -> float:
        """Start time of the first occurrence of `word` in the scene's narration, relative."""
        return self.char_t[self.text.index(word)] - self.start


def scene_text(scene: dict) -> str:
    return " ".join(c["text"] for c in scene["cues"])


def recorded_label() -> str:
    meta = NARR / "voice.json"
    if meta.exists():
        m = json.loads(meta.read_text(encoding="utf-8"))
        return f"{m['provider']} voice '{m['voice']}' ({m['model_id']}, one take per scene)"
    return "recorded takes"


def elevenlabs_takes(
    voice_name: str, model: str, stability: float, similarity: float, speed: float
) -> None:
    """Write narration/scene_<id>.mp3 and its character timings for scenes that have no take yet.

    One continuous take per scene keeps the prosody natural; the character timestamps place the
    subtitles. The API key is read from ELEVENLABS_API_KEY and never stored. Delete a scene's
    .mp3 and .json to regenerate it.
    """
    import base64
    import urllib.error
    import urllib.request

    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("Set ELEVENLABS_API_KEY in this shell to generate ElevenLabs narration.")
    hdr = {
        "xi-api-key": key,
        "Content-Type": "application/json",
        "User-Agent": "portfolio-video/1.0",
    }

    def call(req):
        try:
            with urllib.request.urlopen(req) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            sys.exit(
                f"ElevenLabs {e.code} on {req.full_url.split('?')[0]}: "
                f"{e.read().decode(errors='replace')[:500]}"
            )

    voices = json.loads(
        call(urllib.request.Request("https://api.elevenlabs.io/v1/voices", headers=hdr))
    )["voices"]
    match = [v for v in voices if v["name"].strip().lower() == voice_name.strip().lower()]
    if not match:
        sys.exit(f"Voice {voice_name!r} not found. Voices: {[v['name'] for v in voices]}")
    vid = match[0]["voice_id"]
    scenes = json.loads((SRC / "narration.json").read_text(encoding="utf-8"))["scenes"]
    texts = [scene_text(sc) for sc in scenes]
    NARR.mkdir(exist_ok=True)
    settings = {
        "stability": stability,
        "similarity_boost": similarity,
        "style": 0.0,
        "use_speaker_boost": False,
        "speed": speed,
    }
    for i, sc in enumerate(scenes):
        mp3, js = NARR / f"scene_{sc['id']}.mp3", NARR / f"scene_{sc['id']}.json"
        if mp3.exists() and js.exists():
            continue
        body = {
            "text": texts[i],
            "model_id": model,
            "voice_settings": settings,
            "previous_text": texts[i - 1] if i else None,
            "next_text": texts[i + 1] if i + 1 < len(texts) else None,
        }
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128"
        res = json.loads(
            call(
                urllib.request.Request(
                    url, data=json.dumps(body).encode(), headers=hdr, method="POST"
                )
            )
        )
        mp3.write_bytes(base64.b64decode(res["audio_base64"]))
        js.write_text(
            json.dumps({"text": texts[i], "alignment": res["alignment"]}), encoding="utf-8"
        )
        print(f"  ElevenLabs take for scene {sc['id']} written")
    (NARR / "voice.json").write_text(
        json.dumps(
            {
                "provider": "ElevenLabs",
                "voice": voice_name,
                "model_id": model,
                **settings,
                "takes": "one per scene, with character timestamps",
            },
            indent=2,
        ),
        encoding="utf-8",
    )


def build_timeline(voice: str, rate: int) -> tuple[list[Scene], float, str]:
    spec = json.loads((SRC / "narration.json").read_text(encoding="utf-8"))
    scenes, t, sources = [], 0.0, set()
    for s in spec["scenes"]:
        cues = [Cue(c["id"], c["text"], c.get("caption", c["text"])) for c in s["cues"]]
        sc = Scene(s["id"], cues, start=t)
        t += LEAD
        mp3, js = NARR / f"scene_{s['id']}.mp3", NARR / f"scene_{s['id']}.json"
        if mp3.exists() and js.exists():
            sources.add(recorded_label())
            al = json.loads(js.read_text(encoding="utf-8"))
            text, st, en = (
                al["text"],
                al["alignment"]["character_start_times_seconds"],
                al["alignment"]["character_end_times_seconds"],
            )
            if text != scene_text(s):
                sys.exit(
                    f"Scene {s['id']}: narration.json changed; "
                    f"delete {mp3.name} and {js.name} to regenerate."
                )
            audio = decode(mp3)
            t0 = max(0.0, st[0] - 0.15)
            t1 = min(len(audio) / SR, en[-1] + 0.35)
            seg = edge_fades(audio[int(t0 * SR) : int(t1 * SR)], 30)
            pos = 0
            for cue, c in zip(cues, s["cues"], strict=True):
                i = text.index(c["text"], pos)
                j = i + len(c["text"]) - 1
                pos = j + 1
                cue.start, cue.end = t + st[i] - t0, t + en[j] - t0
            sc.text, sc.char_t = text, [t + x - t0 for x in st]
            sc.segments.append((t, seg))
            t += len(seg) / SR
        else:
            for cue, c in zip(cues, s["cues"], strict=True):
                rec = next(
                    (p for e in ("wav", "mp3", "m4a") if (p := NARR / f"{c['id']}.{e}").exists()),
                    None,
                )
                sources.add("recorded clips" if rec else f"draft ({voice})")
                seg = trim_quiet(decode(rec or draft_tts(c["text"], voice, rate)))
                cue.start, cue.end = t + 0.1, t + len(seg) / SR - 0.1
                k = len(c["text"]) + 1
                sc.char_t += [cue.start + (cue.end - cue.start) * q / k for q in range(k)]
                sc.text += c["text"] + " "
                sc.segments.append((t, seg))
                t += len(seg) / SR + GAP
            t -= GAP
        t += TAIL + float(s.get("hold", 0))
        sc.end = t
        scenes.append(sc)
    allc = [c for sc in scenes for c in sc.cues]
    for c, nxt in zip(allc, [*allc[1:], None], strict=True):
        c.show_end = c.end + 0.15 if nxt is None else min(c.end + 0.15, nxt.start - 0.04)
    return scenes, t, " + ".join(sorted(sources))


def write_narration(scenes: list[Scene], total: float) -> Path:
    buf = np.zeros(int(math.ceil(total * SR)) + SR, dtype=np.float32)
    for s in scenes:
        for t, seg in s.segments:
            i = int(round(t * SR))
            buf[i : i + len(seg)] += seg
    pcm = (np.clip(buf[: int(total * SR)], -1, 1) * 32767).astype(np.int16)
    out = CACHE / "narration_raw.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    clean = CACHE / "narration.wav"
    hp = ffpipe(["-i", out, "-af", "highpass=f=80"], None)
    den = nlmeans(np.frombuffer(hp, np.float32))
    ffpipe(["-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", SR, "-c:a", "pcm_s16le", clean], den)
    return clean


def ts(t: float, sep: str) -> str:
    ms = round(t * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02}{sep}{ms:03}"


def write_subtitles(scenes: list[Scene]) -> None:
    """SRT and VTT: at most two lines of about 46 characters; longer cues are split in time."""
    import textwrap

    srt, vtt, n = [], ["WEBVTT", ""], 0
    for c in (c for s in scenes for c in s.cues):
        lines = textwrap.wrap(c.caption, 46)
        chunks = [lines[i : i + 2] for i in range(0, len(lines), 2)]
        total = sum(len(" ".join(ch)) for ch in chunks)
        t0, span = c.start, c.show_end - c.start
        for ch in chunks:
            t1 = t0 + span * len(" ".join(ch)) / total
            n += 1
            srt += [str(n), f"{ts(t0, ',')} --> {ts(t1, ',')}", *ch, ""]
            vtt += [f"{ts(t0, '.')} --> {ts(t1, '.')}", *ch, ""]
            t0 = t1
    (OUT / f"{NAME}.en.srt").write_text("\n".join(srt), encoding="utf-8")
    (OUT / f"{NAME}.en.vtt").write_text("\n".join(vtt), encoding="utf-8")


# ----------------------------------------------------------------------------- visuals
_img_cache: dict[str, Image.Image] = {}
PAD = 600


def source(name: str) -> Image.Image:
    """A redrawn figure ('fig:<file stem>' in docs/figures) or the generated citation card
    ('gen:citation'), padded with its own edge color so the camera can leave its edges."""
    if name not in _img_cache:
        kind, ref = name.split(":")
        im = citation_card() if kind == "gen" else Image.open(FIGS / f"{ref}.png").convert("RGB")
        edge = im.getpixel((im.width - 4, im.height - 4))
        bg = Image.new("RGB", (im.width + 2 * PAD, im.height + 2 * PAD), edge)
        bg.paste(im, (PAD, PAD))
        _img_cache[name] = bg
    return _img_cache[name]


LOGO = Image.open(SRC / "assets" / "sa-monogram-1024.png").convert("RGBA")
LOGO = LOGO.crop(LOGO.getbbox())
_logo_cache: dict[int, Image.Image] = {}


def logo(h: int) -> Image.Image:
    if h not in _logo_cache:
        _logo_cache[h] = LOGO.resize((round(LOGO.width * h / LOGO.height), h), Image.LANCZOS)
    return _logo_cache[h]


# panel (image viewport) geometry
PX, PY, PW, PH = 688, 168, 1136, 720
LX, LW = 96, 520  # left text column


@dataclass
class Cam:
    cx: float
    cy: float
    w: float


def cam_at(a: Cam, b: Cam, e: float) -> Cam:
    return Cam(lerp(a.cx, b.cx, e), lerp(a.cy, b.cy, e), lerp(a.w, b.w, e))


def panel_view(name: str, cam: Cam, hl: list[tuple[tuple, float]]) -> Image.Image:
    """Image viewport with highlight boxes given in source pixels and opacity."""
    src = source(name)
    h = cam.w * PH / PW
    x0, y0 = cam.cx - cam.w / 2 + PAD, cam.cy - h / 2 + PAD
    view = src.resize((PW, PH), Image.BICUBIC, box=(x0, y0, x0 + cam.w, y0 + h))
    if any(a > 0 for _, a in hl):
        ov = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        k = PW / cam.w
        for (bx0, by0, bx1, by1), a in hl:
            if a <= 0:
                continue
            r = [(bx0 + PAD - x0) * k, (by0 + PAD - y0) * k]
            r += [(bx1 + PAD - x0) * k, (by1 + PAD - y0) * k]
            od.rounded_rectangle(r, radius=10, outline=(*hexrgb(BRONZE), round(255 * a)), width=5)
        view = Image.alpha_composite(view.convert("RGBA"), ov).convert("RGB")
    return view


def frame_panel(img: Image.Image) -> None:
    ImageDraw.Draw(img).rectangle((PX - 1, PY - 1, PX + PW, PY + PH), outline=GRID, width=1)


def chrome(img: Image.Image, d: ImageDraw.ImageDraw) -> None:
    lg = logo(46)
    img.paste(lg, (LX, 52), lg)
    x = LX + lg.width + 18
    d.text((x, 50), PROJECT, font=sans_sb(23), fill=FOREST)
    tracked(d, (x, 82), "SIGNAL & STRUCTURE", mono(15), MUTED, 0.18)
    label, f = "REAL CASE  ·  PUBLISHED STUDY", mono_m(16)
    wch = f.getlength(label) + 0.16 * 16 * (len(label) - 1) + 40
    d.rounded_rectangle((W - 96 - wch, 56, W - 96, 92), radius=18, outline=BRONZE, width=2)
    tracked(d, (W - 96 - wch / 2, 64), label, f, BRONZE, 0.16, anchor="m")


def kicker(d, t, t0, num, label, y=210):
    a = fade(t, t0)
    tracked(d, (LX, y), f"{num}  {label}", mono_m(18), mix(BRONZE, IVORY, a), 0.2)


def vis(t: float, t0: float, t1: float | None = None, dur: float = 0.5) -> float:
    """Opacity: fade in at t0 and, when t1 is given, fade out at t1."""
    a = fade(t, t0, dur)
    return a * (1 - fade(t, t1, 0.35)) if t1 is not None else a


def text_block(d, t, t0, xy, text, f, color, width, lh=1.22, rise=14, t1=None, bg=IVORY):
    a = vis(t, t0, t1)
    if a <= 0:
        return xy[1]
    x, y = xy
    y += (1 - fade(t, t0, 0.5)) * rise
    for line in wrap(text, f, width):
        d.text((x, y), line, font=f, fill=mix(color, bg, a))
        y += f.size * lh
    return y


def stat(d, t, t0, x, y, value, label, color=FOREST, size=64, width=LW, t1=None):
    a = vis(t, t0, t1)
    if a <= 0:
        return
    y += (1 - fade(t, t0, 0.5)) * 12
    d.text((x, y), value, font=serif(size), fill=mix(color, IVORY, a))
    yy = y + size * 1.08
    for line in wrap(label, sans(21), width):
        d.text((x, yy), line, font=sans(21), fill=mix(MUTED, IVORY, a))
        yy += 28


def caption(d: ImageDraw.ImageDraw, scenes: list[Scene], T: float) -> None:
    for s in scenes:
        for c in s.cues:
            if c.start - 0.05 <= T <= c.show_end:
                a = min(fade(T, c.start - 0.05, 0.12), 1 - fade(T, c.show_end - 0.12, 0.12))
                f = sans_m(36)
                lines = wrap(c.caption, f, 1500)
                y = 1012 - len(lines) * 46
                for ln in lines:
                    d.text((W / 2, y), ln, font=f, fill=mix(FOREST, IVORY, a), anchor="ma")
                    y += 46
                return


def card(d, box, a: float, fill=APPBG) -> None:
    d.rectangle(box, fill=mix(fill, IVORY, a), outline=mix(GRID, IVORY, a))


def dashed(d, x0, y0, x1, y1, fill, width=2, dash=10, gap=8) -> None:
    n = math.hypot(x1 - x0, y1 - y0)
    k = 0.0
    while k < n:
        e = min(k + dash, n)
        d.line(
            (
                x0 + (x1 - x0) * k / n,
                y0 + (y1 - y0) * k / n,
                x0 + (x1 - x0) * e / n,
                y0 + (y1 - y0) * e / n,
            ),
            fill=fill,
            width=width,
        )
        k += dash + gap



# ----------------------------------------------------------------------------- citation card
def citation_card() -> Image.Image:
    """Typeset title card of the article (2272 x 1440, same frame as the figures)."""
    k = 2
    im = Image.new("RGB", (2272, 1440), APPBG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 2272, 14), fill=FOREST)
    tracked(d, (120, 110), "REVISTA FT  ·  VOLUME 27  ·  ISSUE 119  ·  FEBRUARY 2023", mono_m(30), BRONZE, 0.16)
    tracked(d, (120, 160), "ENGENHARIA DE PRODUÇÃO  ·  ISSN 1678-0817", mono(26), MUTED, 0.16)
    y = 260
    title = (
        "O método SLP simplificado aplicado a proposição de melhorias no arranjo físico de "
        "uma marmoraria localizada em Poté-MG"
    )
    for ln in wrap(title, serif(84), 2000):
        d.text((120, y), ln, font=serif(84), fill=FOREST)
        y += 100
    y += 30
    gloss = "Simplified SLP applied to proposing layout improvements for a marble shop in Poté, Brazil"
    for ln in wrap(gloss, serif_i(48), 2000):
        d.text((120, y), ln, font=serif_i(48), fill=MUTED)
        y += 60
    y += 60
    d.line((120, y, 2152, y), fill=GRID, width=2 * k)
    y += 50
    d.text((120, y), "Alany Teixeira Rodrigues   ·   Stephany Alves Moreira", font=sans_sb(46), fill=TEXT)
    y += 76
    d.text(
        (120, y),
        "Advisor: Prof. Me. Wevergton Lopes Hermsdorff   ·   Co-advisor: Prof. Me. Everton Costa Santos",
        font=sans(34),
        fill=MUTED,
    )
    y += 110
    d.text((120, y), "DOI 10.5281/zenodo.7682790", font=mono_m(38), fill=FOREST)
    lab = "CC BY 4.0"
    wl = mono_m(30).getlength(lab) + 60
    d.rounded_rectangle((2152 - wl, y - 6, 2152, y + 50), radius=28, outline=BRONZE, width=3)
    d.text((2152 - wl / 2, y + 22), lab, font=mono_m(30), fill=BRONZE, anchor="mm")
    return im


# ----------------------------------------------------------------------------- scenes
FULL = Cam(1136, 720, 2272)


def u(*v: float) -> tuple[float, ...]:
    """Figure design units (1136 x 720 grid) to figure pixels."""
    return tuple(x * 2 for x in v)


def blend_views(a: Image.Image, b: Image.Image, e: float) -> Image.Image:
    return a if e <= 0 else b if e >= 1 else Image.blend(a, b, e)


def sc_problem(img, d, s: Scene, t, f: Facts):
    chrome(img, d)
    kicker(d, t, 0.1, "01", "THE PROBLEM")
    y = text_block(d, t, s.c(0), (LX, 262), "A marble shop with", serif(52), FOREST, LW, 1.1)
    text_block(d, t, s.c(0) + 0.3, (LX, y), "no defined layout", serif_i(52), BRONZE, LW, 1.1)
    text_block(
        d,
        t,
        s.c(0) + 0.8,
        (LX, 430),
        "Poté, Minas Gerais, Brazil. Countertops, sinks, washbasins and stairs cut from marble, "
        "granite and synthetic stone, made to order.",
        sans(24),
        MUTED,
        LW,
        1.4,
    )
    text_block(
        d,
        t,
        s.at("slabs") - 0.1,
        (LX, 640),
        "Site visits from January 2022 (Section 4.2). The article does not name the company.",
        sans(20),
        MUTED,
        LW,
        1.4,
    )
    e = ease(t / 5.0)
    v = panel_view("gen:citation", cam_at(Cam(1136, 720, 2272), Cam(1100, 700, 2120), e), [])
    img.paste(v, (PX, PY))
    sw = s.c(1) - 0.5
    b = fade(t, sw, 0.6)
    if b > 0:
        ov = Image.new("RGB", (PW, PH), FOREST)
        od = ImageDraw.Draw(ov)
        tracked(od, (56, 50), "THE SHOP, AS PUBLISHED", mono_m(17), SAGE, 0.2)
        fx = f.s.facts
        rows = [
            ("PEOPLE", fx["employees_total"], "5 in production, 1 in the office"),
            ("AREA", f"{fx['total_area']} m²", f"{fx['production_area']} m² of it is production area"),
            ("ON SITE", "", ""),
        ]
        starts = [s.at("Six"), s.at("two hundred"), s.at("slabs")]
        for i, (k, val, note) in enumerate(rows):
            a = fade(t, starts[i], 0.55)
            if a <= 0:
                continue
            y = 130 + i * 178 + (1 - a) * 12
            tracked(od, (92, y), k, mono_m(16), mix(BRONZE, FOREST, a), 0.2)
            if val:
                od.text((92, y + 30), val, font=serif(84), fill=mix(IVORY, FOREST, a))
                od.text((520, y + 70), note, font=sans(22), fill=mix(SAGE, FOREST, a))
            else:
                for j, ln in enumerate(
                    (
                        "Stone slabs stored outdoors, exposed to rain and sun.",
                        "Small, close work posts: hand tools mixed up and damaged.",
                        "Too much machinery in the production area, no place for it.",
                    )
                ):
                    aj = fade(t, starts[i] + j * 0.5, 0.5)
                    od.text((92, y + 40 + j * 44), ln, font=sans(26), fill=mix(IVORY, FOREST, aj))
        img.paste(Image.blend(img.crop((PX, PY, PX + PW, PY + PH)), ov, b), (PX, PY))
    frame_panel(img)


def sc_method(img, d, s: Scene, t, f: Facts):
    chrome(img, d)
    kicker(d, t, 0.1, "02", "METHOD")
    text_block(d, t, 0.2, (LX, 262), "Simplified SLP, in six steps.", serif(48), FOREST, LW, 1.12)
    text_block(
        d,
        t,
        0.7,
        (LX, 400),
        "Muther and Wheeler's version of Systematic Layout Planning for small areas. The shop's "
        "205 m² fits its range.",
        sans(23),
        MUTED,
        LW,
        1.4,
    )
    text_block(
        d,
        t,
        s.at("production records") - 0.2,
        (LX, 590),
        "Data: six products, production records from 6 July to 22 December 2021.",
        sans_m(22),
        BRONZE,
        LW,
        1.4,
    )
    cw = (1056 - 5 * 16) / 6
    dur = max(1.0, s.end - s.start - 1.6)
    hl = []
    for i in range(6):
        x = 40 + i * (cw + 16)
        t0 = 0.6 + i * dur / 6
        hl.append((u(x - 4, 186, x + cw + 4, 544), vis(t, t0, t0 + dur / 6 + 0.2)))
    cam = cam_at(Cam(1136, 760, 2272), Cam(1136, 740, 2200), ease(t / 6))
    img.paste(panel_view("fig:fig00_simplified_slp_steps", cam, hl), (PX, PY))
    frame_panel(img)


def sc_relate(img, d, s: Scene, t, f: Facts):
    chrome(img, d)
    kicker(d, t, 0.1, "03", "RELATIONSHIPS")
    p = f.s.percentiles
    text_block(
        d,
        t,
        s.c(0),
        (LX, 262),
        "From-To chart of six products, then ratings A, E, I, O, U at the flow percentiles "
        f"{p[0.2]:.1f}, {p[0.4]:.1f}, {p[0.6]:.1f} and {p[0.8]:.1f}.",
        sans(23),
        MUTED,
        LW,
        1.4,
    )
    stat(
        d,
        t,
        s.c(1) + 0.1,
        LX,
        430,
        "283",
        "items moved on each of the first two moves, rated A: sizing to marble saw, marble saw "
        "to bench saw",
        color=BRONZE,
        size=68,
    )
    stat(
        d,
        t,
        s.c(2) + 0.1,
        LX,
        640,
        "X",
        "office and break room against the saws, finishing and polishing. Reason 6: noise and "
        "dirt",
        size=68,
    )
    t_pct = s.at("percentiles") - 0.2
    e1 = ease((t - t_pct) / 0.6)
    e2 = ease((t - s.c(2) + 0.3) / 0.6)
    if e1 < 1:
        cam = cam_at(FULL, Cam(1180, 760, 2150), ease(t / 3))
        v = panel_view("fig:fig02_from_to_chart", cam, [])
    else:
        v = None
    if e1 > 0 and e2 < 1:
        cam = cam_at(FULL, Cam(1200, 640, 2060), ease((t - s.c(1) + 0.2) / 1.6))
        hl = [(u(130, 190, 1070, 284), vis(t, s.c(1) + 0.3, s.c(2)))]
        w = panel_view("fig:fig03_percentile_ratings", cam, hl)
        v = w if v is None else blend_views(v, w, e1)
    if e2 > 0:
        cam = cam_at(FULL, Cam(1060, 880, 1960), ease((t - s.c(2)) / 1.6))
        hl = [(u(296, 514, 764, 612), fade(t, s.c(2) + 0.9))]
        w = panel_view("fig:fig04_relationship_chart", cam, hl)
        v = blend_views(v, w, e2) if v is not None else w
    img.paste(v, (PX, PY))
    frame_panel(img)


def sc_alternatives(img, d, s: Scene, t, f: Facts):
    chrome(img, d)
    kicker(d, t, 0.1, "04", "ALTERNATIVES")
    text_block(d, t, 0.2, (LX, 262), "Three layouts, two tests.", serif(48), FOREST, LW, 1.12)
    text_block(
        d,
        t,
        s.at("scored") - 0.2,
        (LX, 380),
        "Weighted factors (Quadro 7): five factors, weights 5 to 10, set with the production "
        "manager. Ratings worth A 4, E 3, I 2, O 1.",
        sans(22),
        MUTED,
        LW,
        1.4,
    )
    text_block(
        d,
        t,
        s.at("measured") - 0.2,
        (LX, 560),
        "Travel (Table 6): four legs measured in AutoCAD between activity centers.",
        sans(22),
        MUTED,
        LW,
        1.4,
    )
    hl = []
    for k in range(3):
        x = 70 + k * 346
        t0 = s.at("three") + 0.2 + k * 0.45
        hl.append((u(x - 10, 118, x + 310, 560), vis(t, t0, s.at("scored") + 0.2)))
    cam = cam_at(FULL, Cam(1136, 700, 2200), ease(t / 5))
    img.paste(panel_view("fig:fig06_layout_alternatives", cam, hl), (PX, PY))
    frame_panel(img)


def sc_findings(img, d, s: Scene, t, f: Facts):
    chrome(img, d)
    kicker(d, t, 0.1, "05", "FINDINGS")
    st = f.s
    stat(
        d,
        t,
        s.c(0) + 0.1,
        LX,
        262,
        f"{st.total('C')} points",
        f"Layout C, weighted factor score (B {st.total('B')}, A {st.total('A')})",
        color=BRONZE,
        size=68,
    )
    stat(
        d,
        t,
        s.c(1) + 0.1,
        LX,
        452,
        f"{st.distance('C'):.2f} m",
        f"Layout C, four measured legs: the shortest (A {st.distance('A'):.2f}, "
        f"B {st.distance('B'):.2f})",
        size=68,
    )
    text_block(
        d,
        t,
        s.c(2) + 0.1,
        (LX, 650),
        "Proposed, not implemented in the study. The article reports no measurements after a "
        "change.",
        sans_m(22),
        TEXT,
        LW,
        1.4,
    )
    e2 = ease((t - s.c(2) + 0.2) / 0.6)
    v = None
    if e2 < 1:
        cam = cam_at(FULL, Cam(900, 700, 1900), ease((t - 0.3) / 1.6))
        cam = cam_at(cam, Cam(1700, 720, 1500), ease((t - s.c(1) + 0.2) / 1.4))
        hl = [
            (u(36, 448, 1460 / 2, 500), vis(t, s.c(0) + 0.6, s.c(1))),
            (u(1560 / 2, 690 / 2, 1100, 820 / 2), fade(t, s.c(1) + 0.8)),
        ]
        v = panel_view("fig:fig07_layout_evaluation", cam, hl)
    if e2 > 0:
        cam = cam_at(FULL, Cam(1136, 720, 2180), ease((t - s.c(2)) / 2))
        w = panel_view("fig:fig08_layout_c_flow", cam, [])
        v = blend_views(v, w, e2) if v is not None else w
    img.paste(v, (PX, PY))
    frame_panel(img)


def sc_close(img, d, s: Scene, t, f: Facts):
    a = fade(t, 0.15, 0.6)
    if a > 0:
        lg = logo(140).copy()
        lg.putalpha(lg.getchannel("A").point(lambda v: round(v * a)))
        img.paste(lg, (W // 2 - lg.width // 2, 170), lg)
    d.text((W / 2, 350), PROJECT, font=serif(88), fill=mix(FOREST, IVORY, a), anchor="ma")
    rw = 160 * ease((t - 0.4) / 0.6)
    if rw > 0:
        d.rectangle((W / 2 - rw / 2, 488, W / 2 + rw / 2, 492), fill=BRONZE)
    b = fade(t, 0.5)
    tracked(
        d, (W / 2, 516), "SIGNAL & STRUCTURE", mono_m(28), mix(FOREST, IVORY, b), 0.3, anchor="m"
    )
    d.text(
        (W / 2, 578),
        "Undergraduate thesis in production engineering: Simplified Systematic Layout Planning "
        "for a real marble shop",
        font=sans(24),
        fill=mix(MUTED, IVORY, b),
        anchor="ma",
    )
    c = fade(t, s.at("Published") + 0.2)
    d.text(
        (W / 2, 646),
        "Rodrigues, A. T.; Moreira, S. A. (2023). Revista FT 27(119). DOI 10.5281/zenodo.7682790",
        font=sans_m(23),
        fill=mix(BRONZE, IVORY, c),
        anchor="ma",
    )
    e = fade(t, s.at("FlowForge") - 0.2)
    d.text(
        (W / 2, 712),
        "github.com/stephanyalves-eng/tcc-simplified-slp",
        font=mono(22),
        fill=mix(MUTED, IVORY, e),
        anchor="ma",
    )
    d.text(
        (W / 2, 752),
        "Computational extension: github.com/stephanyalves-eng/flowforge-slp",
        font=mono(22),
        fill=mix(MUTED, IVORY, e),
        anchor="ma",
    )


SCENES = {
    "problem": sc_problem,
    "method": sc_method,
    "relate": sc_relate,
    "alternatives": sc_alternatives,
    "findings": sc_findings,
    "close": sc_close,
}

def scene_frame(s: Scene, T: float, f: Facts) -> Image.Image:
    img = Image.new("RGB", (W, H), IVORY)
    d = ImageDraw.Draw(img)
    SCENES[s.id](img, d, s, T - s.start, f)
    return img


def frame(scenes: list[Scene], T: float, f: Facts, captions: bool) -> Image.Image:
    i = next((k for k, s in enumerate(scenes) if s.end > T), len(scenes) - 1)
    s = scenes[i]
    img = scene_frame(s, T, f)
    if i > 0 and T - s.start < XFADE:
        prev = scene_frame(scenes[i - 1], T, f)
        img = Image.blend(prev, img, ease((T - s.start) / XFADE))
    if captions:
        caption(ImageDraw.Draw(img), scenes, T)
    return img


# ----------------------------------------------------------------------------- outputs
def thumbnail(f: Facts) -> None:
    img = Image.new("RGB", (W, H), IVORY)
    d = ImageDraw.Draw(img)
    chrome(img, d)
    tracked(d, (LX, 222), "FACILITY LAYOUT  ·  PUBLISHED STUDY", mono_m(20), BRONZE, 0.2)
    y = 272
    for ln, fnt, col in (
        ("A marble shop", serif(64), FOREST),
        ("layout, planned", serif(64), FOREST),
        ("with Simplified SLP", serif_i(64), BRONZE),
    ):
        d.text((LX, y), ln, font=fnt, fill=col)
        y += 76
    st = f.s
    for i, ln in enumerate(
        (
            f"Poté, Brazil: {st.facts['total_area']} m², {st.facts['employees_total']} people.",
            f"Three layouts. C: {st.total('C')} points, {st.distance('C'):.2f} m.",
            "Revista FT, 2023. Layout C proposed.",
        )
    ):
        d.text((LX, y + 40 + i * 42), ln, font=sans(26), fill=MUTED)
    v = panel_view("fig:fig06_layout_alternatives", FULL, [(u(752, 118, 1072, 560), 1.0)])
    img.paste(v, (PX, PY))
    frame_panel(img)
    img.save(OUT / f"{NAME}-thumbnail.png", optimize=True)


def render(scenes, total, f, captions, out: Path, audio: Path) -> None:
    n = int(round(total * FPS))
    tmp = out.with_suffix(".partial.mp4")
    cmd = [
        FF,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        str(audio),
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-crf",
        "18",
        "-profile:v",
        "high",
        "-level",
        "4.1",
        "-x264-params",
        "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-pix_fmt",
        "yuv420p",
        "-g",
        str(FPS * 2),
        "-bf",
        "2",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-t",
        f"{n / FPS:.3f}",
        "-movflags",
        "+faststart",
        str(tmp),
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert p.stdin
    for k in range(n):
        p.stdin.write(frame(scenes, k / FPS, f, captions).tobytes())
        if k % (FPS * 5) == 0:
            print(f"  {k / FPS:5.1f}s / {total:.1f}s", flush=True)
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg failed")
    try:
        os.replace(tmp, out)
    except PermissionError:
        sys.exit(
            f"{out.name} is open in another program; close it and rename {tmp.name} to {out.name}."
        )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft-voice", default="Microsoft Zira Desktop")
    ap.add_argument("--draft-rate", type=int, default=0)
    ap.add_argument(
        "--elevenlabs-voice", help="generate missing clips with this ElevenLabs voice name"
    )
    ap.add_argument("--elevenlabs-model", default="eleven_multilingual_v2")
    ap.add_argument("--stability", type=float, default=0.55)
    ap.add_argument("--similarity", type=float, default=0.7)
    ap.add_argument(
        "--speed", type=float, default=1.12, help="ElevenLabs speaking speed (0.7 to 1.2)"
    )
    ap.add_argument("--stills", action="store_true", help="write key frames to .cache/stills only")
    ap.add_argument(
        "--no-captions",
        action="store_true",
        help="also render a version without burned-in captions",
    )
    a = ap.parse_args()
    f = load_facts()
    check_narration(f)
    if a.elevenlabs_voice:
        elevenlabs_takes(a.elevenlabs_voice, a.elevenlabs_model, a.stability, a.similarity, a.speed)
    scenes, total, source = build_timeline(a.draft_voice, a.draft_rate)
    print(f"narration: {source}; duration {total:.2f} s")
    if a.stills:
        st = CACHE / "stills"
        st.mkdir(parents=True, exist_ok=True)
        for s in scenes:
            for k, T in enumerate((s.start + 0.2, (s.start + s.end) / 2, s.end - 0.1)):
                frame(scenes, T, f, True).save(st / f"{s.id}_{k}.png")
        thumbnail(f)
        return
    audio = write_narration(scenes, total)
    write_subtitles(scenes)
    thumbnail(f)
    render(scenes, total, f, True, OUT / f"{NAME}.mp4", audio)
    if a.no_captions:
        render(scenes, total, f, False, OUT / f"{NAME}-nocaptions.mp4", audio)
    (OUT / f"{NAME}.render.json").write_text(
        json.dumps(
            {
                "duration_s": round(total, 3),
                "fps": FPS,
                "size": [W, H],
                "narration": source,
                "cues": [
                    {"id": c.id, "start": round(c.start, 3), "end": round(c.end, 3)}
                    for s in scenes
                    for c in s.cues
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print("done")


if __name__ == "__main__":
    main()
