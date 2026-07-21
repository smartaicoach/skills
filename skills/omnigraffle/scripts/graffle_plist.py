#!/usr/bin/env python3
"""
graffle_plist.py - format-agnostic OmniGraffle document operations.

Works without OmniGraffle installed. Handles all five on-disk variants of an
OmniGraffle-family document (.graffle / .gtemplate / .gstencil):

  1. Zip archive            (starts b"PK\\x03\\x04")
  2. Finder package (dir)   (a directory containing data.plist)
  3. Gzip flat plist        (starts b"\\x1f\\x8b")
  4. Uncompressed XML plist (starts b"<?xml")
  5. Binary plist           (starts b"bplist00")

Subcommands (each also usable as a library function):

  detect            <input>
  inspect           <input>
  extract           <input> <output_dir>
  inventory         <input> <output_json>
  plist-to-typed-json  <input.plist> <output.json>
  typed-json-to-plist  <input.json> <output.plist> [--format xml|binary]
  validate          <input>
  compare-structure <a> <b>

No third-party dependencies: standard library only (plistlib, zipfile, gzip,
json, hashlib, shutil, tempfile, argparse).
"""

import argparse
import base64
import datetime
import gzip
import hashlib
import io
import json
import plistlib
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

MAGIC_ZIP = b"PK\x03\x04"
MAGIC_GZIP = b"\x1f\x8b"
MAGIC_BPLIST = b"bplist00"


# --------------------------------------------------------------------------
# detect
# --------------------------------------------------------------------------

def detect(path: str) -> dict:
    """Identify which of the five container variants `path` is."""
    p = Path(path)
    if not p.exists():
        return {"path": str(p), "variant": "missing", "detail": "path does not exist"}

    if p.is_dir():
        has_plist = (p / "data.plist").exists()
        return {
            "path": str(p),
            "variant": "package-directory",
            "detail": "directory; data.plist present" if has_plist else
                      "directory; NO data.plist found at top level - check subfolders",
        }

    with open(p, "rb") as f:
        head = f.read(8)

    if head.startswith(MAGIC_ZIP):
        try:
            with zipfile.ZipFile(p) as zf:
                names = zf.namelist()
            has_root_plist = "data.plist" in names
            return {
                "path": str(p),
                "variant": "zip-archive",
                "detail": f"{len(names)} entries; data.plist at root: {has_root_plist}",
                "entries": names[:50],
            }
        except zipfile.BadZipFile as e:
            return {"path": str(p), "variant": "zip-archive", "detail": f"zip signature but BadZipFile: {e}"}

    if head.startswith(MAGIC_GZIP):
        try:
            with gzip.open(p, "rb") as gf:
                inner_head = gf.read(64)
            inner_kind = _sniff_plist_kind(inner_head)
            return {
                "path": str(p),
                "variant": "gzip-flat-plist",
                "detail": f"gzip wraps a {inner_kind} plist",
            }
        except OSError as e:
            return {"path": str(p), "variant": "gzip-flat-plist", "detail": f"gzip signature but failed to decompress: {e}"}

    kind = _sniff_plist_kind(head + open(p, "rb").read(256))
    if kind != "unknown":
        return {"path": str(p), "variant": f"{kind}-plist", "detail": "flat plist file, no archive wrapper"}

    return {"path": str(p), "variant": "unknown", "detail": f"unrecognized header: {head!r}"}


def _sniff_plist_kind(head: bytes) -> str:
    if head.startswith(MAGIC_BPLIST):
        return "binary"
    stripped = head.lstrip()
    if stripped.startswith(b"<?xml") or stripped.startswith(b"<!DOCTYPE plist") or stripped.startswith(b"<plist"):
        return "xml"
    return "unknown"


# --------------------------------------------------------------------------
# extract -> always produces <output_dir>/data.plist plus sibling assets
# --------------------------------------------------------------------------

