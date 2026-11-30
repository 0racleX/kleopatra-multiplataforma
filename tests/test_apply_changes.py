import tempfile
import unittest
from pathlib import Path

from macos.apply_changes import apply

CMAKE = """add_subdirectory(conf)

set_target_properties(kleopatra_bin PROPERTIES OUTPUT_NAME kleopatra)
"""
MAIN = """#include <memory>

int main(int argc, char **argv)
{
    startupTimer.start();

    // Initialize GpgME
}
"""


class ApplyChangesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.tree = Path(self.tmp.name)
        (self.tree / "src").mkdir()
        self.write("CMakeLists.txt", CMAKE)
        self.write("main.cpp", MAIN)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        (self.tree / "src" / name).write_text(text, encoding="utf-8", newline="\n")

    def read(self, name):
        return (self.tree / "src" / name).read_text(encoding="utf-8")

    def test_copies_bundle_layout(self):
        apply(self.tree)
        self.assertIn("gpgconf.ctl", self.read("macos/CMakeLists.txt"))
        self.assertIn("${KLEOPATRA_GNUPG_ROOTDIR}", self.read("macos/gpgconf.ctl"))

    def test_cmake_gets_subdirectory_and_bundle_properties(self):
        apply(self.tree)
        text = self.read("CMakeLists.txt")
        self.assertIn("add_subdirectory(conf)\nif (APPLE)\n    add_subdirectory(macos)\nendif()\n", text)
        self.assertIn('MACOSX_BUNDLE_GUI_IDENTIFIER "org.kde.kleopatra"', text)

    def test_bundled_gnupg_is_selected_before_gpgme_starts(self):
        apply(self.tree)
        text = self.read("main.cpp")
        definition = text.index("static void useBundledGnuPG()")
        main = text.index("int main(")
        call = text.index("useBundledGnuPG();", main)
        self.assertLess(definition, main)
        self.assertLess(call, text.index("// Initialize GpgME"))

    def test_missing_anchor_fails_without_changing_anything(self):
        self.write("main.cpp", "int main()\n{\n}\n")
        with self.assertRaises(ValueError):
            apply(self.tree)
        self.assertEqual(self.read("CMakeLists.txt"), CMAKE)
        self.assertFalse((self.tree / "src" / "macos").exists())

    def test_applying_twice_fails(self):
        apply(self.tree)
        with self.assertRaises(ValueError):
            apply(self.tree)


if __name__ == "__main__":
    unittest.main()
