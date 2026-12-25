"""Private, atomic, per-note storage. No GTK dependency."""
import json
import os
from pathlib import Path
import tempfile
import time
import uuid
import xml.etree.ElementTree as ET

ROOT = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "panel-notes"
NOTES = ROOT / "notes"
TRASH = ROOT / "trash"


def title(text):
    return (text.split("\n", 1)[0].strip() or "Ny anteckning")


def note_id(value):
    canonical = str(uuid.UUID(value))
    if canonical != value:
        raise ValueError("Ogiltigt antecknings-ID")
    return canonical


def path_for(id_, directory=NOTES):
    return directory / (note_id(id_) + ".json")


def _mkdir(path):
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    path.mkdir(mode=0o700, exist_ok=True)


def _sync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write(id_, text):
    _mkdir(NOTES)
    target = path_for(id_)
    data = {"id": id_, "text": text, "title": title(text), "modified": time.time_ns()}
    fd, temp = tempfile.mkstemp(prefix=".note-", suffix=".tmp", dir=NOTES)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, target)
        _sync_dir(NOTES)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
    return data


def new():
    return write(str(uuid.uuid4()), "")


def read(id_):
    with path_for(id_).open(encoding="utf-8") as f:
        obj = json.load(f)
    if (not isinstance(obj, dict) or obj.get("id") != id_
            or not isinstance(obj.get("text"), str)
            or not isinstance(obj.get("modified"), int)):
        raise ValueError("Ogiltig anteckningsfil")
    obj["title"] = title(obj["text"])
    return obj


def list_notes():
    notes, errors = [], []
    for path in NOTES.glob("*.json"):
        try:
            notes.append(read(path.stem))
        except (OSError, ValueError, KeyError, TypeError) as e:
            errors.append(f"{path.name}: {e}")
    notes.sort(key=lambda n: (-int(n.get("modified", 0)), n["id"]))
    return {"notes": notes, "errors": errors}


def trash(id_):
    _mkdir(TRASH)
    os.replace(path_for(id_), path_for(id_, TRASH))
    _sync_dir(NOTES)
    _sync_dir(TRASH)


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def import_gnote(directory):
    """Copy plain text from Gnote XML without altering any originals."""
    directory = Path(directory)
    if not directory.is_dir():
        raise ValueError("Mappen finns inte")
    result = {"imported": 0, "skipped": 0, "errors": []}
    for path in sorted(directory.glob("*.note")):
        try:
            if path.stat().st_size > 32 * 1024 * 1024:
                raise ValueError("Filen är större än 32 MB")
            root = ET.parse(path).getroot()
            if _local(root.tag) != "note":
                raise ValueError("Inte en Gnote-anteckning")
            contents = next((e for e in root.iter() if _local(e.tag) == "note-content"), None)
            if contents is None:
                raise ValueError("Saknar note-content")
            title_node = next((e for e in root if _local(e.tag) == "title"), None)
            text = "".join(contents.itertext()).replace("\r\n", "\n").replace("\r", "\n")
            old_title = "".join(title_node.itertext()).strip() if title_node is not None else ""
            if old_title and title(text) != old_title:
                text = old_title + "\n\n" + text
            # Gnote filenames are stable GUIDs; importing again does not overwrite.
            id_ = str(uuid.uuid5(uuid.NAMESPACE_URL, "panel-notes:gnote:" + path.stem.lower()))
            if path_for(id_).exists() or path_for(id_, TRASH).exists():
                result["skipped"] += 1
                continue
            write(id_, text)
            result["imported"] += 1
        except (OSError, ValueError, ET.ParseError) as e:
            result["errors"].append(f"{path.name}: {e}")
    return result
