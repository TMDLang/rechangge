#!/usr/bin/env python3
"""Download open-source Chinese DiffSinger ONNX voicebank and OpenVPI NSF-HiFiGAN vocoder.

Usage:
    venv/bin/python scripts/download_diffsinger_models.py
    venv/bin/python scripts/download_diffsinger_models.py --voicebank ria
    venv/bin/python scripts/download_diffsinger_models.py --voicebank opencpop
    venv/bin/python scripts/download_diffsinger_models.py --list
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import urllib.request
import zipfile


DEFAULT_HOME = Path(
    os.environ.get("DIFFSINGER_HOME", Path.home() / ".local" / "share" / "diffsinger")
)
GITHUB_HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "rechangge-diffsinger-downloader",
}


def _http_get_json(url: str) -> object:
    req = urllib.request.Request(url, headers=GITHUB_HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download_file(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": GITHUB_HEADERS["User-Agent"]})
    with urllib.request.urlopen(req, timeout=120) as resp:
        total = int(resp.headers.get("Content-Length") or 0)
        downloaded = 0
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("wb") as fh:
            while True:
                chunk = resp.read(1024 * 256)
                if not chunk:
                    break
                fh.write(chunk)
                downloaded += len(chunk)
                if total > 0:
                    pct = downloaded * 100.0 / total
                    mb_done = downloaded / (1024 * 1024)
                    mb_tot = total / (1024 * 1024)
                    print(
                        f"\r    Downloading: {mb_done:.1f} / {mb_tot:.1f} MB ({pct:.1f}%)",
                        end="",
                        flush=True,
                    )
    print()


def _extract_zip(archive: Path, target_dir: Path) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, "r") as zf:
        zf.extractall(target_dir)


def _list_github_release_assets(repo: str) -> list[tuple[str, str, str, int]]:
    """Return list of (tag_name, asset_name, download_url, size_bytes) newest first."""
    releases = _http_get_json(f"https://api.github.com/repos/{repo}/releases")
    items: list[tuple[str, str, str, int]] = []
    if not isinstance(releases, list):
        return items
    for rel in releases:
        tag = str(rel.get("tag_name") or "")
        for asset in rel.get("assets") or []:
            name = str(asset.get("name") or "")
            url = str(asset.get("browser_download_url") or "")
            size = int(asset.get("size") or 0)
            if name and url:
                items.append((tag, name, url, size))
    return items


def _pick_vocoder_asset(
    assets: list[tuple[str, str, str, int]], pattern: str
) -> tuple[str, str, str, int] | None:
    pat = pattern.lower()
    # Prefer .oudep or onnx .zip matching pattern
    candidates = [
        item
        for item in assets
        if pat in item[1].lower()
        and (item[1].lower().endswith(".oudep") or item[1].lower().endswith(".zip"))
        and ("onnx" in item[1].lower() or item[1].lower().endswith(".oudep"))
    ]
    if not candidates:
        candidates = [
            item
            for item in assets
            if pat in item[1].lower()
            and (item[1].lower().endswith(".oudep") or item[1].lower().endswith(".zip"))
        ]
    # Prefer non-pc (standard nsf_hifigan) unless user explicitly asked for pc_
    if not pat.startswith("pc_"):
        non_pc = [c for c in candidates if not c[1].lower().startswith("pc_")]
        if non_pc:
            return non_pc[0]
    return candidates[0] if candidates else None


def _pick_zip_asset(
    assets: list[tuple[str, str, str, int]], pattern: str = ""
) -> tuple[str, str, str, int] | None:
    pat = pattern.lower()
    zips = [
        item
        for item in assets
        if item[1].lower().endswith((".zip", ".oudep"))
        and (not pat or pat in item[1].lower())
    ]
    return zips[0] if zips else None


def download_vocoder(dest_home: Path, pattern: str) -> Path:
    print("==> [Vocoder] Querying GitHub releases: openvpi/vocoders")
    assets = _list_github_release_assets("openvpi/vocoders")
    chosen = _pick_vocoder_asset(assets, pattern)
    if not chosen:
        raise RuntimeError(
            f"No matching ONNX vocoder asset found in openvpi/vocoders for pattern '{pattern}'."
        )
    tag, name, url, size = chosen
    print(f"    Selected: {name} (release {tag}, {size / (1024 * 1024):.1f} MB)")
    stem = name.removesuffix(".oudep").removesuffix(".zip")
    out_dir = dest_home / "vocoders" / stem
    if out_dir.exists() and any(out_dir.rglob("*.onnx")):
        print(f"    Already installed: {out_dir}")
        return out_dir

    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / name
        _download_file(url, archive)
        _extract_zip(archive, out_dir)
    print(f"    Extracted to: {out_dir}")
    return out_dir


def download_voicebank_github(repo: str, vb_name: str, dest_home: Path, pattern: str = "") -> Path:
    print(f"==> [Voicebank] Querying GitHub releases: {repo}")
    assets = _list_github_release_assets(repo)
    chosen = _pick_zip_asset(assets, pattern)
    if not chosen:
        available = ", ".join(a[1] for a in assets[:8]) or "(none)"
        raise RuntimeError(
            f"No .zip/.oudep asset found in {repo} (pattern='{pattern}'). Available: {available}"
        )
    tag, name, url, size = chosen
    print(f"    Selected: {name} (release {tag}, {size / (1024 * 1024):.1f} MB)")
    out_dir = dest_home / "voicebanks" / vb_name
    if out_dir.exists() and any(out_dir.rglob("*.onnx")):
        print(f"    Already installed: {out_dir}")
        return out_dir

    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / name
        _download_file(url, archive)
        _extract_zip(archive, out_dir)
    print(f"    Extracted to: {out_dir}")
    return out_dir


def download_voicebank_opencpop(dest_home: Path) -> Path:
    print("==> [Voicebank] Downloading OpenCpop ONNX from Hugging Face (SJTU/diffsinger-webui)")
    try:
        from huggingface_hub import snapshot_download
    except ImportError as exc:
        raise RuntimeError(
            "huggingface_hub is not installed. Run with venv/bin/python."
        ) from exc

    out_dir = dest_home / "voicebanks" / "opencpop"
    out_dir.mkdir(parents=True, exist_ok=True)
    snapshot_download(
        repo_id="SJTU/diffsinger-webui",
        allow_patterns=["models/OpenCpop/*"],
        local_dir=str(out_dir),
    )
    print(f"    Downloaded to: {out_dir}")
    return out_dir


def print_inventory(root: Path) -> None:
    onnx_files = sorted(root.rglob("*.onnx"))
    yaml_files = sorted(root.rglob("*.yaml"))
    print(f"\nInstalled files under {root}:")
    for p in onnx_files:
        print(f"  [ONNX] {p.relative_to(root)}")
    for p in yaml_files:
        print(f"  [YAML] {p.relative_to(root)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dest",
        type=Path,
        default=DEFAULT_HOME,
        help=f"Target directory (default: {DEFAULT_HOME})",
    )
    parser.add_argument(
        "--only",
        choices=("all", "vocoder", "voicebank"),
        default="all",
        help="Download both vocoder and voicebank, or only one",
    )
    parser.add_argument(
        "--vocoder-pattern",
        default="nsf_hifigan_44.1k_hop512_128bin",
        help="Substring to match in openvpi/vocoders releases",
    )
    parser.add_argument(
        "--voicebank",
        choices=("qixuan", "ria", "opencpop"),
        default="qixuan",
        help="Preset Chinese DiffSinger ONNX voicebank (default: qixuan)",
    )
    parser.add_argument(
        "--github-repo",
        default="",
        help="Override voicebank with a custom GitHub owner/repo release",
    )
    parser.add_argument(
        "--voicebank-name",
        default="",
        help="Folder name under voicebanks/ when using --github-repo",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available release assets without downloading",
    )
    args = parser.parse_args()

    if args.list:
        for repo in ("openvpi/vocoders", "RibosomeK/RiaDiffSinger"):
            print(f"\n=== {repo} ===")
            for tag, name, _, size in _list_github_release_assets(repo)[:15]:
                print(f"  [{tag}] {name} ({size / (1024 * 1024):.1f} MB)")
        return 0

    args.dest.mkdir(parents=True, exist_ok=True)
    if args.only in ("all", "vocoder"):
        download_vocoder(args.dest, args.vocoder_pattern)

    if args.only in ("all", "voicebank"):
        if args.github_repo:
            vb_name = args.voicebank_name or args.github_repo.split("/")[-1]
            download_voicebank_github(args.github_repo, vb_name, args.dest)
        elif args.voicebank == "qixuan":
            download_voicebank_github("yqzhishen/qixuan-diffsinger", "qixuan", args.dest)
        elif args.voicebank == "ria":
            download_voicebank_github("RibosomeK/RiaDiffSinger", "ria", args.dest)
        elif args.voicebank == "opencpop":
            download_voicebank_opencpop(args.dest)

    print_inventory(args.dest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
