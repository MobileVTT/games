#!/usr/bin/env python3
import json
import sys
import zipfile
from pathlib import Path

def build_package(game_dir, out_dir):
    manifest_path = game_dir / "game.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    game_id = manifest.get("id")
    version = manifest.get("version")

    if not game_id or not isinstance(game_id, str):
        raise ValueError(f"Missing or invalid 'id' in {manifest_path}")
    if not version or not isinstance(version, str):
        raise ValueError(f"Missing or invalid 'version' in {manifest_path}")
    if game_dir.name != game_id:
        raise ValueError(f"Folder '{game_dir.name}' does not match game.json id '{game_id}'")

    zip_name = f"{game_id}-{version}.zip"
    zip_path = out_dir / zip_name

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in sorted(game_dir.rglob("*")):
            if file_path.is_file():
                archive.write(file_path, arcname=file_path.relative_to(game_dir).as_posix())

    return {"id": game_id, "version": version, "file": zip_name}

def main():
    out_name = sys.argv[1] if len(sys.argv) > 1 else "dist"
    out_dir = Path(out_name).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    packages = []
    for entry in sorted(Path(".").iterdir(), key=lambda p: p.name):
        if entry.is_dir() and (entry / "game.json").is_file():
            packages.append(build_package(entry, out_dir))

    catalog = {"packages": packages}
    (out_dir / "catalog.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()