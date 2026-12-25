import os
from pathlib import Path
import tempfile
import unittest
import sys
import importlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "panel-notes@local"))


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old = os.environ.get("XDG_DATA_HOME")
        os.environ["XDG_DATA_HOME"] = self.temp.name
        import store
        self.store = importlib.reload(store)

    def tearDown(self):
        if self.old is None:
            os.environ.pop("XDG_DATA_HOME", None)
        else:
            os.environ["XDG_DATA_HOME"] = self.old
        self.temp.cleanup()

    def test_create_and_update(self):
        data = self.store.new()
        self.assertEqual(data["title"], "Ny anteckning")
        body = "Svensk titel\nÅäö och emoji 😀"
        self.store.write(data["id"], body)
        self.assertEqual(self.store.read(data["id"])["text"], body)
        self.assertEqual(self.store.list_notes()["notes"][0]["title"], "Svensk titel")
        self.assertEqual(self.store.path_for(data["id"]).stat().st_mode & 0o777, 0o600)
        self.assertFalse(list(self.store.NOTES.glob("*.tmp")))

    def test_trash(self):
        n = self.store.new()
        self.store.trash(n["id"])
        self.assertFalse(self.store.path_for(n["id"]).exists())
        self.assertTrue(self.store.path_for(n["id"], self.store.TRASH).exists())

    def test_import_namespace_formatting_and_duplicate(self):
        src = Path(self.temp.name) / "gnote"
        src.mkdir()
        original = src / "abc.note"
        xml = '<note xmlns="http://beatniksoftware.com/tomboy"><title>Titel</title><text><note-content>Titel\n\n<strong>Fet</strong> och vanlig &amp; text</note-content></text></note>'
        original.write_text(xml, encoding="utf-8")
        (src / "broken.note").write_text("<not closed", encoding="utf-8")
        result = self.store.import_gnote(src)
        self.assertEqual(result["imported"], 1)
        self.assertEqual(len(result["errors"]), 1)
        note = self.store.list_notes()["notes"][0]
        self.assertEqual(note["text"], "Titel\n\nFet och vanlig & text")
        self.store.write(note["id"], "Ändrad")
        self.assertEqual(self.store.import_gnote(src)["skipped"], 1)
        self.assertEqual(self.store.read(note["id"])["text"], "Ändrad")
        self.assertEqual(original.read_text(encoding="utf-8"), xml)
        self.store.trash(note["id"])
        self.assertEqual(self.store.import_gnote(src)["skipped"], 1)

    def test_reject_path_traversal(self):
        with self.assertRaises(ValueError):
            self.store.read("../../test")

    def test_corrupt_file_does_not_hide_others(self):
        self.store.new()
        (self.store.NOTES / "garbage.json").write_text("bad", encoding="utf-8")
        data = self.store.list_notes()
        self.assertEqual(len(data["notes"]), 1)
        self.assertEqual(len(data["errors"]), 1)


if __name__ == "__main__":
    unittest.main()
