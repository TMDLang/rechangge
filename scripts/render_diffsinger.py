#!/usr/bin/env python3
"""Render Chinese singing voice audio from a Re:chànggē TMD song folder using DiffSinger ONNX.

Supports modern OpenUtau DiffSinger voicebanks (e.g. Qixuan v2.7.0 with dsdur + dspitch +
dsvariance + acoustic + PC-NSF-HiFiGAN, as well as single-language voicebanks like Ria).

Pipeline:
  1. Export UST from <slug>.tmd (and detect Intro offset if <slug>_piano.tmd exists).
  2. Convert Traditional Chinese lyrics to Mandarin Pinyin:
     - Optional: McBopomofoWeb CLI (`mcbopomofo` on PATH or `MCBOPOMOFO_CLI` env var) for
       Taiwan Traditional Chinese phrase/heteronym disambiguation.
     - Default (cross-platform): phrase-aware `pypinyin` (with Traditional->Simplified
       pre-conversion when available), falling back to macOS CoreFoundation ICU.
     - Always applies `scripts/pinyin_overrides.json` for classical/school-song polyphones.
  3. Map Pinyin -> DiffSinger phonemes via voicebank's dsdict-zh.yaml.
  4. Run ONNX models: dsdur -> dspitch (if present) -> dsvariance -> acoustic -> vocoder.
  5. Mix vocal with piano accompaniment (or output solo vocal) via ffmpeg -> <slug>_diffsinger.mp3.

Usage:
    # Single song folder:
    venv/bin/python scripts/render_diffsinger.py docs/xingong_changgeji/01_meizai_zhonghua

    # Recursive batch render of an entire collection or docs/ (skips up-to-date MP3s):
    venv/bin/python scripts/render_diffsinger.py docs/xingong_changgeji --octave-shift -1 --reverb 0.4
    venv/bin/python scripts/render_diffsinger.py docs/ --force
"""

from __future__ import annotations

import argparse
import ctypes
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata

import numpy as np
import onnxruntime as ort
import soundfile as sf
import yaml


REPO_ROOT = Path(__file__).resolve().parent.parent
OVERRIDES_PATH = REPO_ROOT / "scripts" / "pinyin_overrides.json"
DEFAULT_DIFFSINGER_HOME = Path(
    os.environ.get("DIFFSINGER_HOME", Path.home() / ".local" / "share" / "diffsinger")
)

# ---------------------------------------------------------------------------
# Chinese -> Pinyin converter (optional McBopomofoWeb CLI -> pypinyin -> ICU)
# ---------------------------------------------------------------------------

_CF_READY = False
_CF = None


def _init_cf_icu() -> bool:
    global _CF_READY, _CF
    if _CF_READY:
        return _CF is not None
    _CF_READY = True
    if sys.platform != "darwin":
        return False
    try:
        cf = ctypes.CDLL(
            "/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation"
        )
        cf.CFStringCreateWithCString.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_uint32,
        ]
        cf.CFStringCreateWithCString.restype = ctypes.c_void_p
        cf.CFStringCreateMutableCopy.argtypes = [
            ctypes.c_void_p,
            ctypes.c_long,
            ctypes.c_void_p,
        ]
        cf.CFStringCreateMutableCopy.restype = ctypes.c_void_p
        cf.CFStringTransform.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_bool,
        ]
        cf.CFStringTransform.restype = ctypes.c_bool
        cf.CFStringGetCString.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_long,
            ctypes.c_uint32,
        ]
        cf.CFStringGetCString.restype = ctypes.c_bool
        cf.CFRelease.argtypes = [ctypes.c_void_p]
        cf.CFRelease.restype = None
        _CF = cf
        return True
    except OSError:
        _CF = None
        return False


def _cf_transform(text: str, transform_name: bytes) -> str | None:
    if not _init_cf_icu() or _CF is None:
        return None
    kCFStringEncodingUTF8 = 0x08000100
    src = _CF.CFStringCreateWithCString(
        None, text.encode("utf-8"), kCFStringEncodingUTF8
    )
    if not src:
        return None
    mut = _CF.CFStringCreateMutableCopy(None, 0, src)
    _CF.CFRelease(src)
    if not mut:
        return None
    try:
        t_ref = _CF.CFStringCreateWithCString(
            None, transform_name, kCFStringEncodingUTF8
        )
        _CF.CFStringTransform(mut, None, t_ref, False)
        _CF.CFRelease(t_ref)
        buf = ctypes.create_string_buffer(max(256, len(text) * 16))
        if _CF.CFStringGetCString(mut, buf, len(buf), kCFStringEncodingUTF8):
            return buf.value.decode("utf-8")
        return None
    finally:
        _CF.CFRelease(mut)


def _cf_transform_to_latin(text: str) -> str | None:
    return _cf_transform(text, b"Any-Latin")


def _trad_to_simp(text: str) -> str:
    """Best-effort 1:1 Traditional->Simplified conversion so pypinyin phrase dict matches."""
    try:
        import opencc  # type: ignore[import-not-found]

        conv = opencc.OpenCC("t2s")
        out = conv.convert(text)
        if len(out) == len(text):
            return out
    except Exception:
        pass
    out = _cf_transform(text, b"Traditional-Simplified")
    if out and len(out) == len(text):
        return out
    return text


def _resolve_mcbopomofo_cmd() -> list[str] | None:
    """Resolve optional McBopomofoWeb CLI from MCBOPOMOFO_CLI env var or PATH."""
    env_cli = os.environ.get("MCBOPOMOFO_CLI", "").strip()
    if env_cli:
        cli_path = Path(env_cli).expanduser()
        if cli_path.is_file():
            if cli_path.suffix.lower() in {".js", ".mjs", ".cjs"}:
                node_bin = shutil.which("node")
                if node_bin:
                    return [node_bin, str(cli_path), "text-to-pinyin"]
            else:
                return [str(cli_path), "text-to-pinyin"]
    bin_path = shutil.which("mcbopomofo")
    if bin_path:
        return [bin_path, "text-to-pinyin"]
    return None


