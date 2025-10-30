from pathlib import Path
from typing import Iterable, Tuple, List

TEXT_EXTENSIONS = {".txt", ".md", ".markdown", ".srt", ".vtt"}


def read_transcripts_from_dir(directory: str) -> Iterable[Tuple[str, str]]:
    base = Path(directory)
    if not base.exists() or not base.is_dir():
        raise FileNotFoundError(f"Transcripts directory not found: {directory}")
    for p in sorted(base.rglob("*")):
        if p.suffix.lower() in TEXT_EXTENSIONS and p.is_file():
            yield (str(p), read_text_relaxed(p))


def read_transcripts_from_files(files: List[str]) -> Iterable[Tuple[str, str]]:
    for f in files:
        p = Path(f)
        if p.exists() and p.is_file():
            yield (str(p), read_text_relaxed(p))
        else:
            raise FileNotFoundError(f"Transcript file not found: {f}")


def read_text_relaxed(path: Path) -> str:
    # Try utf-8, then latin-1
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return path.read_text(encoding="latin-1", errors="ignore")
