import tempfile
import unittest
from pathlib import Path

from scripts.versions import REQUIRED, load_versions

ROOT = Path(__file__).resolve().parent.parent


def valid() -> dict:
    values = {}
    for key in REQUIRED:
        if key.endswith("_COMMIT"):
            values[key] = "a" * 40
        elif key.endswith("_SHA256"):
            values[key] = "b" * 64
        else:
            values[key] = "v1"
    return values


def load(values: dict):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "versions.env"
        path.write_text("# comentario\n\n" + "".join(f"{k}={v}\n" for k, v in values.items()), encoding="utf-8")
        return load_versions(path)


class VersionsTest(unittest.TestCase):
    def test_reads_values_and_ignores_comments(self):
        self.assertEqual(load(valid()), valid())

    def test_rejects_short_commit(self):
        with self.assertRaises(ValueError):
            load(valid() | {"LIBKLEO_COMMIT": "abc"})

    def test_rejects_bad_sha256(self):
        with self.assertRaises(ValueError):
            load(valid() | {"CRAFT_BOOTSTRAP_SHA256": "b" * 63})

    def test_rejects_missing_key(self):
        values = valid()
        del values["KMBOX_COMMIT"]
        with self.assertRaises(ValueError):
            load(values)

    def test_repo_file_is_valid(self):
        self.assertEqual(load_versions(ROOT / "versions.env")["KLEOPATRA_TAG"], "v26.08.3")

    def test_ktextaddons_is_the_release_kpimtextedit_requires(self):
        # kpimtextedit v26.08.3 pide KF6TextEmoticonsWidgets 2.0.2; la rama 1.9 del
        # manifiesto original solo da 1.9.1 y CMake falla. Este es el commit de v2.0.2.
        pinned = load_versions(ROOT / "versions.env")["KTEXTADDONS_COMMIT"]
        self.assertEqual(pinned, "6c9df0c704d8769595e3dd020fe70fdf9e609091")


if __name__ == "__main__":
    unittest.main()
