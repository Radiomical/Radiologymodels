"""Inventario conservador: las referencias dinamicas impiden inferir borrados seguros."""
import json
import re
from collections import Counter
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "static"
APPS = [p for p in ROOT.iterdir() if p.is_dir() and (p / "apps.py").exists()]


def audit():
    references = set()
    templates = list((ROOT / "templates").rglob("*.html"))
    for app in APPS:
        templates.extend((app / "templates").rglob("*.html"))
    for template in templates:
        text = template.read_text(encoding="utf-8")
        references.update(re.findall(r"{%\s*static\s+['\"]([^'\"]+)['\"]", text))
        references.update(re.findall(r"[\"']/static/([^\"'?#]+)", text))
    direct = set(references)
    pending = list(references)
    visited = set()
    while pending:
        name = pending.pop()
        if name in visited:
            continue
        visited.add(name)
        path = STATIC / name
        if path.suffix.lower() != ".css" or not path.is_file():
            continue
        for url in re.findall(r"url\(\s*['\"]?([^)'\"\s]+)", path.read_text(encoding="utf-8")):
            if url.startswith(("data:", "http:", "https:", "//", "#")):
                continue
            url = url.split("?", 1)[0].split("#", 1)[0]
            # La réplica histórica usa Python 3.8, anterior a str.removeprefix.
            target = STATIC / url[len("/static/"):] if url.startswith("/static/") else path.parent / url
            try:
                relative = target.resolve().relative_to(STATIC.resolve()).as_posix()
            except ValueError:
                continue
            references.add(relative)
            pending.append(relative)
    all_files = {p.relative_to(STATIC).as_posix(): p for p in STATIC.rglob("*") if p.is_file() and p.name != ".DS_Store"}
    candidates = sorted(set(all_files) - references)
    groups = Counter(str(PurePosixPath(p).parent) for p in candidates)
    return {
        "templates": len(templates),
        "direct_references": sorted(direct),
        "references_including_css": sorted(references),
        "missing": sorted(p for p in references if not (STATIC / p).is_file()),
        "static_files": len(all_files),
        "static_bytes": sum(p.stat().st_size for p in all_files.values()),
        "unreferenced_by_directory": dict(sorted(groups.items())),
        "unreferenced_count": len(candidates),
        "note": "Sin referencia literal no significa sin uso: CKEditor/admin cargan recursos dinamicos y la BD puede contener rutas. No se elimina ningun candidato automaticamente.",
    }


if __name__ == "__main__":
    result = audit()
    print(json.dumps(result, ensure_ascii=True, indent=2))
    raise SystemExit(bool(result["missing"]))
