import subprocess
import tempfile
import unittest
from pathlib import Path

from macos.checks import check_dirs, check_head

ROOT = Path(__file__).resolve().parent.parent


def git(repo, *args):
    base = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    return subprocess.run([*base, *args], check=True, capture_output=True, text=True).stdout.strip()


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class CheckHeadTest(unittest.TestCase):
    def test_accepts_pinned_commit_and_rejects_moved_head(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            git(tmp, "init", "-q")
            git(tmp, "commit", "-q", "--allow-empty", "-m", "a")
            pinned = git(tmp, "rev-parse", "HEAD")
            check_head(Path(tmp), pinned)
            git(tmp, "commit", "-q", "--allow-empty", "-m", "b")
            with self.assertRaises(ValueError):
                check_head(Path(tmp), pinned)


class CheckDirsTest(unittest.TestCase):
    def listing(self, prefix, libexec=None):
        libexec = libexec or prefix + "/libexec"
        return f"sysconfdir:/etc/gnupg\nbindir:{prefix}/bin\nlibexecdir:{libexec}\ndatadir:{prefix}/share/gnupg\n"

    def test_accepts_dirs_inside_bundle(self):
        check_dirs(self.listing("/tmp/Carpeta ñ/App/Contents"), "/tmp/Carpeta ñ/App/Contents")

    def test_rejects_helper_outside_bundle(self):
        with self.assertRaises(ValueError):
            check_dirs(self.listing("/app/Contents", libexec="/Users/x/CraftRoot/libexec"), "/app/Contents")

    def test_rejects_sibling_with_same_prefix(self):
        with self.assertRaises(ValueError):
            check_dirs(self.listing("/app/Contents.old"), "/app/Contents")

    def test_rejects_missing_dir(self):
        with self.assertRaises(ValueError):
            check_dirs("bindir:/app/Contents/bin\n", "/app/Contents")


class ScriptWiringTest(unittest.TestCase):
    """Solo comprueban que los scripts llaman a las protecciones; la prueba real es CI."""

    def test_build_pins_and_rechecks_craft_and_recipes(self):
        script = read("macos/build.sh")
        self.assertIn('--set revision="$CRAFT_COMMIT" craft/craft-core', script)
        self.assertIn('--set revision="$BLUEPRINTS_COMMIT" craft/craft-blueprints-kde', script)
        after_package = script.split("craft --package kde/pim/kleopatra")[1]
        self.assertIn("check_pins", after_package)

    def test_build_hides_android_sdk_before_bootstrapping_craft(self):
        # Con estas dos variables (las trae el runner de GitHub), Craft se configura para Android
        script = read("macos/build.sh")
        unset = "unset ANDROID_NDK ANDROID_SDK_ROOT"
        self.assertIn(unset, script)
        self.assertLess(script.index(unset), script.index('python3 "$work/craft/setup/CraftBootstrap.py"'))

    def test_verify_hides_build_tree_before_running_gnupg(self):
        script = read("macos/verify_dmg.sh")
        self.assertIn('mv "$craft_root" "$craft_root.off"', script)
        hidden = script.index('mv "$craft_root" "$craft_root.off"')
        self.assertLess(hidden, script.index('"$contents/MacOS/kleopatra" --version'))
        self.assertLess(hidden, script.index("smoke_gpg.py"))
        self.assertIn("macos.checks dirs", script)
        self.assertIn("Carpeta ñ", script)

    def test_intel_runner_removes_homebrew_libraries(self):
        workflow = read(".github/workflows/macos.yml")
        self.assertIn("brew unlink", workflow)
        self.assertLess(workflow.index("brew unlink"), workflow.index("bash macos/build.sh"))

    def test_linux_allows_user_namespaces_before_flatpak(self):
        workflow = read(".github/workflows/linux.yml")
        self.assertIn("apparmor_restrict_unprivileged_userns=0", workflow)
        self.assertLess(workflow.index("apparmor_restrict_unprivileged_userns=0"),
                        workflow.index("flatpak-builder --user"))


if __name__ == "__main__":
    unittest.main()
