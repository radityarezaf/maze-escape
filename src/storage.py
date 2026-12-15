"""Optional local records. A read-only home directory must not block play."""
import json
from pathlib import Path


def record(key: str, score: int, path: Path | None = None) -> int | None:
    try:
        path = path or Path.home() / ".maze-escape" / "scores.json"
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            data = {}
        if not isinstance(data, dict):
            data = {}
        best = data.get(key)
        if type(best) is not int or score > best:
            data[key] = score
            path.parent.mkdir(exist_ok=True, parents=True)
            temp = path.with_suffix(".tmp")
            temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
            temp.replace(path)
        return data[key]
    except (OSError, RuntimeError):
        return None
