import copy
import unittest

from linux.make_manifest import GIT_PINS, pin_manifest

VERSIONS = {key: str(i) * 40 for i, key in enumerate(GIT_PINS.values(), start=1)}


def manifest() -> dict:
    git = [
        {"name": name, "sources": [{"type": "git", "url": f"https://invent.kde.org/x/{name}", "branch": "master"}]}
        for name in ("libkleo", "kmbox", "mimetreeparser", "kpimtextedit", "ktextaddons")
    ]
    gpgme = {"name": "gpgme", "sources": [{"type": "archive", "url": "https://gnupg.org/g.tar.bz2", "sha256": "a" * 64}]}
    kleopatra = {"name": "kleopatra", "sources": [{"type": "dir", "path": "."}], "config-opts": ["-DBUILD_TESTING=OFF"]}
    return {"app-id": "org.kde.kleopatra", "modules": [gpgme, *git, kleopatra]}


def module(result: dict, name: str) -> dict:
    return next(m for m in result["modules"] if m["name"] == name)


class PinManifestTest(unittest.TestCase):
    def test_git_modules_pinned(self):
        result = pin_manifest(manifest(), VERSIONS, [])
        for name, key in GIT_PINS.items():
            source = module(result, name)["sources"][0]
            self.assertEqual(source["commit"], VERSIONS[key], name)
            self.assertNotIn("branch", source)
        self.assertEqual(len(GIT_PINS), 5)

    def test_unknown_git_module_fails(self):
        data = manifest()
        data["modules"].insert(0, {"name": "nuevo", "sources": [{"type": "git", "url": "u", "branch": "master"}]})
        with self.assertRaises(ValueError):
            pin_manifest(data, VERSIONS, [])

    def test_unverified_archive_fails(self):
        data = manifest()
        del data["modules"][0]["sources"][0]["sha256"]
        with self.assertRaises(ValueError):
            pin_manifest(data, VERSIONS, [])

    def test_missing_kleopatra_module_fails(self):
        data = manifest()
        data["modules"].pop()
        with self.assertRaises(ValueError):
            pin_manifest(data, VERSIONS, [])

    def test_kleopatra_source(self):
        result = pin_manifest(manifest(), VERSIONS, ["0001-a.patch", "0002-b.patch"])
        kleopatra = module(result, "kleopatra")
        self.assertEqual(
            kleopatra["sources"],
            [
                {"type": "dir", "path": "kleopatra"},
                {"type": "patch", "path": "0001-a.patch"},
                {"type": "patch", "path": "0002-b.patch"},
            ],
        )
        self.assertIn("-DENABLE_AKONADISUPPORT=OFF", kleopatra["config-opts"])
        self.assertIn("-DBUILD_TESTING=OFF", kleopatra["config-opts"])

    def test_input_not_mutated(self):
        data = manifest()
        original = copy.deepcopy(data)
        pin_manifest(data, VERSIONS, ["0001-a.patch"])
        self.assertEqual(data, original)


if __name__ == "__main__":
    unittest.main()
