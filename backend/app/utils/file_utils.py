from pathlib import Path

def safe_remove(path: Path):
    try:
        path.unlink()
    except Exception:
        pass
