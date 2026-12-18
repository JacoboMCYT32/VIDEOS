"""V3.5: independent catalog validation; no rendering dependencies."""
import json
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent / "assets/realtime/catalog.json"

def load_catalog(path=DEFAULT):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema") != 1:
        raise ValueError("Unsupported catalog schema")
    index = {}
    for asset in data["assets"]:
        kind, ident = asset["kind"], asset["id"]
        if kind not in {"scene", "actor", "prop", "action"} or not isinstance(ident, str) or not ident:
            raise ValueError("Invalid asset identity")
        key = (kind, ident)
        if key in index:
            raise ValueError(f"Duplicate asset: {kind}/{ident}")
        if not asset.get("origin") or not asset.get("license") or type(asset.get("seed")) is not int:
            raise ValueError(f"Missing provenance or seed: {ident}")
        if asset.get("status") not in {"implemented", "planned"}:
            raise ValueError(f"Invalid asset status: {ident}")
        index[key] = asset
    return index

def require_asset(index, kind, ident):
    asset = index.get((kind, ident))
    if asset is None:
        raise ValueError(f"Unknown {kind}: {ident}")
    if asset["status"] != "implemented":
        raise ValueError(f"Asset not implemented: {kind}/{ident}")
    return asset

def validate_script(script, index):
    for shot in script["shots"]:
        require_asset(index, "scene", shot["scene"])
        require_asset(index, "action", shot["action"])
        for actor in shot.get("actors", []):
            require_asset(index, "actor", actor)
        for prop in shot.get("props", []):
            require_asset(index, "prop", prop)
