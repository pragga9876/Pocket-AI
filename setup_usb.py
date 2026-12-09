"""One-time USB Provisioning Utility for Portable Local AI Tutor.

Run this script on an internet-connected machine to download and stage:
1. Portable `llama.cpp` (`llama-server`) binaries into `bin/<platform>/`
2. Portable Windows Embeddable Python 3.12 + pip packages into `bin/win-x64/python/`
3. Quantized GGUF models into `models/` and `models/embeddings/`

Target PCs run 100% offline directly from the USB drive with zero installation.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

USB_ROOT = Path(__file__).resolve().parent
BIN_DIR = USB_ROOT / "bin"
MODELS_DIR = USB_ROOT / "models"
EMBED_DIR = MODELS_DIR / "embeddings"
MANIFEST_PATH = MODELS_DIR / "models_manifest.json"
REQUIREMENTS_PATH = USB_ROOT / "backend" / "requirements.txt"

EMBED_PY_VERSION = "3.12.8"
EMBED_PY_URL = (
    f"https://www.python.org/ftp/python/{EMBED_PY_VERSION}/python-{EMBED_PY_VERSION}-embed-amd64.zip"
)
GET_PIP_URL = "https://bootstrap.pypa.io/get-pip.py"

# Keep provisioning downloads and model caches inside the workspace USB root.
os.environ["HF_HOME"] = str(EMBED_DIR / "huggingface")
os.environ["HF_HUB_CACHE"] = str(EMBED_DIR / "hub")
os.environ["HF_ASSETS_CACHE"] = str(EMBED_DIR / "assets")
os.environ["FASTEMBED_CACHE_PATH"] = str(EMBED_DIR)
os.environ["XDG_CACHE_HOME"] = str(USB_ROOT / "data" / "cache")
os.environ["TMP"] = str(USB_ROOT / "data" / "tmp")
os.environ["TEMP"] = str(USB_ROOT / "data" / "tmp")
os.environ["TMPDIR"] = str(USB_ROOT / "data" / "tmp")


def stage_directories() -> None:
    for rel in (
        "bin/win-x64",
        "bin/linux-x64",
        "bin/macos-arm64",
        "bin/macos-x64",
        "models/embeddings",
        "study_materials",
        "vector_store",
        "data/chats",
        "data/cache",
        "data/tmp",
        "data/logs",
    ):
        (USB_ROOT / rel).mkdir(parents=True, exist_ok=True)
    print(f"[OK] Verified USB directory skeleton under {USB_ROOT}")


def _http_get_bytes(url: str, timeout: int = 120) -> bytes:
    try:
        import requests

        resp = requests.get(url, headers={"User-Agent": "portable-ai-tutor-setup"}, timeout=timeout)
        resp.raise_for_status()
        return resp.content
    except ImportError:
        req = urllib.request.Request(url, headers={"User-Agent": "portable-ai-tutor-setup"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()


def download_gguf(repo: str, filename: str, dest_dir: Path) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    target = dest_dir / filename
    if target.exists() and target.stat().st_size > 1_000_000:
        print(f"[SKIP] Already exists: {target}")
        return target

    url = f"https://huggingface.co/{repo}/resolve/main/{filename}"
    print(f"[DOWN] {url} -> {target}")
    try:
        from huggingface_hub import hf_hub_download

        downloaded = hf_hub_download(
            repo_id=repo,
            filename=filename,
            local_dir=str(dest_dir),
        )
        return Path(downloaded)
    except Exception:
        data = _http_get_bytes(url, timeout=600)
        target.write_bytes(data)
        return target


def _get_latest_llama_release() -> dict:
    raw = _http_get_bytes(
        "https://api.github.com/repos/ggml-org/llama.cpp/releases/latest", timeout=30
    )
    release = json.loads(raw.decode("utf-8"))
    if not any("llama" in asset["name"].lower() for asset in release.get("assets", [])):
        raise RuntimeError("Latest llama.cpp release does not contain binary assets.")
    return release


def _safe_extract(archive_data: bytes, dest_dir: Path, is_zip: bool) -> None:
    """Extract release archives without allowing paths to escape their destination."""
    root = dest_dir.resolve()
    if is_zip:
        with zipfile.ZipFile(io.BytesIO(archive_data)) as archive:
            for entry in archive.infolist():
                target = (dest_dir / entry.filename).resolve()
                if target != root and root not in target.parents:
                    raise ValueError(f"Unsafe archive path: {entry.filename}")
            archive.extractall(dest_dir)
        return

    with tarfile.open(fileobj=io.BytesIO(archive_data), mode="r:gz") as archive:
        for entry in archive.getmembers():
            target = (dest_dir / entry.name).resolve()
            if target != root and root not in target.parents:
                raise ValueError(f"Unsafe archive path: {entry.name}")
            if entry.issym() or entry.islnk():
                raise ValueError(f"Unexpected link in binary archive: {entry.name}")
        archive.extractall(dest_dir)


def _flatten_extracted_binaries(dest_dir: Path, exe_name: str) -> bool:
    """Move llama-server and sibling runtime libraries into the binary directory."""
    executable = next(
        (p for p in dest_dir.rglob(exe_name) if p.is_file()),
        None,
    )
    if executable is None:
        return False
    source_dir = executable.parent
    if source_dir != dest_dir:
        for item in source_dir.iterdir():
            target = dest_dir / item.name
            if item.is_file() and not target.exists():
                shutil.move(str(item), str(target))
        shutil.rmtree(source_dir)
    flattened = dest_dir / exe_name
    if flattened.suffix != ".exe":
        flattened.chmod(flattened.stat().st_mode | 0o111)
    return flattened.is_file()


def _find_asset(assets: list[dict], *patterns: str) -> dict | None:
    for pattern in patterns:
        for asset in assets:
            if pattern in asset["name"].lower():
                return asset
    return None


def _stage_release_asset(asset: dict, dest: Path, exe_name: str) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    if (dest / exe_name).is_file():
        return
    print(f"[DOWN] {asset['name']} ({asset['size'] / 1e6:.1f} MB) -> {dest}")
    data = _http_get_bytes(asset["browser_download_url"], timeout=600)
    _safe_extract(data, dest, asset["name"].lower().endswith(".zip"))
    if not _flatten_extracted_binaries(dest, exe_name):
        raise RuntimeError(f"Archive {asset['name']} did not contain {exe_name}.")
    if not (dest / exe_name).is_file():
        raise RuntimeError(f"Archive {asset['name']} did not contain {exe_name}.")


def download_llama_binaries(platforms: tuple[str, ...]) -> None:
    rel = _get_latest_llama_release()
    tag = rel["tag_name"]
    assets = rel["assets"]
    print(f"[INFO] Using llama.cpp release {tag}")

    patterns: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
        "win-x64": (("bin-win-vulkan-x64",), ("bin-win-cpu-x64",)),
        "win-arm64": (("bin-win-vulkan-arm64",), ("bin-win-cpu-arm64",)),
        "linux-x64": (("bin-ubuntu-vulkan-x64",), ("bin-ubuntu-x64",)),
        "linux-arm64": (("bin-ubuntu-vulkan-arm64",), ("bin-ubuntu-arm64",)),
        "macos-arm64": (("bin-macos-arm64",), ()),
        "macos-x64": (("bin-macos-x64",), ()),
    }

    for plat in platforms:
        dest = BIN_DIR / plat
        exe_name = "llama-server.exe" if plat.startswith("win") else "llama-server"
        if plat not in patterns:
            print(f"[WARN] No release archive matched platform '{plat}'")
            continue
        gpu_patterns, cpu_patterns = patterns[plat]
        gpu_asset = _find_asset(assets, *gpu_patterns)
        cpu_asset = _find_asset(assets, *cpu_patterns)

        if gpu_asset is None and cpu_asset is None:
            raise RuntimeError(f"No compatible llama.cpp archive found for {plat}.")

        if (dest / exe_name).is_file():
            print(f"[SKIP] GPU-capable {plat} binary already present")
        else:
            primary = gpu_asset or cpu_asset
            assert primary is not None
            _stage_release_asset(primary, dest, exe_name)

        if cpu_asset is not None and cpu_asset != gpu_asset:
            cpu_dest = dest / "cpu"
            if (cpu_dest / exe_name).is_file():
                print(f"[SKIP] CPU fallback for {plat} already present")
            else:
                _stage_release_asset(cpu_asset, cpu_dest, exe_name)
        print(f"[OK] Staged {plat} binaries into {dest}")


def stage_portable_win_python() -> None:
    """Install Windows Embeddable Python + pip + backend requirements into bin/win-x64/python."""
    py_dir = BIN_DIR / "win-x64" / "python"
    py_exe = py_dir / "python.exe"
    py_dir.mkdir(parents=True, exist_ok=True)

    if not py_exe.exists():
        print(f"[DOWN] Fetching Windows Embeddable Python {EMBED_PY_VERSION}...")
        data = _http_get_bytes(EMBED_PY_URL, timeout=120)
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            zf.extractall(py_dir)

    # Enable `import site` in python312._pth so Lib/site-packages is active
    for pth in py_dir.glob("python*._pth"):
        content = pth.read_text(encoding="utf-8")
        if "#import site" in content:
            pth.write_text(content.replace("#import site", "import site"), encoding="utf-8")

    # Install pip into the embeddable runtime if missing
    pip_check = subprocess.run([str(py_exe), "-m", "pip", "--version"], capture_output=True)
    if pip_check.returncode != 0:
        print("[DOWN] Bootstrapping pip inside portable Python...")
        get_pip_path = py_dir / "get-pip.py"
        get_pip_path.write_bytes(_http_get_bytes(GET_PIP_URL, timeout=60))
        subprocess.run([str(py_exe), str(get_pip_path), "--no-warn-script-location"], check=True)
        get_pip_path.unlink(missing_ok=True)

    print("[PIP] Installing portable backend packages into bin/win-x64/python...")
    # Install core runtime + PDF + FAISS (skip fastembed if optional, or install full requirements)
    subprocess.run(
        [
            str(py_exe),
            "-m",
            "pip",
            "install",
            "--no-cache-dir",
            "--no-warn-script-location",
            "-r",
            str(REQUIREMENTS_PATH),
        ],
        check=True,
    )
    print(f"[OK] Portable Windows Python ready at {py_exe}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage Portable Local AI Tutor onto USB")
    parser.add_argument(
        "--tier",
        choices=("none", "starter", "low", "mid", "high", "all"),
        default="starter",
        help="Which GGUF model tier(s) to download into /models",
    )
    parser.add_argument(
        "--fetch-llama",
        nargs="*",
        choices=("win-x64", "win-arm64", "linux-x64", "linux-arm64", "macos-arm64", "macos-x64", "all"),
        default=["all"],
        help="Download llama.cpp binaries for specified platform(s) (default: all)",
    )
    parser.add_argument(
        "--fetch-win-python",
        action="store_true",
        help="Stage Windows Embeddable Python + pip dependencies into bin/win-x64/python",
    )
    parser.add_argument(
        "--fetch-embed",
        action="store_true",
        help="Download nomic-embed-text-v1.5.Q4_K_M.gguf into models/embeddings",
    )
    args = parser.parse_args()

    stage_directories()
    sys.path.insert(0, str(USB_ROOT / "backend"))
    from seed_resources import ensure_seed_resources

    seeded = ensure_seed_resources(USB_ROOT / "study_materials")
    if seeded:
        print(f"[OK] Created starter study materials: {', '.join(path.name for path in seeded)}")

    if args.fetch_llama:
        plats = (
            ("win-x64", "win-arm64", "linux-x64", "linux-arm64", "macos-arm64", "macos-x64")
            if "all" in args.fetch_llama
            else tuple(args.fetch_llama)
        )
        download_llama_binaries(plats)

    if args.fetch_win_python:
        stage_portable_win_python()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))["recommended_models"]

    if args.fetch_embed:
        emb = manifest["embeddings"][0]
        download_gguf(emb["repo"], emb["name"], EMBED_DIR)

    if args.tier != "none":
        if args.tier == "starter":
            starter_names = {"Qwen3-1.7B-Q4_K_M.gguf", "Qwen3-8B-Q4_K_M.gguf"}
            starter_items = [
                item
                for tier in ("low", "mid", "high")
                for item in manifest.get(tier, [])
                if item["name"] in starter_names
            ]
            found = {item["name"] for item in starter_items}
            missing = starter_names - found
            if missing:
                raise RuntimeError(f"Starter model entries missing from models_manifest.json: {missing}")
            for item in starter_items:
                download_gguf(item["repo"], item["name"], MODELS_DIR)
            tiers = ()
        else:
            tiers = ("low", "mid", "high") if args.tier == "all" else (args.tier,)
        for t in tiers:
            for item in manifest.get(t, []):
                download_gguf(item["repo"], item["name"], MODELS_DIR)

    return 0


if __name__ == "__main__":
    sys.exit(main())