def extract(path: str, output_dir: str) -> dict:
    info = detect(path)
    variant = info["variant"]
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    p = Path(path)

    if variant == "package-directory":
        for item in p.iterdir():
            dest = out / item.name
            if item.is_dir():
                shutil.copytree(item, dest, dirs_exist_ok=True)
            else:
                shutil.copy2(item, dest)
        if not (out / "data.plist").exists():
            raise FileNotFoundError(f"package directory {p} has no top-level data.plist; check {list(p.iterdir())}")

    elif variant == "zip-archive":
        with zipfile.ZipFile(p) as zf:
            zf.extractall(out)
        # data.plist may be nested one level deep if the zip had an enclosing folder
        if not (out / "data.plist").exists():
            candidates = list(out.rglob("data.plist"))
            if not candidates:
                raise FileNotFoundError(f"no data.plist found anywhere inside {p}")
            # Normalize: copy the found plist (and its directory's siblings) up to the root
            src_dir = candidates[0].parent
            if src_dir != out:
                for item in src_dir.iterdir():
                    dest = out / item.name
                    if item.is_dir():
                        shutil.copytree(item, dest, dirs_exist_ok=True)
                    else:
                        shutil.copy2(item, dest)

    elif variant == "gzip-flat-plist":
        with gzip.open(p, "rb") as gf:
            data = gf.read()
        (out / "data.plist").write_bytes(data)

    elif variant in ("xml-plist", "binary-plist"):
        shutil.copy2(p, out / "data.plist")

    else:
        raise ValueError(f"cannot extract unrecognized variant '{variant}' for {p} (detect() said: {info})")

    return {"output_dir": str(out), "variant": variant, "files": sorted(str(f.relative_to(out)) for f in out.rglob("*") if f.is_file())}


# --------------------------------------------------------------------------
# inventory - concise, defensive structural summary (never assumes a fixed schema)
# --------------------------------------------------------------------------

def _load_plist_dict(plist_path: Path):
    with open(plist_path, "rb") as f:
        return plistlib.load(f)


def _bounds_str(g: dict):
    for key in ("Bounds", "Frame", "CanvasSize"):
        if key in g:
            return g[key]
    return None


def _walk_graphics(graphics, layer_name=None, acc=None, depth=0, parent_id=None):
    """Recursively walk a GraphicsList-shaped structure, collecting a flat summary
    without assuming any fixed nesting depth. Defensive: skips anything not shaped
    like a graphic dict rather than raising."""
    if acc is None:
        acc = []
    if not isinstance(graphics, list):
        return acc
    for g in graphics:
        if not isinstance(g, dict):
            continue
        cls = g.get("Class", "Unknown")
        entry = {
            "class": cls,
            "id": g.get("ID"),
            "layer": layer_name,
            "depth": depth,
            "bounds": _bounds_str(g),
            "rotation": g.get("Rotation"),
            "name": (g.get("UserInfo") or {}).get("Name") if isinstance(g.get("UserInfo"), dict) else None,
        }
        text = g.get("Text")
        if isinstance(text, dict):
            runs = text.get("Text") or text.get("RTFD") or ""
            entry["text_present"] = bool(runs)
        acc.append(entry)
        # Groups and table groups nest another graphics array - key name varies.
        nested = None
        for key in ("Graphics", "GraphicsList"):
            if isinstance(g.get(key), list):
                nested = g[key]
                break
        if nested is not None:
            _walk_graphics(nested, layer_name=layer_name, acc=acc, depth=depth + 1, parent_id=g.get("ID"))
    return acc


def inventory(path: str, tmp_root: str = None) -> dict:
    tmp_created = tmp_root is None
    tmp_root = tmp_root or tempfile.mkdtemp(prefix="graffle_inv_")
    try:
        ext = extract(path, tmp_root)
        plist_path = Path(tmp_root) / "data.plist"
        doc = _load_plist_dict(plist_path)

        result = {
            "source": str(path),
            "container_variant": ext["variant"],
            "application_version": doc.get("ApplicationVersion"),
            "document_version": doc.get("GraphDocumentVersion") or doc.get("UserVersion"),
            "creation_date": _stringify(doc.get("CreationDate")),
            "modification_date": _stringify(doc.get("ModificationDate")),
            "canvases": [],
            "embedded_assets": [f for f in ext["files"] if f != "data.plist"],
            "graphic_class_counts": {},
            "cross_reference_ids": {"defined": [], "referenced": []},
        }

        sheets = doc.get("Sheets")
        if not isinstance(sheets, list):
            # Some very old/edge-case documents may keep a single implicit canvas.
            sheets = [doc] if "GraphicsList" in doc else []

        all_graphics_flat = []
        for idx, sheet in enumerate(sheets):
            if not isinstance(sheet, dict):
                continue
            graphics = sheet.get("GraphicsList") or sheet.get("Graphics") or []
            layers_meta = sheet.get("Layers")
            layer_names = []
            if isinstance(layers_meta, list):
                for lyr in layers_meta:
                    if isinstance(lyr, dict):
                        layer_names.append({
                            "name": lyr.get("Name"),
                            "visible": lyr.get("Visible", True),
                            "locked": lyr.get("Lock", False),
                            "printable": lyr.get("Print", True),
                        })
            walked = _walk_graphics(graphics)
            all_graphics_flat.extend(walked)
            result["canvases"].append({
                "index": idx,
                "title": sheet.get("SheetTitle") or sheet.get("Name") or f"Canvas {idx}",
                "id": sheet.get("UniqueID") or sheet.get("ID"),
                "size": sheet.get("CanvasSize") or sheet.get("Frame"),
                "layer_count": len(layer_names),
                "layers": layer_names,
                "graphic_count": len(walked),
            })

        for entry in all_graphics_flat:
            cls = entry["class"]
            result["graphic_class_counts"][cls] = result["graphic_class_counts"].get(cls, 0) + 1
            if entry["id"] is not None:
                result["cross_reference_ids"]["defined"].append(entry["id"])

        result["total_graphics"] = len(all_graphics_flat)
        result["total_canvases"] = len(result["canvases"])
        return result
    finally:
        if tmp_created:
            shutil.rmtree(tmp_root, ignore_errors=True)