def _mcbopomofo_to_pinyin(chars: list[str]) -> list[str | None] | None:
    cmd = _resolve_mcbopomofo_cmd()
    if not cmd:
        return None
    try:
        proc = subprocess.run(
            cmd,
            input="".join(chars),
            text=True,
            capture_output=True,
            timeout=15,
            check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    tokens = [t for t in re.split(r"\s+", proc.stdout.strip()) if t]
    if len(tokens) != len(chars):
        return None
    out: list[str | None] = []
    for tok in tokens:
        norm = _normalize_pinyin_syllable(tok)
        out.append(norm if norm else None)
    return out


def _pypinyin_phrase_to_pinyin(chars: list[str]) -> list[str | None] | None:
    try:
        from pypinyin import Style, lazy_pinyin
    except ImportError:
        return None
    text = _trad_to_simp("".join(chars))
    pys = lazy_pinyin(text, style=Style.NORMAL, v_to_u=False)
    if len(pys) != len(chars):
        return None
    out: list[str | None] = []
    for py in pys:
        norm = _normalize_pinyin_syllable(py)
        out.append(norm if norm else None)
    return out


def _normalize_pinyin_syllable(raw: str) -> str:
    """Convert accented pinyin syllable to ASCII dsdict-zh grapheme (preserving lv/nv/lve/nve)."""
    s = raw.strip().lower()
    s = unicodedata.normalize("NFC", s)
    has_umlaut = any(ch in s for ch in "üǖǘǚǜ")
    s = (
        s.replace("ǖ", "v")
        .replace("ǘ", "v")
        .replace("ǚ", "v")
        .replace("ǜ", "v")
        .replace("ü", "v")
    )
    s = "".join(
        ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn"
    )
    s = re.sub(r"[^a-z]", "", s)
    if has_umlaut and s.startswith(("j", "q", "x", "y")):
        s = s.replace("v", "u")
    aliases = {
        "lue": "lve",
        "nue": "nve",
        "luu": "lv",
        "nuu": "nv",
        "r": "er",
        "ng": "en",
    }
    return aliases.get(s, s)


def _load_overrides() -> tuple[dict[str, list[str]], dict[str, str]]:
    if not OVERRIDES_PATH.is_file():
        return {}, {}
    data = json.loads(OVERRIDES_PATH.read_text(encoding="utf-8"))
    words = {
        k: [str(x).lower() for x in v] for k, v in (data.get("words") or {}).items()
    }
    chars = {k: str(v).lower() for k, v in (data.get("chars") or {}).items()}
    return words, chars


def chinese_chars_to_pinyin(
    chars: list[str], *, pinyin_engine: str = "auto"
) -> list[str]:
    """Convert a list of single Chinese characters to Mandarin pinyin syllables."""
    words_ov, chars_ov = _load_overrides()
    n = len(chars)
    result: list[str | None] = [None] * n
    full_text = "".join(chars)

    if pinyin_engine in ("auto", "mcbopomofo"):
        mc_out = _mcbopomofo_to_pinyin(chars)
        if mc_out:
            result = mc_out
        elif pinyin_engine == "mcbopomofo":
            raise RuntimeError(
                "McBopomofoWeb CLI not found. Install `mcbopomofo` on PATH or set MCBOPOMOFO_CLI."
            )

    if any(r is None for r in result) and pinyin_engine in ("auto", "pypinyin"):
        py_out = _pypinyin_phrase_to_pinyin(chars)
        if py_out:
            for i in range(n):
                if result[i] is None and py_out[i]:
                    result[i] = py_out[i]
        elif pinyin_engine == "pypinyin":
            raise RuntimeError("pypinyin is not installed in the current Python environment.")

    if any(r is None for r in result) and pinyin_engine in ("auto", "icu"):
        icu_out = _cf_transform_to_latin(full_text)
        if icu_out:
            tokens = [t for t in re.split(r"\s+", icu_out.strip()) if t]
            if len(tokens) == n:
                for i, tok in enumerate(tokens):
                    if result[i] is None:
                        result[i] = _normalize_pinyin_syllable(tok)

    for i, ch in enumerate(chars):
        if result[i]:
            continue
        single = _cf_transform_to_latin(ch)
        if single:
            norm = _normalize_pinyin_syllable(single)
            if norm:
                result[i] = norm
                continue
        try:
            from pypinyin import Style, lazy_pinyin

            py = lazy_pinyin(_trad_to_simp(ch), style=Style.NORMAL, v_to_u=False)
            if py:
                result[i] = _normalize_pinyin_syllable(py[0])
        except ImportError:
            pass

    for i, ch in enumerate(chars):
        if ch in chars_ov:
            result[i] = chars_ov[ch]

    sorted_words = sorted(words_ov.items(), key=lambda kv: len(kv[0]), reverse=True)
    for word, pinyins in sorted_words:
        wlen = len(word)
        if wlen != len(pinyins):
            continue
        start = 0
        while True:
            idx = full_text.find(word, start)
            if idx == -1:
                break
            for k in range(wlen):
                result[idx + k] = pinyins[k]
            start = idx + 1

    return [r or "a" for r in result]


# ---------------------------------------------------------------------------
# UST Parsing
# ---------------------------------------------------------------------------


@dataclass
class UstNote:
    length_ticks: int
    lyric: str
    midi: int

    @property
    def is_rest(self) -> bool:
        return self.lyric in ("R", "r", "", "SP", "a")

    @property
    def is_melisma(self) -> bool:
        return self.lyric in ("-", "ー")


def parse_ust(ust_path: Path) -> tuple[float, list[UstNote]]:
    tempo = 120.0
    notes: list[UstNote] = []
    section = ""
    cur: dict[str, str] = {}

    def flush() -> None:
        if section.startswith("#") and section[1:].isdigit():
            length = int(cur.get("Length", "0"))
            lyric = cur.get("Lyric", "").strip()
            midi = int(cur.get("NoteNum", "60"))
            if length > 0:
                notes.append(UstNote(length_ticks=length, lyric=lyric, midi=midi))

    for raw_line in ust_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            flush()
            section = line[1:-1]
            cur = {}
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip()
            if section == "#SETTING" and k == "Tempo":
                tempo = float(v)
            else:
                cur[k] = v
    flush()
    return tempo, notes


def _realign_ust_notes_to_midi(
    tmd_path: Path, notes: list[UstNote]
) -> list[UstNote]:
    """Re-anchor UST note start ticks to `tmd -m` MIDI note-on ticks.

    `tmd -u` does not overlap `@|-1|` anacrusis bars on repeated stanzas the way
    `tmd -m` / `tmd -w` do, causing multi-stanza pickup songs to drift late by
    one pickup-rest per repeat. Rebuilding the rest gaps from `tmd -m` keeps
    every single note across every stanza locked to the exact `tmd -w` timeline.
    """
    non_rest = [n for n in notes if not n.is_rest]
    if not non_rest:
        return notes

    try:
        with tempfile.TemporaryDirectory() as tmp:
            mid_path = Path(tmp) / "align.mid"
            subprocess.run(
                ["tmd", str(tmd_path), "-m", str(mid_path)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            tpq, tracks = _read_midi_note_tracks(mid_path)
    except Exception:
        return notes

    if not tracks or tpq <= 0:
        return notes

    # Pick the track matching the UST non-rest note count & pitches
    m_track = tracks[0]
    if len(m_track) != len(non_rest):
        return notes
    if any(m_track[i][1] != non_rest[i].midi for i in range(len(non_rest))):
        return notes

    scale = 480.0 / float(tpq)
    midi_ticks = [int(round(t * scale)) for t, _ in m_track]

    rebuilt: list[UstNote] = []
    cur_tick = 0
    for i, n in enumerate(non_rest):
        target_tick = midi_ticks[i]
        if target_tick > cur_tick:
            rebuilt.append(
                UstNote(length_ticks=target_tick - cur_tick, lyric="R", midi=60)
            )
            cur_tick = target_tick
        dur = n.length_ticks
        if i + 1 < len(non_rest):
            next_tick = midi_ticks[i + 1]
            if cur_tick + dur > next_tick and next_tick > cur_tick:
                dur = next_tick - cur_tick
        if dur > 0:
            rebuilt.append(UstNote(length_ticks=dur, lyric=n.lyric, midi=n.midi))
            cur_tick += dur

    # Preserve trailing rest if present in original UST
    if notes and notes[-1].is_rest and notes[-1].length_ticks > 0:
        rebuilt.append(notes[-1])

    return rebuilt


def export_ust_from_tmd(tmd_path: Path, out_ust: Path) -> tuple[float, list[UstNote]]:
    subprocess.run(
        ["tmd", str(tmd_path), "-u", str(out_ust)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    tempo, notes = parse_ust(out_ust)
    notes = _realign_ust_notes_to_midi(tmd_path, notes)
    return tempo, notes


def _first_sung_tick(notes: list[UstNote]) -> int:
    """Return cumulative ticks before the first actual sung lyric note."""
    ticks = 0
    for n in notes:
        if n.is_rest or n.is_melisma:
            ticks += n.length_ticks
        else:
            break
    return ticks


def _read_midi_note_tracks(mid_path: Path) -> tuple[int, list[list[tuple[int, int]]]]:
    """Parse Standard MIDI File into (ticks_per_quarter, list of [(tick, midi_note)] per track)."""
    data = mid_path.read_bytes()
    tpq = struct.unpack(">H", data[12:14])[0]
    pos = 14
    tracks: list[list[tuple[int, int]]] = []
    while pos + 8 <= len(data):
        _, clen = struct.unpack(">4sI", data[pos : pos + 8])
        pos += 8
        tr = data[pos : pos + clen]
        pos += clen
        i = 0
        tick = 0
        status = 0
        notes: list[tuple[int, int]] = []
        while i < len(tr):
            delta = 0
            while i < len(tr):
                b = tr[i]
                i += 1
                delta = (delta << 7) | (b & 0x7F)
                if not (b & 0x80):
                    break
            tick += delta
            if i >= len(tr):
                break
            if tr[i] & 0x80:
                status = tr[i]
                i += 1
            cmd = status & 0xF0
            if cmd == 0x90:
                n, v = tr[i], tr[i + 1]
                i += 2
                if v > 0:
                    notes.append((tick, n))
            elif cmd in (0x80, 0xA0, 0xB0, 0xE0):
                i += 2
            elif cmd in (0xC0, 0xD0):
                i += 1
            elif status == 0xFF:
                i += 1  # meta type
                ml = 0
                while i < len(tr):
                    b = tr[i]
                    i += 1
                    ml = (ml << 7) | (b & 0x7F)
                    if not (b & 0x80):
                        break
                i += ml
            elif status in (0xF0, 0xF7):
                ml = 0
                while i < len(tr):
                    b = tr[i]
                    i += 1
                    ml = (ml << 7) | (b & 0x7F)
                    if not (b & 0x80):
                        break
                i += ml
        if notes:
            tracks.append(notes)
    return tpq, tracks


def _extract_tmd_flow(tmd_path: Path) -> list[str]:
    """Return the playback section sequence from a TMD file's `-> ... -> #` line."""
    for raw in tmd_path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = raw.strip()
        if s.startswith("->"):
            parts = [p.strip() for p in s.split("->") if p.strip() and p.strip() != "#"]
            return parts
    return []


def detect_vocal_offset_seconds(
    main_tmd: Path, main_notes: list[UstNote], main_tempo: float, piano_tmd: Path
) -> float:
    """Align vocal_wav (synthesized from main_tmd UST) to the exact piano.mp3 timeline.

    Uses `tmd -m` (same timeline engine as `tmd -w`) to locate the exact tick where the
    sung melody begins in piano_tmd, avoiding anacrusis/pickup drift caused by rest-bar
    collapsing differences between `tmd -u` and `tmd -w`.
    """
    main_first_ust_tick = _first_sung_tick(main_notes)
    main_flow = _extract_tmd_flow(main_tmd)
    piano_flow = _extract_tmd_flow(piano_tmd)
    same_flow = bool(main_flow and main_flow == piano_flow)
    has_extra_intro = (
        bool(main_flow and piano_flow)
        and len(piano_flow) > len(main_flow)
        and piano_flow[-len(main_flow) :] == main_flow
    )

    try:
        with tempfile.TemporaryDirectory() as tmp:
            m_mid = Path(tmp) / "main.mid"
            p_mid = Path(tmp) / "piano.mid"
            subprocess.run(
                ["tmd", str(main_tmd), "-m", str(m_mid)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            subprocess.run(
                ["tmd", str(piano_tmd), "-m", str(p_mid)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            tpq, m_tracks = _read_midi_note_tracks(m_mid)
            _, p_tracks = _read_midi_note_tracks(p_mid)

        if m_tracks and p_tracks:
            sec_per_tick = 60.0 / (main_tempo * float(tpq))
            # When main_tmd and piano_tmd share the exact same playback flow (no extra Intro
            # section in piano_tmd), main.mid and piano.mid are already locked to the exact
            # same timeline; only reconcile any tmd -u vs tmd -m pickup-tick difference.
            if same_flow:
                main_first_midi_tick = m_tracks[0][0][0]
                return (main_first_midi_tick - main_first_ust_tick) * sec_per_tick

            # Build pitch sequence of the first sung phrase from main_notes (skipping rests/'a').
            # Using up to 40 notes prevents false matches against a shorter 4-bar Intro that quotes the opening.
            sung_pitches = [n.midi for n in main_notes if not n.is_rest][:40]
            if not sung_pitches:
                sung_pitches = [n for _, n in m_tracks[0][:40]]
            # PianoRH is the track with highest average pitch
            rh = max(p_tracks, key=lambda t: sum(n for _, n in t) / len(t))
            rh_pitches = [n for _, n in rh]
            # Try progressively shorter prefixes if needed
            for sig_len in (
                min(40, len(sung_pitches)),
                min(24, len(sung_pitches)),
                min(12, len(sung_pitches)),
                min(6, len(sung_pitches)),
            ):
                if sig_len <= 0:
                    continue
                sig = sung_pitches[:sig_len]
                matches = [
                    idx
                    for idx in range(len(rh_pitches) - sig_len + 1)
                    if rh_pitches[idx : idx + sig_len] == sig
                ]
                if matches:
                    # Only skip idx 0 if piano_tmd genuinely has an extra leading Intro section
                    # that quotes the opening melody.
                    chosen_idx = (
                        matches[1]
                        if (has_extra_intro and len(matches) > 1 and matches[0] == 0)
                        else matches[0]
                    )
                    piano_first_tick = rh[chosen_idx][0]
                    return (piano_first_tick - main_first_ust_tick) * sec_per_tick
    except Exception:
        pass

    # Fallback: UST-based alignment
    with tempfile.TemporaryDirectory() as tmp:
        ust = Path(tmp) / "piano.ust"
        piano_tempo, piano_notes = export_ust_from_tmd(piano_tmd, ust)
    piano_first_sec = _first_sung_tick(piano_notes) * (60.0 / (piano_tempo * 480.0))
    main_first_sec = main_first_ust_tick * (60.0 / (main_tempo * 480.0))
    return piano_first_sec - main_first_sec


# ---------------------------------------------------------------------------
# Fast dsdict-zh.yaml & Phoneme Vocab Loaders
# ---------------------------------------------------------------------------


def _load_phoneme_map(path: Path) -> dict[str, int]:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        return {str(k): int(v) for k, v in data.items()}
    lines = [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    return {ph: idx for idx, ph in enumerate(lines)}


def _load_zh_dict_fast(dict_path: Path) -> tuple[dict[str, list[str]], set[str]]:
    """Stream-parse dsdict-zh.yaml quickly (handles 1M+ line multilingual dicts in <0.1s)."""
    zh_dict: dict[str, list[str]] = {}
    vowels: set[str] = set()
    section = ""
    cur_sym = ""
    cur_grapheme: str | None = None
    cur_phonemes: list[str] = []
    in_phonemes = False
    ascii_re = re.compile(r"^[a-z0-9]+$")

    def flush_entry() -> None:
        nonlocal cur_grapheme, cur_phonemes
        if cur_grapheme and cur_phonemes and cur_grapheme not in zh_dict:
            zh_dict[cur_grapheme] = cur_phonemes
        cur_grapheme = None
        cur_phonemes = []

    with dict_path.open("r", encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line in ("symbols:", "'symbols':"):
                section = "symbols"
                continue
            if line in ("entries:", "'entries':"):
                section = "entries"
                continue

            if section == "symbols":
                if line.startswith("- symbol:") or line.startswith("- 'symbol':"):
                    cur_sym = line.split(":", 1)[1].strip().strip("'\"")
                elif line.startswith("type:") or line.startswith("'type':"):
                    sym_type = line.split(":", 1)[1].strip().strip("'\"")
                    if sym_type == "vowel" and cur_sym:
                        vowels.add(cur_sym)
            elif section == "entries":
                if line.startswith("- grapheme:") or line.startswith("- 'grapheme':"):
                    flush_entry()
                    g = line.split(":", 1)[1].strip().strip("'\"").lower()
                    if ascii_re.match(g):
                        cur_grapheme = g
                    else:
                        cur_grapheme = None
                    in_phonemes = False
                elif cur_grapheme is not None:
                    if line.startswith("phonemes:") or line.startswith("'phonemes':"):
                        in_phonemes = True
                    elif in_phonemes and line.startswith("- "):
                        cur_phonemes.append(line[2:].strip().strip("'\""))
                    elif not line.startswith("-"):
                        in_phonemes = False
    flush_entry()
    return zh_dict, vowels


# ---------------------------------------------------------------------------
# DiffSinger ONNX Inference Engine
# ---------------------------------------------------------------------------


def _discover_model_paths(
    diffsinger_home: Path, voicebank_name: str | None
) -> tuple[Path, Path]:
    vb_root = diffsinger_home / "voicebanks"
    voc_root = diffsinger_home / "vocoders"

    all_vbs = sorted(
        p.parent
        for p in vb_root.rglob("dsconfig.yaml")
        if p.parent.name not in ("dsdur", "dspitch", "dsvariance")
    )
    if not all_vbs:
        raise RuntimeError(f"No DiffSinger voicebank found under {vb_root}")

    if voicebank_name:
        matches = [
            p
            for p in all_vbs
            if voicebank_name.lower() in str(p.relative_to(vb_root)).lower()
        ]
        if not matches:
            raise RuntimeError(
                f"Voicebank '{voicebank_name}' not found under {vb_root}"
            )
        vb_dir = matches[0]
    else:
        # Prefer qixuan if installed
        qixuan = [p for p in all_vbs if "qixuan" in str(p).lower()]
        vb_dir = qixuan[0] if qixuan else all_vbs[0]

    dsconfig = yaml.safe_load((vb_dir / "dsconfig.yaml").read_text(encoding="utf-8"))
    voc_name = str(dsconfig.get("vocoder") or "")
    voc_matches = sorted(voc_root.rglob("*.onnx"))
    if not voc_matches:
        raise RuntimeError(f"No ONNX vocoder found under {voc_root}")
    voc_onnx = next(
        (p for p in voc_matches if voc_name and voc_name in p.name), voc_matches[0]
    )
    return vb_dir, voc_onnx


class DiffSingerEngine:
    def __init__(
        self,
        vb_dir: Path,
        voc_onnx: Path,
        *,
        steps: int = 20,
        gender: float = 0.0,
        expr: float = 0.6,
        breathiness_offset: float = 0.0,
        voicing_offset: float = 0.0,
    ) -> None:
        self.vb_dir = vb_dir
        self.voc_onnx = voc_onnx
        self.steps = steps
        self.gender = gender
        self.expr = expr
        self.breathiness_offset = breathiness_offset
        self.voicing_offset = voicing_offset

        self.cfg = yaml.safe_load(
            (vb_dir / "dsconfig.yaml").read_text(encoding="utf-8")
        )
        self.sample_rate = int(self.cfg.get("sample_rate", 44100))
        self.hop_size = int(self.cfg.get("hop_size", 512))
        self.frame_sec = self.hop_size / self.sample_rate
        self.max_depth = float(self.cfg.get("max_depth", 0.6))

        self.ph_to_id = _load_phoneme_map(vb_dir / self.cfg["phonemes"])
        self.sp_id = self.ph_to_id["SP"]

        # Optional language map (e.g. Qixuan multilingual: {"en": 1, "ja": 2, "zh": 3})
        self.zh_lang_id = 0
        if self.cfg.get("languages"):
            lang_map = json.loads(
                (vb_dir / self.cfg["languages"]).read_text(encoding="utf-8")
            )
            self.zh_lang_id = int(lang_map.get("zh", 0))

        # Load Mandarin pinyin -> phoneme dictionary
        dict_path = vb_dir / "dsdur" / "dsdict-zh.yaml"
        if not dict_path.is_file():
            dict_path = vb_dir / "dsdur" / "dsdict.yaml"
        self.zh_dict, self.vowels = _load_zh_dict_fast(dict_path)

        providers = ["CPUExecutionProvider"]
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = max(1, min(6, os.cpu_count() or 4))

        # 1. Duration predictor
        dur_cfg = yaml.safe_load(
            (vb_dir / "dsdur" / "dsconfig.yaml").read_text(encoding="utf-8")
        )
        self.dur_ph_to_id = _load_phoneme_map(vb_dir / "dsdur" / dur_cfg["phonemes"])
        self.sess_dur_ling = ort.InferenceSession(
            str(vb_dir / "dsdur" / dur_cfg["linguistic"]), opts, providers=providers
        )
        self.sess_dur = ort.InferenceSession(
            str(vb_dir / "dsdur" / dur_cfg["dur"]), opts, providers=providers
        )

        # 2. Optional Pitch predictor (e.g. Qixuan dspitch)
        pitch_cfg_path = vb_dir / "dspitch" / "dsconfig.yaml"
        self.has_pitch = pitch_cfg_path.is_file()
        if self.has_pitch:
            pitch_cfg = yaml.safe_load(pitch_cfg_path.read_text(encoding="utf-8"))
            self.pitch_ph_to_id = _load_phoneme_map(
                vb_dir / "dspitch" / pitch_cfg["phonemes"]
            )
            self.sess_pitch_ling = ort.InferenceSession(
                str(vb_dir / "dspitch" / pitch_cfg["linguistic"]),
                opts,
                providers=providers,
            )
            self.sess_pitch = ort.InferenceSession(
                str(vb_dir / "dspitch" / pitch_cfg["pitch"]), opts, providers=providers
            )

        # 3. Variance predictor
        var_cfg = yaml.safe_load(
            (vb_dir / "dsvariance" / "dsconfig.yaml").read_text(encoding="utf-8")
        )
        self.var_ph_to_id = _load_phoneme_map(
            vb_dir / "dsvariance" / var_cfg["phonemes"]
        )
        self.sess_var_ling = ort.InferenceSession(
            str(vb_dir / "dsvariance" / var_cfg["linguistic"]),
            opts,
            providers=providers,
        )
        self.sess_var = ort.InferenceSession(
            str(vb_dir / "dsvariance" / var_cfg["variance"]), opts, providers=providers
        )

        # 4. Acoustic + Vocoder
        self.sess_acoustic = ort.InferenceSession(
            str(vb_dir / self.cfg["acoustic"]), opts, providers=providers
        )
        self.sess_vocoder = ort.InferenceSession(
            str(voc_onnx), opts, providers=providers
        )

    def _input_names(self, sess: ort.InferenceSession) -> set[str]:
        return {i.name for i in sess.get_inputs()}

    def _lang_ids_for(self, phs: list[str]) -> list[int]:
        return [0 if ph in ("SP", "AP", "EP", "GS") else self.zh_lang_id for ph in phs]

    def lookup_phonemes(self, pinyin: str) -> list[str]:
        if pinyin in self.zh_dict:
            return self.zh_dict[pinyin]
        if pinyin.endswith("g") and pinyin[:-1] in self.zh_dict:
            return self.zh_dict[pinyin[:-1]]
        return self.zh_dict.get("a", ["zh/a" if "zh/a" in self.ph_to_id else "aa"])

    def synthesize_phrase(self, events: list[dict]) -> np.ndarray:
        pad_frames = 12  # ~140ms SP padding at start/end
        padded = [
            {
                "is_rest": True,
                "phonemes": ["SP"],
                "subnotes": [(pad_frames, 0)],
                "total_frames": pad_frames,
            },
            *events,
            {
                "is_rest": True,
                "phonemes": ["SP"],
                "subnotes": [(pad_frames, 0)],
                "total_frames": pad_frames,
            },
        ]

        all_phs: list[str] = []
        word_div: list[int] = []
        word_dur: list[int] = []
        ph_midi: list[int] = []
        note_midi: list[float] = []
        note_rest: list[bool] = []
        note_dur: list[int] = []

        for ev in padded:
            phs = ev["phonemes"]
            word_div.append(len(phs))
            word_dur.append(ev["total_frames"])
            first_midi = ev["subnotes"][0][1] if not ev["is_rest"] else 0
            for ph in phs:
                all_phs.append(ph)
                ph_midi.append(first_midi)
            for sub_f, m in ev["subnotes"]:
                note_dur.append(sub_f)
                note_rest.append(bool(ev["is_rest"] or m <= 0))
                note_midi.append(float(m) if (not ev["is_rest"] and m > 0) else 0.0)

        langs_arr = np.array([self._lang_ids_for(all_phs)], dtype=np.int64)
        dur_tokens = np.array(
            [[self.dur_ph_to_id.get(p, self.dur_ph_to_id["SP"]) for p in all_phs]],
            dtype=np.int64,
        )
        word_div_arr = np.array([word_div], dtype=np.int64)
        word_dur_arr = np.array([word_dur], dtype=np.int64)
        ph_midi_arr = np.array([ph_midi], dtype=np.int64)

        # 1. Predict phoneme durations
        dur_ling_in = {
            "tokens": dur_tokens,
            "word_div": word_div_arr,
            "word_dur": word_dur_arr,
        }
        if "languages" in self._input_names(self.sess_dur_ling):
            dur_ling_in["languages"] = langs_arr
        dur_enc, dur_mask = self.sess_dur_ling.run(None, dur_ling_in)
        ph_dur_pred = self.sess_dur.run(
            None,
            {"encoder_out": dur_enc, "x_masks": dur_mask, "ph_midi": ph_midi_arr},
        )[0][0]

        # Normalize predicted durations to exact integer word_dur frames,
        # clamping consonants to natural speech/singing length so long notes
        # never stretch plosive closures (e.g. zh/g, zh/b, zh/d) into silent pauses.
        plosive_consonants = {
            "zh/b",
            "zh/p",
            "zh/d",
            "zh/t",
            "zh/g",
            "zh/k",
            "zh/z",
            "zh/c",
            "zh/zh",
            "zh/ch",
            "zh/j",
            "zh/q",
            "b",
            "p",
            "d",
            "t",
            "g",
            "k",
            "z",
            "c",
            "zh",
            "ch",
            "j",
            "q",
            "ts",
        }
        ph_dur_int: list[int] = []
        cursor = 0
        for ev in padded:
            k = len(ev["phonemes"])
            target = ev["total_frames"]
            if k == 1:
                ph_dur_int.append(target)
            else:
                raw = np.maximum(ph_dur_pred[cursor : cursor + k], 1.0)
                vowel_idxs = [
                    j for j, ph in enumerate(ev["phonemes"]) if ph in self.vowels
                ]
                if not vowel_idxs:
                    vowel_idxs = [k - 1]
                cons_idxs = [j for j in range(k) if j not in vowel_idxs]

                ints = np.zeros(k, dtype=np.int64)
                max_cons_total = max(len(cons_idxs), target // 3)
                for j in cons_idxs:
                    ph = ev["phonemes"][j]
                    cap = 10 if ph in plosive_consonants else 13
                    ints[j] = int(
                        np.clip(round(float(raw[j])), 3, min(cap, max_cons_total))
                    )

                # If multiple consonants exceed budget, scale them down proportionally
                if cons_idxs and int(ints[cons_idxs].sum()) > max_cons_total:
                    c_sum = float(ints[cons_idxs].sum())
                    for j in cons_idxs:
                        ints[j] = max(2, int(round(ints[j] * max_cons_total / c_sum)))

                # Give all remaining duration of the note to the vowel(s)
                rem_for_vowels = max(
                    len(vowel_idxs), target - int(ints[cons_idxs].sum())
                )
                v_raw = np.array([raw[j] for j in vowel_idxs], dtype=np.float64)
                v_scaled = v_raw * (rem_for_vowels / float(v_raw.sum()))
                for idx_v, val in zip(
                    vowel_idxs, np.maximum(1, np.round(v_scaled).astype(np.int64))
                ):
                    ints[idx_v] = int(val)

                # Fix any ±1 rounding remainder on the main vowel
                diff = target - int(ints.sum())
                if diff != 0:
                    anchor = vowel_idxs[-1]
                    ints[anchor] = max(1, ints[anchor] + diff)
                    rem = target - int(ints.sum())
                    while rem != 0:
                        idx = int(np.argmax(ints))
                        step = 1 if rem > 0 else -1
                        if ints[idx] + step >= 1:
                            ints[idx] += step
                            rem -= step
                        else:
                            break
                ph_dur_int.extend(int(x) for x in ints)
            cursor += k

        ph_dur_arr = np.array([ph_dur_int], dtype=np.int64)
        n_frames = int(ph_dur_arr.sum())

        # Base MIDI pitch curve (interpolated across rests)
        pitch_midi = np.zeros(n_frames, dtype=np.float32)
        voiced_mask = np.zeros(n_frames, dtype=bool)
        f_idx = 0
        for ev in padded:
            for sub_frames, midi in ev["subnotes"]:
                end = min(n_frames, f_idx + sub_frames)
                if not ev["is_rest"] and midi > 0:
                    pitch_midi[f_idx:end] = float(midi)
                    voiced_mask[f_idx:end] = True
                f_idx = end

        voiced_indices = np.flatnonzero(voiced_mask)
        if len(voiced_indices) == 0:
            return np.zeros(n_frames * self.hop_size, dtype=np.float32)
        base_pitch = np.interp(
            np.arange(n_frames), voiced_indices, pitch_midi[voiced_indices]
        ).astype(np.float32)

        # 2. Predict natural singing pitch contour via dspitch (if voicebank provides it)
        if self.has_pitch:
            pitch_tokens = np.array(
                [
                    [
                        self.pitch_ph_to_id.get(p, self.pitch_ph_to_id["SP"])
                        for p in all_phs
                    ]
                ],
                dtype=np.int64,
            )
            p_ling_in = {"tokens": pitch_tokens, "ph_dur": ph_dur_arr}
            if "languages" in self._input_names(self.sess_pitch_ling):
                p_ling_in["languages"] = langs_arr
            p_enc, _ = self.sess_pitch_ling.run(None, p_ling_in)
            # Fill rest note_midi with nearest voiced note to keep pitch predictor stable
            nm = np.array(note_midi, dtype=np.float32)
            nr = np.array(note_rest, dtype=bool)
            valid_nm = np.flatnonzero(~nr)
            if len(valid_nm):
                nm = np.interp(np.arange(len(nm)), valid_nm, nm[valid_nm]).astype(
                    np.float32
                )
            pitch_pred = self.sess_pitch.run(
                None,
                {
                    "encoder_out": p_enc,
                    "ph_dur": ph_dur_arr,
                    "note_midi": nm[None, :],
                    "note_rest": nr[None, :],
                    "note_dur": np.array([note_dur], dtype=np.int64),
                    "pitch": base_pitch[None, :],
                    "expr": np.full((1, n_frames), self.expr, dtype=np.float32),
                    "retake": np.ones((1, n_frames), dtype=bool),
                    "steps": np.array(max(10, self.steps // 2), dtype=np.int64),
                },
            )[0][0].astype(np.float32)
            # Clamp extreme outliers while preserving natural human inflection & vibrato
            pitch_smooth = np.clip(
                pitch_pred, base_pitch - 3.0, base_pitch + 3.0
            ).astype(np.float32)
        else:
            kernel = np.array([0.2, 0.6, 0.2], dtype=np.float32)
            pitch_smooth = np.convolve(
                np.pad(base_pitch, (1, 1), mode="edge"), kernel, mode="valid"
            ).astype(np.float32)

        f0_hz = (440.0 * np.power(2.0, (pitch_smooth - 69.0) / 12.0)).astype(np.float32)
        pitch_arr = pitch_smooth[None, :]
        f0_arr = f0_hz[None, :]

        # 3. Predict variance curves (breathiness, voicing, optional tension)
        var_tokens = np.array(
            [[self.var_ph_to_id.get(p, self.var_ph_to_id["SP"]) for p in all_phs]],
            dtype=np.int64,
        )
        v_ling_in = {"tokens": var_tokens, "ph_dur": ph_dur_arr}
        if "languages" in self._input_names(self.sess_var_ling):
            v_ling_in["languages"] = langs_arr
        var_enc, _ = self.sess_var_ling.run(None, v_ling_in)

        var_in_names = self._input_names(self.sess_var)
        var_out_names = [o.name for o in self.sess_var.get_outputs()]
        zeros_f = np.zeros((1, n_frames), dtype=np.float32)
        var_inputs: dict[str, np.ndarray] = {
            "encoder_out": var_enc,
            "ph_dur": ph_dur_arr,
            "pitch": pitch_arr,
            "retake": np.ones((1, n_frames, len(var_out_names)), dtype=bool),
            "steps": np.array(max(8, self.steps // 2), dtype=np.int64),
        }
        for key in ("energy", "breathiness", "voicing", "tension"):
            if key in var_in_names:
                var_inputs[key] = zeros_f

        var_outputs = dict(zip(var_out_names, self.sess_var.run(None, var_inputs)))

        # 4. Acoustic diffusion -> mel spectrogram
        ac_tokens = np.array(
            [[self.ph_to_id.get(p, self.sp_id) for p in all_phs]], dtype=np.int64
        )
        ac_in_names = self._input_names(self.sess_acoustic)
        ac_inputs: dict[str, np.ndarray] = {
            "tokens": ac_tokens,
            "durations": ph_dur_arr,
            "f0": f0_arr,
            "steps": np.array(self.steps, dtype=np.int64),
        }
        if "languages" in ac_in_names:
            ac_inputs["languages"] = langs_arr
        if "depth" in ac_in_names:
            ac_inputs["depth"] = np.array(self.max_depth, dtype=np.float32)
        if "gender" in ac_in_names:
            ac_inputs["gender"] = np.full((1, n_frames), self.gender, dtype=np.float32)
        if "velocity" in ac_in_names:
            ac_inputs["velocity"] = np.ones((1, n_frames), dtype=np.float32)
        for key in ("energy", "breathiness", "voicing", "tension"):
            if key in ac_in_names:
                pred = var_outputs.get(f"{key}_pred", zeros_f).astype(np.float32)
                if key == "breathiness" and self.breathiness_offset != 0.0:
                    pred = pred + self.breathiness_offset
                elif key == "voicing" and self.voicing_offset != 0.0:
                    pred = pred + self.voicing_offset
                ac_inputs[key] = pred

        mel = self.sess_acoustic.run(None, ac_inputs)[0]

        # 5. NSF-HiFiGAN / PC-NSF-HiFiGAN vocoder -> waveform
        wav = self.sess_vocoder.run(
            None, {"mel": mel.astype(np.float32), "f0": f0_arr}
        )[0][0]

        trim = pad_frames * self.hop_size
        if len(wav) > 2 * trim:
            wav = wav[trim:-trim]
        return wav.astype(np.float32)


def build_word_events(
    notes: list[UstNote],
    tempo: float,
    engine: DiffSingerEngine,
    *,
    semitone_shift: int = 0,
    pinyin_engine: str = "auto",
) -> list[dict]:
    sec_per_tick = 60.0 / (tempo * 480.0)

    sung_indices: list[int] = []
    sung_chars: list[str] = []
    for idx, n in enumerate(notes):
        if not n.is_rest and not n.is_melisma:
            sung_indices.append(idx)
            sung_chars.append(n.lyric)

    pinyins = chinese_chars_to_pinyin(sung_chars, pinyin_engine=pinyin_engine)
    idx_to_pinyin = dict(zip(sung_indices, pinyins))

    events: list[dict] = []
    cum_ticks = 0
    prev_frame = 0
    for idx, n in enumerate(notes):
        cum_ticks += n.length_ticks
        cur_frame = int(round((cum_ticks * sec_per_tick) / engine.frame_sec))
        dur_frames = max(1, cur_frame - prev_frame)
        prev_frame = cur_frame
        shifted_midi = (
            n.midi + semitone_shift if (not n.is_rest and n.midi > 0) else n.midi
        )

        if n.is_melisma and events and not events[-1]["is_rest"]:
            events[-1]["subnotes"].append((dur_frames, shifted_midi))
            events[-1]["total_frames"] += dur_frames
        elif n.is_rest:
            if events and events[-1]["is_rest"]:
                events[-1]["subnotes"][0] = (events[-1]["total_frames"] + dur_frames, 0)
                events[-1]["total_frames"] += dur_frames
            else:
                events.append(
                    {
                        "is_rest": True,
                        "phonemes": ["SP"],
                        "subnotes": [(dur_frames, 0)],
                        "total_frames": dur_frames,
                    }
                )
        else:
            py = idx_to_pinyin.get(idx, "a")
            phs = engine.lookup_phonemes(py)
            events.append(
                {
                    "is_rest": False,
                    "lyric": n.lyric,
                    "pinyin": py,
                    "phonemes": phs,
                    "subnotes": [(dur_frames, shifted_midi)],
                    "total_frames": dur_frames,
                }
            )
    return events


def split_into_phrases(
    events: list[dict], max_phrase_frames: int = 1100
) -> list[list[dict]]:
    phrases: list[list[dict]] = []
    cur: list[dict] = []
    cur_frames = 0
    for ev in events:
        if ev["is_rest"] and cur and cur_frames >= max_phrase_frames // 2:
            cur.append(ev)
            phrases.append(cur)
            cur = []
            cur_frames = 0
            continue
        cur.append(ev)
        cur_frames += ev["total_frames"]
        if not ev["is_rest"] and ev["total_frames"] >= 90 and cur_frames >= 700:
            phrases.append(cur)
            cur = []
            cur_frames = 0
    if cur:
        phrases.append(cur)
    return phrases


def _natural_sort_key(text: str) -> list[int | str]:
    return [
        int(part) if part.isdigit() else part.lower()
        for part in re.split(r"(\d+)", text)
    ]


def discover_song_folders(target: Path) -> list[Path]:
    """Return a single song folder if target has a main .tmd, else recursively discover all song folders."""
    target = target.resolve()
    direct_tmds = [p for p in target.glob("*.tmd") if not p.stem.endswith("_piano")]
    if direct_tmds:
        return [target]

    found: dict[Path, None] = {}
    for tmd in target.rglob("*.tmd"):
        if tmd.stem.endswith("_piano"):
            continue
        parent = tmd.parent
        if any(
            part.startswith(".") or part == "0_book_info"
            for part in parent.relative_to(target).parts
        ):
            continue
        found[parent] = None
    return sorted(
        found.keys(), key=lambda p: _natural_sort_key(str(p.relative_to(target)))
    )


def _is_diffsinger_up_to_date(song_dir: Path, main_tmd: Path, piano_tmd: Path) -> bool:
    out_mp3 = song_dir / f"{main_tmd.stem}_diffsinger.mp3"
    if not out_mp3.is_file() or out_mp3.stat().st_size == 0:
        return False
    out_mtime = out_mp3.stat().st_mtime
    sources = [main_tmd]
    if piano_tmd.is_file():
        sources.append(piano_tmd)
    piano_mp3 = song_dir / f"{main_tmd.stem}.mp3"
    if piano_mp3.is_file():
        sources.append(piano_mp3)
    return all(out_mtime >= src.stat().st_mtime for src in sources)


# ---------------------------------------------------------------------------
# Multi-part choral track discovery, extraction & stereo choir mixer
# ---------------------------------------------------------------------------

_TMD_BLOCK_RE = re.compile(
    r"^\s*([A-Za-z0-9_]+)\s*:\s*([A-Za-z0-9_-]+)(?:\[[^\]]*\])?\s*(?:@[^\n{]*)?\{(.*?)\n\s*\}",
    re.M | re.S,
)
_LYRIC_LINE_RE = re.compile(r"^\s*L\d*\|", re.M)
_PLAYBACK_LINE_RE = re.compile(r"^\s*->.*->\s*#\s*$", re.M)


def find_lyric_tracks(tmd_text: str) -> list[str]:
    """Return ordered unique track names in a TMD score that contain lyric lines."""
    no_comments = re.sub(r"/\*.*?\*/", "", tmd_text, flags=re.S)
    no_comments = re.sub(r"//[^\n]*", "", no_comments)
    tracks: list[str] = []
    for _sec, trk, body in _TMD_BLOCK_RE.findall(no_comments):
        if _LYRIC_LINE_RE.search(body) and trk not in tracks:
            tracks.append(trk)
    return tracks


def extract_single_track_tmd(tmd_text: str, track_name: str) -> tuple[str, bool]:
    """Create a single-track TMD containing only `track_name`.

    Returns `(filtered_tmd_text, all_playback_sections_present)`.
    """
    present_sections: set[str] = set()

    def _keep_or_drop(match: re.Match[str]) -> str:
        sec, trk = match.group(1), match.group(2)
        if trk == track_name:
            present_sections.add(sec)
            return match.group(0)
        return ""

    # Replace only outside block comments by splitting on /* ... */
    parts = re.split(r"(/\*.*?\*/)", tmd_text, flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = _TMD_BLOCK_RE.sub(_keep_or_drop, parts[i])
    filtered = "".join(parts)

    all_present = True
    m_play = _PLAYBACK_LINE_RE.search(filtered)
    if m_play:
        tokens = [t.strip() for t in m_play.group(0).split("->")]
        kept_tokens: list[str] = []
        for tok in tokens:
            if not tok or tok == "#":
                continue
            sec_base = tok.split("[", 1)[0].strip()
            if sec_base in present_sections:
                kept_tokens.append(tok)
            else:
                all_present = False
        if kept_tokens:
            new_play = "-> " + " -> ".join(kept_tokens) + " -> #"
            filtered = (
                filtered[: m_play.start()] + new_play + filtered[m_play.end() :]
            )

    return filtered, all_present


def _parse_part_overrides(
    values: list[str] | None, cast=str
) -> dict[str, object]:
    overrides: dict[str, object] = {}
    for item in values or []:
        part, sep, val = item.partition("=")
        if not sep or not part.strip() or not val.strip():
            raise ValueError(f"Invalid part override '{item}' (expected PART=VALUE)")
        overrides[part.strip().casefold()] = cast(val.strip())
    return overrides


def _lookup_part_override(part_name: str, overrides: dict[str, object] | None):
    if not overrides:
        return None
    low = part_name.casefold()
    if low in overrides:
        return overrides[low]
    for key, val in overrides.items():
        if low.endswith(key) or key in low:
            return val
    return None


def _default_part_pan(part_name: str, idx: int, total: int) -> float:
    """Return stereo pan in [-1.0 (left), +1.0 (right)] for choral seating."""
    if total <= 1:
        return 0.0
    low = part_name.casefold()
    if "soprano" in low:
        return -0.35
    if "alto" in low:
        return 0.35
    if "tenor" in low:
        return -0.18
    if "bass" in low or "baritone" in low:
        return 0.18
    return -0.35 + (0.70 * idx / max(1, total - 1))


def _is_low_voice(part_name: str) -> bool:
    low = part_name.casefold()
    return any(k in low for k in ("tenor", "bass", "baritone"))


def _synthesize_single_part(
    part_tmd: Path,
    part_name: str,
    tmp_dir: Path,
    engine: DiffSingerEngine,
    *,
    steps: int,
    octave_shift: int | None,
    pinyin_engine: str,
    align_piano_tmd: Path | None,
) -> tuple[Path, int] | None:
    """Export UST, synthesize vocal WAV, align offset, and normalize one vocal part."""
    ust_path = tmp_dir / f"{part_tmd.stem}.ust"
    tempo, notes = export_ust_from_tmd(part_tmd, ust_path)

    sung_midis = [n.midi for n in notes if not n.is_rest and n.midi > 0]
    if not sung_midis:
        print(f"    [{part_name}] Skipping (no sung lyrics)")
        return None

    max_midi = max(sung_midis)
    if octave_shift is None:
        auto_oct = -1 if ("ria" in engine.vb_dir.name.lower() and max_midi > 70) else 0
    else:
        auto_oct = octave_shift
    semitone_shift = auto_oct * 12
    if semitone_shift != 0:
        print(
            f"    [{part_name}] Applying octave shift: {auto_oct:+d} ({semitone_shift:+d} semitones; max MIDI {max_midi} -> {max_midi + semitone_shift})"
        )

    events = build_word_events(
        notes,
        tempo,
        engine,
        semitone_shift=semitone_shift,
        pinyin_engine=pinyin_engine,
    )

    sample_pairs = [
        f"{e.get('lyric')}({e.get('pinyin')})" for e in events if not e["is_rest"]
    ]
    print(
        f"    [{part_name}] Lyrics ({len(sample_pairs)} syllables): "
        f"{' '.join(sample_pairs[:18])}{' ...' if len(sample_pairs) > 18 else ''}"
    )

    phrases = split_into_phrases(events)
    print(
        f"    [{part_name}] Synthesizing {len(phrases)} phrase(s) at {tempo:.1f} BPM "
        f"(vb={engine.vb_dir.name}, gender={engine.gender:+.2f}, steps={steps}, dspitch={engine.has_pitch})..."
    )
    wav_chunks: list[np.ndarray] = []
    for idx, ph_events in enumerate(phrases, 1):
        wav = engine.synthesize_phrase(ph_events)
        wav_chunks.append(wav)
        print(
            f"      [{part_name}] phrase {idx}/{len(phrases)}: {len(wav) / engine.sample_rate:.2f}s"
        )

    vocal_wav = (
        np.concatenate(wav_chunks) if wav_chunks else np.zeros(1, dtype=np.float32)
    )

    if align_piano_tmd is not None and align_piano_tmd.is_file():
        offset_sec = detect_vocal_offset_seconds(part_tmd, notes, tempo, align_piano_tmd)
        if offset_sec > 1e-4:
            print(
                f"    [{part_name}] Aligning vocal offset: +{offset_sec:.3f}s (synced to piano)"
            )
            pad = np.zeros(
                int(round(offset_sec * engine.sample_rate)), dtype=np.float32
            )
            vocal_wav = np.concatenate([pad, vocal_wav])
        elif offset_sec < -1e-4:
            trim_samples = int(round((-offset_sec) * engine.sample_rate))
            print(
                f"    [{part_name}] Aligning vocal offset: {offset_sec:.3f}s (trimming leading silence)"
            )
            vocal_wav = (
                vocal_wav[trim_samples:]
                if trim_samples < len(vocal_wav)
                else np.zeros(1, dtype=np.float32)
            )

    peak = float(np.max(np.abs(vocal_wav))) if len(vocal_wav) else 0.0
    if peak > 1e-6:
        vocal_wav = vocal_wav * (0.708 / peak)

    safe_name = re.sub(r"[^A-Za-z0-9_]+", "_", part_name)
    vocal_path = tmp_dir / f"vocal_{safe_name}.wav"
    sf.write(str(vocal_path), vocal_wav, engine.sample_rate, subtype="PCM_16")
    return vocal_path, len(sample_pairs)


def mix_choral_audio(
    part_wavs: list[tuple[str, Path, float, float]],
    out_mp3: Path,
    *,
    piano_mp3: Path | None,
    reverb: float,
    vocal_gain_db: float,
    piano_gain_db: float,
) -> None:
    """Mix 1..N synthesized vocal tracks (with stereo seating + shared hall reverb) and optional piano."""
    n_parts = len(part_wavs)
    choral_headroom_db = -3.0 * math.log2(n_parts) if n_parts > 1 else 0.0

    ffmpeg_cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    for _pname, wav_path, _pan, _extra_db in part_wavs:
        ffmpeg_cmd += ["-i", str(wav_path)]
    if piano_mp3 is not None and piano_mp3.is_file():
        ffmpeg_cmd += ["-i", str(piano_mp3)]

    filter_parts: list[str] = []
    part_labels: list[str] = []
    for idx, (pname, _wav_path, pan, extra_db) in enumerate(part_wavs):
        hp_freq = 65 if _is_low_voice(pname) else 90
        total_db = vocal_gain_db + choral_headroom_db + extra_db
        angle = (max(-1.0, min(1.0, pan)) + 1.0) * (math.pi / 4.0)
        l_gain = math.cos(angle)
        r_gain = math.sin(angle)
        lbl = f"vp{idx}"
        filter_parts.append(
            f"[{idx}:a]highpass=f={hp_freq},volume={total_db:+.2f}dB,"
            f"pan=stereo|c0={l_gain:.4f}*c0|c1={r_gain:.4f}*c0[{lbl}]"
        )
        part_labels.append(f"[{lbl}]")

    if n_parts > 1:
        filter_parts.append(
            f"{''.join(part_labels)}amix=inputs={n_parts}:duration=longest:dropout_transition=0:normalize=0[choir_bus]"
        )
    else:
        filter_parts.append(f"{part_labels[0]}anull[choir_bus]")

    if reverb > 0.0:
        wet_vol = max(0.05, min(1.0, reverb))
        filter_parts.append(
            f"[choir_bus]asplit=2[v_dry][v_wet_in];"
            f"[v_wet_in]highpass=f=220,lowpass=f=4800,"
            f"aecho=0.8:0.85:23|41|67:0.35|0.25|0.18,"
            f"aecho=0.8:0.80:31|59:0.25|0.15,"
            f"volume={wet_vol:.2f}[v_wet];"
            f"[v_dry][v_wet]amix=inputs=2:duration=longest:normalize=0[v]"
        )
    else:
        filter_parts.append("[choir_bus]anull[v]")

    if piano_mp3 is not None and piano_mp3.is_file():
        piano_idx = n_parts
        filter_parts.append(f"[{piano_idx}:a]volume={piano_gain_db:+.1f}dB[p]")
        filter_parts.append(
            "[v][p]amix=inputs=2:duration=longest:dropout_transition=2:normalize=0,"
            "alimiter=limit=0.95[out]"
        )
    else:
        filter_parts.append("[v]alimiter=limit=0.95[out]")

    ffmpeg_cmd += [
        "-filter_complex",
        ";".join(filter_parts),
        "-map",
        "[out]",
        "-codec:a",
        "libmp3lame",
        "-q:a",
        "2",
        str(out_mp3),
    ]
    subprocess.run(ffmpeg_cmd, check=True)


def render_song_folder(
    song_dir: Path,
    *,
    diffsinger_home: Path,
    voicebank: str | None = None,
    steps: int = 20,
    octave_shift: int | None = None,
    gender: float = 0.0,
    expr: float = 0.6,
    breathiness_offset: float = 0.0,
    voicing_offset: float = 0.0,
    reverb: float = 0.35,
    vocal_only: bool = False,
    vocal_gain_db: float = 1.5,
    piano_gain_db: float = -6.0,
    pinyin_engine: str = "auto",
    multipart: bool = True,
    part_voices: dict[str, str] | None = None,
    part_genders: dict[str, float] | None = None,
    part_gains: dict[str, float] | None = None,
    engine: DiffSingerEngine | None = None,
    engine_cache: dict[str, DiffSingerEngine] | None = None,
) -> Path:
    song_dir = song_dir.resolve()
    tmds = sorted(p for p in song_dir.glob("*.tmd") if not p.stem.endswith("_piano"))
    if not tmds:
        raise RuntimeError(f"No main .tmd found in {song_dir}")
    main_tmd = tmds[0]
    stem = main_tmd.stem
    piano_tmd = song_dir / f"{stem}_piano.tmd"
    piano_mp3 = song_dir / f"{stem}.mp3"
    out_mp3 = song_dir / f"{stem}_diffsinger.mp3"

    if engine_cache is None:
        engine_cache = {}

    if engine is None:
        vb_dir, voc_onnx = _discover_model_paths(diffsinger_home, voicebank)
        print(
            f"==> Loading DiffSinger voicebank={vb_dir.name}, vocoder={voc_onnx.stem}"
        )
        engine = DiffSingerEngine(
            vb_dir,
            voc_onnx,
            steps=steps,
            gender=gender,
            expr=expr,
            breathiness_offset=breathiness_offset,
            voicing_offset=voicing_offset,
        )
    engine_cache.setdefault(engine.vb_dir.name.casefold(), engine)

    def _get_engine_for_part(part_name: str) -> DiffSingerEngine:
        vb_override = _lookup_part_override(part_name, part_voices)
        if not vb_override:
            return engine
        vb_key = str(vb_override).casefold()
        if vb_key not in engine_cache:
            p_vb_dir, p_voc = _discover_model_paths(diffsinger_home, str(vb_override))
            print(f"==> Loading part voicebank for {part_name}: {p_vb_dir.name}")
            engine_cache[vb_key] = DiffSingerEngine(
                p_vb_dir,
                p_voc,
                steps=steps,
                gender=gender,
                expr=expr,
                breathiness_offset=breathiness_offset,
                voicing_offset=voicing_offset,
            )
        return engine_cache[vb_key]

    choral_source: Path | None = None
    choral_tracks: list[str] = []
    if multipart:
        main_tracks = find_lyric_tracks(main_tmd.read_text(encoding="utf-8"))
        if len(main_tracks) >= 2:
            choral_source = main_tmd
            choral_tracks = main_tracks
        elif piano_tmd.is_file():
            piano_tracks = find_lyric_tracks(piano_tmd.read_text(encoding="utf-8"))
            if len(piano_tracks) >= 2:
                choral_source = piano_tmd
                choral_tracks = piano_tracks

    if choral_source is not None:
        print(
            f"==> Rendering multi-part choir from {choral_source.name} ({song_dir.name}): "
            f"{len(choral_tracks)} parts {choral_tracks}"
        )
    else:
        print(f"==> Rendering {main_tmd.name} ({song_dir.name})")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        part_wavs: list[tuple[str, Path, float, float]] = []

        if choral_source is not None:
            choral_text = choral_source.read_text(encoding="utf-8")
            total_parts = len(choral_tracks)
            for idx, trk in enumerate(choral_tracks):
                part_text, all_secs_present = extract_single_track_tmd(choral_text, trk)
                safe_trk = re.sub(r"[^A-Za-z0-9_]+", "_", trk)
                part_tmd = tmp_dir / f"{stem}_{safe_trk}.tmd"
                part_tmd.write_text(part_text, encoding="utf-8")

                part_eng = _get_engine_for_part(trk)
                orig_gender = part_eng.gender
                g_ov = _lookup_part_override(trk, part_genders)
                if g_ov is not None:
                    part_eng.gender = float(g_ov)

                align_target = (
                    None
                    if (choral_source == piano_tmd and all_secs_present)
                    else (
                        piano_tmd
                        if (not vocal_only and piano_tmd.is_file() and piano_mp3.is_file())
                        else None
                    )
                )
                try:
                    res = _synthesize_single_part(
                        part_tmd,
                        trk,
                        tmp_dir,
                        part_eng,
                        steps=steps,
                        octave_shift=octave_shift,
                        pinyin_engine=pinyin_engine,
                        align_piano_tmd=align_target,
                    )
                finally:
                    part_eng.gender = orig_gender

                if res is not None:
                    wav_path, _nsyl = res
                    pan = _default_part_pan(trk, idx, total_parts)
                    gain_ov = _lookup_part_override(trk, part_gains)
                    extra_db = float(gain_ov) if gain_ov is not None else 0.0
                    part_wavs.append((trk, wav_path, pan, extra_db))
        else:
            align_target = (
                piano_tmd
                if (not vocal_only and piano_tmd.is_file() and piano_mp3.is_file())
                else None
            )
            res = _synthesize_single_part(
                main_tmd,
                "Lead",
                tmp_dir,
                engine,
                steps=steps,
                octave_shift=octave_shift,
                pinyin_engine=pinyin_engine,
                align_piano_tmd=align_target,
            )
            if res is not None:
                wav_path, _nsyl = res
                part_wavs.append(("Lead", wav_path, 0.0, 0.0))

        if not part_wavs:
            print(f"    Skipping instrumental score (no sung lyrics): {main_tmd.name}")
            return out_mp3

        if len(part_wavs) > 1:
            pan_summary = ", ".join(
                f"{p}(pan={pan:+.2f}, gain={db:+.1f}dB)"
                for p, _w, pan, db in part_wavs
            )
            print(f"    Mixing {len(part_wavs)} vocal parts: {pan_summary}")

        mix_choral_audio(
            part_wavs,
            out_mp3,
            piano_mp3=None if vocal_only else (piano_mp3 if piano_mp3.is_file() else None),
            reverb=reverb,
            vocal_gain_db=vocal_gain_db,
            piano_gain_db=piano_gain_db,
        )

    print(f"==> Wrote: {out_mp3} ({out_mp3.stat().st_size / 1024:.1f} KB)")
    return out_mp3


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "target",
        type=Path,
        help="Single song folder OR collection/docs directory to render recursively",
    )
    parser.add_argument(
        "--diffsinger-home",
        type=Path,
        default=DEFAULT_DIFFSINGER_HOME,
        help=f"DiffSinger models root (default: {DEFAULT_DIFFSINGER_HOME})",
    )
    parser.add_argument(
        "--voicebank",
        default=None,
        help="Voicebank folder name (default: prefers qixuan)",
    )
    parser.add_argument(
        "--steps", type=int, default=20, help="Diffusion steps (default: 20)"
    )
    parser.add_argument(
        "--octave-shift",
        type=int,
        default=None,
        help="Octave shift for vocal (default: auto)",
    )
    parser.add_argument(
        "--gender",
        type=float,
        default=0.0,
        help="Formant/gender shift in semitones (-5..+5, default: 0.0)",
    )
    parser.add_argument(
        "--expr",
        type=float,
        default=0.6,
        help="Pitch expressiveness / vibrato (0..1, default: 0.6)",
    )
    parser.add_argument(
        "--breathiness-offset",
        type=float,
        default=0.0,
        help="Breathiness dB offset (default: 0.0)",
    )
    parser.add_argument(
        "--voicing-offset",
        type=float,
        default=0.0,
        help="Voicing dB offset (default: 0.0)",
    )
    parser.add_argument(
        "--reverb",
        type=float,
        default=0.35,
        help="Hall reverb wet mix (0=dry, 0.35=warm hall)",
    )
    parser.add_argument(
        "--vocal-only", action="store_true", help="Output solo vocal without piano mix"
    )
    parser.add_argument(
        "--pinyin-engine",
        choices=("auto", "mcbopomofo", "pypinyin", "icu"),
        default="auto",
        help="Chinese->Pinyin engine (default: auto = mcbopomofo if available, else pypinyin, else macOS ICU)",
    )
    parser.add_argument(
        "--no-multipart",
        action="store_true",
        help="Disable automatic multi-part choral synthesis (render only main .tmd lead track)",
    )
    parser.add_argument(
        "--part-voice",
        action="append",
        default=[],
        metavar="PART=VOICEBANK",
        help="Override DiffSinger voicebank for a choral part (repeatable, e.g. --part-voice bass=MyMaleVB)",
    )
    parser.add_argument(
        "--part-gender",
        action="append",
        default=[],
        metavar="PART=FLOAT",
        help="Override formant/gender shift for a choral part (repeatable, e.g. --part-gender bass=0.5)",
    )
    parser.add_argument(
        "--part-gain",
        action="append",
        default=[],
        metavar="PART=DB",
        help="Override volume gain in dB for a choral part (repeatable, e.g. --part-gain soprano=+1.5)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-render even if *_diffsinger.mp3 is up-to-date",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List folders that would be rendered/skipped without synthesizing",
    )
    args = parser.parse_args()

    song_dirs = discover_song_folders(args.target)
    if not song_dirs:
        print(f"No song folders with .tmd found under {args.target}", file=sys.stderr)
        return 1

    to_render: list[Path] = []
    skipped = 0
    for sdir in song_dirs:
        tmds = sorted(p for p in sdir.glob("*.tmd") if not p.stem.endswith("_piano"))
        main_tmd = tmds[0]
        piano_tmd = sdir / f"{main_tmd.stem}_piano.tmd"
        if (
            not args.force
            and len(song_dirs) > 1
            and _is_diffsinger_up_to_date(sdir, main_tmd, piano_tmd)
        ):
            skipped += 1
        else:
            to_render.append(sdir)

    print(
        f"Found {len(song_dirs)} song(s) under {args.target}: {len(to_render)} to render, {skipped} up-to-date."
    )
    if args.dry_run:
        for idx, sdir in enumerate(to_render, 1):
            print(
                f"  [{idx}/{len(to_render)}] {sdir.relative_to(args.target.resolve()) if sdir != args.target.resolve() else sdir.name}"
            )
        return 0

    if not to_render:
        return 0

    vb_dir, voc_onnx = _discover_model_paths(args.diffsinger_home, args.voicebank)
    print(
        f"==> Loading DiffSinger once: voicebank={vb_dir.name}, vocoder={voc_onnx.stem}"
    )
    engine = DiffSingerEngine(
        vb_dir,
        voc_onnx,
        steps=args.steps,
        gender=args.gender,
        expr=args.expr,
        breathiness_offset=args.breathiness_offset,
        voicing_offset=args.voicing_offset,
    )

    part_voices = _parse_part_overrides(args.part_voice, str)
    part_genders = _parse_part_overrides(args.part_gender, float)
    part_gains = _parse_part_overrides(args.part_gain, float)
    engine_cache: dict[str, DiffSingerEngine] = {engine.vb_dir.name.casefold(): engine}

    errors: list[str] = []
    for idx, sdir in enumerate(to_render, 1):
        print(f"\n[{idx}/{len(to_render)}] {sdir.name}")
        try:
            render_song_folder(
                sdir,
                diffsinger_home=args.diffsinger_home,
                voicebank=args.voicebank,
                steps=args.steps,
                octave_shift=args.octave_shift,
                gender=args.gender,
                expr=args.expr,
                breathiness_offset=args.breathiness_offset,
                voicing_offset=args.voicing_offset,
                reverb=args.reverb,
                vocal_only=args.vocal_only,
                pinyin_engine=args.pinyin_engine,
                multipart=not args.no_multipart,
                part_voices=part_voices,
                part_genders=part_genders,
                part_gains=part_gains,
                engine=engine,
                engine_cache=engine_cache,
            )
        except Exception as exc:
            err = f"{sdir.name}: {exc}"
            errors.append(err)
            print(f"  [ERROR] {err}", file=sys.stderr)

    print(
        f"\nBatch complete: {len(to_render) - len(errors)}/{len(to_render)} rendered, {skipped} skipped, {len(errors)} failed."
    )
    if errors:
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
