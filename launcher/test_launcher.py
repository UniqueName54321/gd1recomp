import contextlib
import hashlib
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import gd10_launcher as app


class LaunchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.apk = Path(tmp.name)/"folder with spaces.apk"
        self.apk.write_bytes(b"test-fixture")
        self.profile = app.Profile(hashlib.sha256(b"test-fixture").hexdigest(),
                                   "com.example.game", "com.example.game.Main",
                                   frozenset({"armeabi-v7a"}))
        self.serial = "emulator-5554"
        self.remote = "/data/app/com.example.game/base.apk"
        self.calls = []
        self.present = True
        self.apks = [self.remote]
        self.apk_bytes = b"test-fixture"
        self.status = "device"
        self.abi = "arm64-v8a,armeabi-v7a"
        self.old_abi = "armeabi-v7a"
        self.pull_fails = False
        self.start = "Starting: Intent\nStatus: ok\nComplete"
        patcher = patch.object(app.subprocess, "run", side_effect=self.fake_adb)
        patcher.start()
        self.addCleanup(patcher.stop)

    def fake_adb(self, cmd, **kwargs):
        self.assertEqual(cmd[0], "/sdk/adb")
        self.assertTrue(kwargs["capture_output"])
        self.assertTrue(kwargs["timeout"] > 0)
        self.assertNotIn("shell", kwargs)
        self.calls.append(cmd[1:])
        if cmd[1] == "devices":
            return subprocess.CompletedProcess(cmd, 0,
                f"List of devices attached\n{self.serial}\t{self.status} product:fake\n", "")
        self.assertEqual(cmd[1:3], ["-s", self.serial])
        cli = cmd[3:]
        if cli[:2] == ["shell", "getprop"]:
            content = {"ro.product.cpu.abilist": self.abi,
                       "ro.product.cpu.abi": self.old_abi,
                       "ro.product.cpu.abi2": ""}
            return subprocess.CompletedProcess(cmd, 0, content[cli[2]]+"\n", "")
        if cli == ["shell", "pm", "list", "packages", "-u", self.profile.package]:
            return subprocess.CompletedProcess(cmd, 0,
                "package:"+self.profile.package+("\n" if self.present else ".lite\n"), "")
        if cli == ["shell", "pm", "path", self.profile.package]:
            return subprocess.CompletedProcess(cmd, 0, "\n".join("package:"+i for i in self.apks), "")
        if cli[0] == "pull":
            self.assertEqual(cli[1], self.remote)
            if self.pull_fails:
                return subprocess.CompletedProcess(cmd, 1, "", "permission denied")
            Path(cli[2]).write_bytes(self.apk_bytes)
            return subprocess.CompletedProcess(cmd, 0, "1 file pulled", "")
        if cli[0] == "install":
            # Reject any replace/downgrade/bypass options.
            self.assertEqual(cli, ["install", str(self.apk.resolve())])
            self.present = True
            return subprocess.CompletedProcess(cmd, 0, "Success\n", "")
        if cli == ["shell", "am", "start", "-W", "-a", "android.intent.action.MAIN",
                   "-c", "android.intent.category.LAUNCHER", "-n", self.profile.component]:
            return subprocess.CompletedProcess(cmd, 0, self.start, "")
        self.fail(f"Unexpected adb command {cmd}")

    def run_app(self, install=False):
        return app.launch(self.apk, self.profile, "/sdk/adb", self.serial, install)

    def invoked(self, cmd):
        return any(row[2:][:len(cmd)] == cmd for row in self.calls if row[0] == "-s")

    def test_exact_already_installed_apk(self):
        self.assertIn("Status: ok", self.run_app())
        self.assertFalse(self.invoked(["install"]))

    def test_wrong_local_apk_fails_before_adb(self):
        self.apk.write_bytes(b"different")
        with self.assertRaisesRegex(app.LauncherError, "not the reference"):
            self.run_app(install=True)
        self.assertEqual(self.calls, [])

    def test_not_installed_requires_flag(self):
        self.present = False
        with self.assertRaisesRegex(app.LauncherError, "re-run with --install"):
            self.run_app()
        self.assertFalse(self.invoked(["install"]))

    def test_explicit_install(self):
        self.present = False
        self.assertIn("Status: ok", self.run_app(install=True))
        self.assertTrue(self.invoked(["install"]))

    def test_existing_different_apk_never_replaced(self):
        self.apk_bytes = b"newer-build"
        with self.assertRaisesRegex(app.LauncherError, "different build"):
            self.run_app(install=True)
        self.assertFalse(self.invoked(["install"]))
        self.assertFalse(self.invoked(["shell", "am"]))

    def test_split_rejected(self):
        self.apks.append("/data/app/com.example.game/split_config.apk")
        with self.assertRaisesRegex(app.LauncherError, "Expected one"):
            self.run_app(install=True)
        self.assertFalse(self.invoked(["pull"]))

    def test_pull_failure_fails_closed(self):
        self.pull_fails = True
        with self.assertRaisesRegex(app.LauncherError, "could not read back"):
            self.run_app(install=True)
        self.assertFalse(self.invoked(["install"]))
        self.assertFalse(self.invoked(["shell", "am"]))

    def test_arm64_only_guest_rejected(self):
        self.abi = "arm64-v8a"
        with self.assertRaisesRegex(app.LauncherError, "matching Android app ABI"):
            self.run_app(install=True)
        self.assertFalse(self.invoked(["install"]))

    def test_old_guest_property_fallback(self):
        self.abi = ""
        self.assertIn("Status: ok", self.run_app())
        self.assertTrue(self.invoked(["shell", "getprop", "ro.product.cpu.abi"]))

    def test_unauthorized_serial_rejected(self):
        self.status = "unauthorized"
        with self.assertRaisesRegex(app.LauncherError, "unauthorized"):
            self.run_app(install=True)
        self.assertEqual(self.calls, [["devices", "-l"]])

    def test_activity_error_even_if_adb_exits_zero(self):
        self.start = "Error type 3\nActivity class does not exist."
        with self.assertRaisesRegex(app.LauncherError, "did not confirm"):
            self.run_app()

    def test_verify_cli_does_not_need_adb(self):
        with patch.object(app, "read_profile", return_value=self.profile):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(app.main(["verify", str(self.apk)]), 0)
        self.assertIn(self.profile.sha256, out.getvalue())
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
