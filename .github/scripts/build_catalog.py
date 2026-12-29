#!/usr/bin/env python3
import hashlib
import json
import sys
import zipfile
from pathlib import Path

# Raise this only for a change older apps cannot read; they refuse a newer number. New keys are fine.
FORMAT_VERSION = 1

# A starting point for authors, not a game: its scripts are empty.
NOT_PUBLISHED = {"org.team03.template"}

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

    # What the app shows before a download, and what it checks the download against.
    package = {
        "id": game_id,
        "version": version,
        "name": manifest["name"],
        "authors": manifest.get("authors", []),
        "players": {"min": manifest["players"]["min"], "max": manifest["players"]["max"]},
        "file": zip_name,
        "size": zip_path.stat().st_size,
        "sha256": hashlib.sha256(zip_path.read_bytes()).hexdigest(),
    }
    if "description" in manifest:
        package["description"] = manifest["description"]
    return package

def main():
    if len(sys.argv) != 3:
        sys.exit("usage: build_catalog.py <output folder> <release tag>")
    out_dir = Path(sys.argv[1]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    packages = []
    for entry in sorted(Path(".").iterdir(), key=lambda p: p.name):
        if entry.name in NOT_PUBLISHED:
            continue
        if entry.is_dir() and (entry / "game.json").is_file():
            packages.append(build_package(entry, out_dir))

    # The app downloads from exactly this release, so an older list still finds its files.
    catalog = {"formatVersion": FORMAT_VERSION, "release": sys.argv[2], "packages": packages}
    (out_dir / "catalog.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()