def _stringify(v):
    if isinstance(v, (datetime.datetime, datetime.date)):
        return v.isoformat()
    return v


# --------------------------------------------------------------------------
# typed JSON <-> plist (lossless round trip, see references/file-formats.md)
# --------------------------------------------------------------------------

def _to_typed_json(obj):
    if isinstance(obj, dict):
        return {k: _to_typed_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_to_typed_json(v) for v in obj]
    if isinstance(obj, bytes):
        return {"__plist_type__": "data", "base64": base64.b64encode(obj).decode("ascii")}
    if isinstance(obj, (datetime.datetime, datetime.date)):
        return {"__plist_type__": "date", "iso8601": obj.isoformat()}
    if isinstance(obj, bool):
        return obj  # bool must be checked before int (bool is an int subclass)
    if isinstance(obj, int):
        return {"__plist_type__": "int", "value": obj}
    if isinstance(obj, float):
        return {"__plist_type__": "real", "value": obj}
    return obj  # str, None


def _from_typed_json(obj):
    if isinstance(obj, dict):
        if set(obj.keys()) >= {"__plist_type__"}:
            t = obj["__plist_type__"]
            if t == "data":
                return base64.b64decode(obj["base64"])
            if t == "date":
                return datetime.datetime.fromisoformat(obj["iso8601"])
            if t == "int":
                return int(obj["value"])
            if t == "real":
                return float(obj["value"])
            raise ValueError(f"unknown __plist_type__ marker: {t}")
        return {k: _from_typed_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_from_typed_json(v) for v in obj]
    return obj


def plist_to_typed_json(plist_path: str, json_path: str):
    with open(plist_path, "rb") as f:
        data = plistlib.load(f)
    typed = _to_typed_json(data)
    with open(json_path, "w") as f:
        json.dump(typed, f, indent=2, sort_keys=False)
    return {"plist": plist_path, "json": json_path}


def typed_json_to_plist(json_path: str, plist_path: str, fmt: str = "xml"):
    with open(json_path) as f:
        typed = json.load(f)
    data = _from_typed_json(typed)
    fmt_const = plistlib.FMT_BINARY if fmt == "binary" else plistlib.FMT_XML
    with open(plist_path, "wb") as f:
        plistlib.dump(data, f, fmt=fmt_const)
    return {"json": json_path, "plist": plist_path, "format": fmt}


# --------------------------------------------------------------------------
# validate - structural only (no OmniGraffle involved; see references/validation.md
# for what still needs the live application)
# --------------------------------------------------------------------------

