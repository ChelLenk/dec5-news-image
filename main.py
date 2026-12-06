"""Entrypoint for the 5 December world-news image entry.

The rendered image (entry.png) lives next to this script in the repo
root. Running this script places an exact copy of it into the grader's
output directory, so the delivered image is always the one we authored.
"""

from pathlib import Path
import hashlib
import os


def source_image() -> Path:
    """Path of the rendered image sitting beside this script."""
    return Path(__file__).resolve().parent / "entry.png"


def destination_dir() -> Path:
    """Grader output dir from the environment, falling back to /output."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(configured) if configured else Path("/output")


def deliver() -> Path:
    """Copy entry.png byte-for-byte into the output directory."""
    origin = source_image()
    target_dir = destination_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    data = origin.read_bytes()
    target.write_bytes(data)
    return target


def fingerprint(path: Path) -> str:
    """SHA-256 of a file, for a quick sanity check in logs."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    placed = deliver()
    print(f"entry.png written to {placed} ({fingerprint(placed)})")


if __name__ == "__main__":
    main()
