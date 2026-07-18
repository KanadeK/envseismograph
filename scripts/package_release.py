from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST_RELEASE = ROOT / "dist-release"
VERSION = "0.1.0"
SLUG = "envseismograph"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    DIST_RELEASE.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "build"], cwd=ROOT, check=True)
    for artifact in (ROOT / "dist").glob("*"):
        shutil.copy2(artifact, DIST_RELEASE / artifact.name)
    zip_path = DIST_RELEASE / f"{SLUG}-v{VERSION}-source-and-demo.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(ROOT.rglob("*")):
            ignored_dirs = {
                ".git",
                ".mypy_cache",
                ".pytest_cache",
                ".ruff_cache",
                "build",
                "dist",
                "dist-release",
            }
            if any(part in ignored_dirs for part in path.parts):
                continue
            if path.is_file() and path != zip_path:
                archive.write(path, path.relative_to(ROOT))
    checksum_path = DIST_RELEASE / "SHA256SUMS.txt"
    with checksum_path.open("w", encoding="utf-8") as handle:
        for artifact in sorted(DIST_RELEASE.iterdir()):
            if artifact.is_file() and artifact.name != "SHA256SUMS.txt":
                handle.write(f"{sha256(artifact)}  {artifact.name}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