def validate(path: str) -> dict:
    problems = []
    info = detect(path)
    variant = info["variant"]
    if variant in ("missing", "unknown"):
        return {"path": path, "valid": False, "variant": variant, "problems": [info["detail"]]}

    if variant == "zip-archive":
        try:
            with zipfile.ZipFile(path) as zf:
                bad = zf.testzip()
                if bad:
                    problems.append(f"corrupt member in archive: {bad}")
        except zipfile.BadZipFile as e:
            problems.append(f"BadZipFile: {e}")

    tmp = tempfile.mkdtemp(prefix="graffle_val_")
    try:
        ext = extract(path, tmp)
        plist_path = Path(tmp) / "data.plist"
        try:
            doc = _load_plist_dict(plist_path)
        except Exception as e:  # noqa: BLE001 - want to report any plistlib failure, not crash
            problems.append(f"data.plist failed to parse: {e}")
            doc = None

        if doc is not None:
            # Cross-check every asset filename referenced anywhere in the plist exists on disk.
            referenced = set()
            _collect_asset_references(doc, referenced)
            present = set(ext["files"])
            missing = sorted(f for f in referenced if f not in present)
            if missing:
                problems.append(f"referenced assets not found in extracted output: {missing}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    return {"path": path, "variant": variant, "valid": len(problems) == 0, "problems": problems}


def _collect_asset_references(obj, out: set):
    """Best-effort: look for string values that look like a relative filename with an
    image-like extension. This is a heuristic (asset reference keys vary by document),
    used only to flag obviously-missing files, not as the authoritative asset list."""
    IMAGE_EXTS = (".png", ".tiff", ".tif", ".jpg", ".jpeg", ".pdf", ".gif", ".eps")
    if isinstance(obj, dict):
        for v in obj.values():
            _collect_asset_references(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _collect_asset_references(v, out)
    elif isinstance(obj, str):
        if obj.lower().endswith(IMAGE_EXTS) and "/" not in obj:
            out.add(obj)


# --------------------------------------------------------------------------
# compare-structure - semantic equality check, e.g. after a plist round trip
# --------------------------------------------------------------------------

def compare_structure(a_path: str, b_path: str) -> dict:
    def _load_any(p):
        p = Path(p)
        if p.suffix == ".json":
            with open(p) as f:
                return _from_typed_json(json.load(f))
        tmp = tempfile.mkdtemp(prefix="graffle_cmp_")
        try:
            extract(str(p), tmp)
            return _load_plist_dict(Path(tmp) / "data.plist")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    a = _load_any(a_path)
    b = _load_any(b_path)
    diffs = []
    _diff(a, b, "$", diffs)
    return {"a": a_path, "b": b_path, "equal": len(diffs) == 0, "diff_count": len(diffs), "diffs": diffs[:200]}


def _diff(a, b, path, diffs):
    if type(a) is not type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        diffs.append(f"{path}: type mismatch {type(a).__name__} vs {type(b).__name__}")
        return
    if isinstance(a, dict):
        keys = set(a.keys()) | set(b.keys())
        for k in sorted(keys, key=str):
            if k not in a:
                diffs.append(f"{path}.{k}: missing in A")
            elif k not in b:
                diffs.append(f"{path}.{k}: missing in B")
            else:
                _diff(a[k], b[k], f"{path}.{k}", diffs)
    elif isinstance(a, list):
        if len(a) != len(b):
            diffs.append(f"{path}: length mismatch {len(a)} vs {len(b)}")
        for i, (av, bv) in enumerate(zip(a, b)):
            _diff(av, bv, f"{path}[{i}]", diffs)
    else:
        if a != b:
            diffs.append(f"{path}: value mismatch {a!r} vs {b!r}")


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def _print_json(obj):
    print(json.dumps(obj, indent=2, sort_keys=False, default=str))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="graffle_plist.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_detect = sub.add_parser("detect")
    p_detect.add_argument("input")

    p_inspect = sub.add_parser("inspect")
    p_inspect.add_argument("input")

    p_extract = sub.add_parser("extract")
    p_extract.add_argument("input")
    p_extract.add_argument("output_dir")

    p_inventory = sub.add_parser("inventory")
    p_inventory.add_argument("input")
    p_inventory.add_argument("output_json")

    p_p2j = sub.add_parser("plist-to-typed-json")
    p_p2j.add_argument("input")
    p_p2j.add_argument("output")

    p_j2p = sub.add_parser("typed-json-to-plist")
    p_j2p.add_argument("input")
    p_j2p.add_argument("output")
    p_j2p.add_argument("--format", choices=["xml", "binary"], default="xml")

    p_validate = sub.add_parser("validate")
    p_validate.add_argument("input")

    p_compare = sub.add_parser("compare-structure")
    p_compare.add_argument("a")
    p_compare.add_argument("b")

    args = parser.parse_args(argv)

    if args.command == "detect":
        _print_json(detect(args.input))
    elif args.command == "inspect":
        inv = inventory(args.input)
        summary = {
            "source": inv["source"],
            "container_variant": inv["container_variant"],
            "application_version": inv["application_version"],
            "total_canvases": inv["total_canvases"],
            "total_graphics": inv["total_graphics"],
            "graphic_class_counts": inv["graphic_class_counts"],
            "embedded_asset_count": len(inv["embedded_assets"]),
        }
        _print_json(summary)
    elif args.command == "extract":
        _print_json(extract(args.input, args.output_dir))
    elif args.command == "inventory":
        inv = inventory(args.input)
        with open(args.output_json, "w") as f:
            json.dump(inv, f, indent=2, default=str)
        print(f"wrote {args.output_json}")
    elif args.command == "plist-to-typed-json":
        _print_json(plist_to_typed_json(args.input, args.output))
    elif args.command == "typed-json-to-plist":
        _print_json(typed_json_to_plist(args.input, args.output, args.format))
    elif args.command == "validate":
        result = validate(args.input)
        _print_json(result)
        sys.exit(0 if result["valid"] else 1)
    elif args.command == "compare-structure":
        result = compare_structure(args.a, args.b)
        _print_json(result)
        sys.exit(0 if result["equal"] else 1)


if __name__ == "__main__":
    main()
