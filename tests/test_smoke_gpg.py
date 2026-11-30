import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.smoke_gpg import SmokeError, run_cycle


class FakeGpg:
    """Sustituye al proceso gpg: crea las salidas que gpg crearía."""

    def __init__(self, fail_on=None, accept_wrong=False, leak_on_wrong=False):
        self.fail_on, self.accept_wrong, self.leak_on_wrong = fail_on, accept_wrong, leak_on_wrong
        self.calls = []

    def __call__(self, command, **kwargs):
        cwd = Path(kwargs["cwd"])
        self.calls.append((command, cwd))
        if self.fail_on in command:
            return subprocess.CompletedProcess(command, 2, b"", b"fallo simulado")
        wrong = "--decrypt" in command and "incorrecta" in command
        if "--output" in command and (not wrong or self.accept_wrong or self.leak_on_wrong):
            output = cwd / command[command.index("--output") + 1]
            plain = cwd / "prueba ñ.txt"
            output.write_bytes(plain.read_bytes() if "--decrypt" in command else b"x")
        code = 2 if wrong and not self.accept_wrong else 0
        status = b"[GNUPG:] DECRYPTION_OKAY\n[GNUPG:] GOODSIG 1 x\n"
        return subprocess.CompletedProcess(command, code, status, b"")


class SmokeGpgTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.workdir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_successful_cycle(self):
        run_cycle(["gpg"], self.workdir, run=FakeGpg())

    def test_nonzero_exit_raises_smoke_error(self):
        with self.assertRaises(SmokeError):
            run_cycle(["gpg"], self.workdir, run=FakeGpg(fail_on="--import"))

    def test_wrong_passphrase_success_is_failure(self):
        with self.assertRaises(SmokeError):
            run_cycle(["gpg"], self.workdir, run=FakeGpg(accept_wrong=True))

    def test_wrong_passphrase_leaking_output_is_failure(self):
        with self.assertRaises(SmokeError):
            run_cycle(["gpg"], self.workdir, run=FakeGpg(leak_on_wrong=True))

    def test_never_uses_default_homedir(self):
        fake = FakeGpg()
        run_cycle(["gpg"], self.workdir, run=fake)
        self.assertTrue(fake.calls)
        for command, cwd in fake.calls:
            self.assertEqual(cwd, self.workdir)
            self.assertIn(command[command.index("--homedir") + 1], ("a", "b"), command)

    def test_agents_are_killed_even_on_failure(self):
        fake = FakeGpg(fail_on="--import")
        with self.assertRaises(SmokeError):
            run_cycle(["gpg"], self.workdir, run=fake)
        killed = {c[c.index("--homedir") + 1] for c, _ in fake.calls if c[0] == "gpgconf"}
        self.assertEqual(killed, {"a", "b"})


@unittest.skipUnless(shutil.which("gpg") and shutil.which("gpgconf"), "no hay GnuPG local")
class RealGpgTest(unittest.TestCase):
    def test_real_cycle(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            run_cycle(["gpg"], Path(tmp))


if __name__ == "__main__":
    unittest.main()
