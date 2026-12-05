#!/usr/bin/env python3
"""Verify and launch the reference APK on a selected Android guest via ADB."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass


class LauncherError(Exception):
    """An actionable problem with the APK, SDK, or Android guest."""


PROFILE_FILE = Path(__file__).with_name("profile.json")


@dataclass(frozen=True)
class Profile:
    sha256: str
    package: str
    activity: str
    abis: frozenset[str]

    @property
    def component(self) -> str:
        return f"{self.package}/{self.activity}"


def read_profile(path: Path = PROFILE_FILE) -> Profile:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        profile = Profile(data["sha256"], data["package"], data["activity"],
                          frozenset(data["abis"]))
        if not re.fullmatch(r"[0-9a-f]{64}", profile.sha256):
            raise ValueError("invalid APK digest")
        qname = r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)+"
        if not re.fullmatch(qname, profile.package, flags=re.ASCII):
            raise ValueError("invalid package name")
        if not re.fullmatch(qname, profile.activity, flags=re.ASCII):
            raise ValueError("invalid activity class")
        if not profile.abis or not profile.abis <= {"armeabi", "armeabi-v7a", "arm64-v8a", "x86", "x86_64", "mips"}:
            raise ValueError("invalid APK ABI list")
        return profile
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise LauncherError(f"Cannot read the reference APK profile: {exc}") from exc


def digest(path: Path) -> str:
    with path.open("rb") as source:
        sha = hashlib.sha256()
        for block in iter(lambda: source.read(1024 * 1024), b""):
            sha.update(block)
        return sha.hexdigest()


def verify_apk(path: Path, profile: Profile) -> Path:
    try:
        path = path.resolve(strict=True)
        if not path.is_file():
            raise OSError("not a regular file")
        actual = digest(path)
    except OSError as exc:
        raise LauncherError(f"Cannot read APK {path}: {exc}") from exc
    if actual != profile.sha256:
        raise LauncherError(
            f"This is not the reference APK. Expected SHA-256 {profile.sha256}, found {actual}."
        )
    return path


def find_adb(override: str | None) -> str:
    if override:
        p = Path(override).expanduser()
        if p.is_file():
            return str(p.resolve())
        resolved = shutil.which(override)
        if resolved:
            return resolved
        raise LauncherError(f"Cannot find adb at {override}.")
    for key in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        if (sdk := os.environ.get(key)):
            adb = Path(sdk)/"platform-tools"/("adb.exe" if os.name == "nt" else "adb")
            if adb.is_file():
                return str(adb.resolve())
    adb = shutil.which("adb")
    if not adb:
        raise LauncherError("ADB not found. Install Android SDK Platform-Tools and set ANDROID_HOME, add adb to PATH, or pass --adb.")
    return adb


def adb_run(adb: str, *args: str, serial: str | None = None, timeout: int = 30) -> str:
    cmd = [adb, *(("-s", serial) if serial else ()), *args]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise LauncherError(f"ADB command {args[0]} could not complete: {exc}") from exc
    combined = "\n".join(s.strip() for s in (res.stdout, res.stderr) if s.strip())
    if res.returncode:
        raise LauncherError(f"ADB command {args[0]} failed: {combined or f'exit status {res.returncode}'}")
    return combined


def devices(adb: str) -> dict[str, str]:
    lines = adb_run(adb, "devices", "-l").splitlines()
    result = {}
    after_header = False
    for line in lines:
        if line.strip() == "List of devices attached":
            after_header = True
            continue
        if not after_header or line.startswith("*"):
            continue
        words = line.split()
        if len(words) >= 2:
            result[words[0]] = words[1]
    return result


def prop(adb: str, serial: str, key: str) -> str:
    return adb_run(adb, "shell", "getprop", key, serial=serial).strip()


def verify_device(adb: str, serial: str, profile: Profile) -> None:
    if not re.fullmatch(r"[a-zA-Z0-9_.:\[\]-]+", serial) or serial.startswith("-"):
        raise LauncherError("Invalid adb device serial.")
    status = devices(adb).get(serial)
    if status != "device":
        raise LauncherError(f"Selected Android target {serial} is {status or 'not connected'}. Run the devices command to list targets.")
    abi_spec = prop(adb, serial, "ro.product.cpu.abilist")
    if not abi_spec:
        # Old Android guests predate abilist.
        abi_spec = prop(adb, serial, "ro.product.cpu.abi") + "," + prop(adb, serial, "ro.product.cpu.abi2")
    abis = set(abi_spec.split(",")) - {""}
    if not (abis & profile.abis):
        raise LauncherError(
            "Target does not advertise a matching Android app ABI. "
            f"APK: {', '.join(sorted(profile.abis))}; target: {', '.join(sorted(abis)) or 'unknown'}. "
            "Choose an Android guest with the required 32-bit ARM app support."
        )


def installed_paths(adb: str, serial: str, package: str) -> list[str]:
    # list packages uses a substring filter; require exact match before pm path.
    query = adb_run(adb, "shell", "pm", "list", "packages", "-u", package, serial=serial)
    if f"package:{package}" not in query.splitlines():
        return []
    raw = adb_run(adb, "shell", "pm", "path", package, serial=serial)
    paths = [line.removeprefix("package:") for line in raw.splitlines() if line.startswith("package:")]
    if not paths or any(not p.startswith("/") or not p.endswith(".apk") or "\x00" in p for p in paths):
        raise LauncherError("Could not confirm the installed APK path. Nothing was changed.")
    return paths


def verify_installed(adb: str, serial: str, paths: list[str], profile: Profile) -> None:
    if len(paths) != 1:
        raise LauncherError("Expected one installed APK for this package. Use a separate Android guest if it is split.")
    with tempfile.TemporaryDirectory(prefix="gd10-adb-") as directory:
        local = Path(directory)/"installed.apk"
        try:
            adb_run(adb, "pull", paths[0], str(local), serial=serial, timeout=90)
            installed = digest(local)
        except (LauncherError, OSError) as exc:
            raise LauncherError("ADB could not read back the installed APK to verify it. "
                                "The launcher will not guess, overwrite or downgrade it.") from exc
    if installed != profile.sha256:
        raise LauncherError("A different build of this package is installed. "
                            "The launcher will not modify it. Choose a separate Android guest.")


def launch(apk: Path, profile: Profile, adb: str, serial: str, install: bool) -> str:
    apk = verify_apk(apk, profile)
    verify_device(adb, serial, profile)
    paths = installed_paths(adb, serial, profile.package)
    if not paths:
        if not install:
            raise LauncherError("The reference APK is not installed. On an isolated guest, re-run with --install to install it.")
        try:
            # No -r (replacement), -d (downgrade), or target-SDK bypass flags.
            result = adb_run(adb, "install", str(apk), serial=serial, timeout=180)
        except LauncherError as exc:
            raise LauncherError(f"{exc}\nIf Android rejects this old app or its ABI, "
                                "use a compatible older isolated guest.") from exc
        if not re.search(r"(?m)^Success\s*$", result):
            raise LauncherError(f"ADB did not report a successful install: {result}")
        paths = installed_paths(adb, serial, profile.package)
    verify_installed(adb, serial, paths, profile)
    result = adb_run(adb, "shell", "am", "start", "-W",
                     "-a", "android.intent.action.MAIN",
                     "-c", "android.intent.category.LAUNCHER",
                     "-n", profile.component, serial=serial, timeout=60)
    if "Error" in result or "Exception" in result or not re.search(r"(?m)^Status: ok\s*$", result):
        raise LauncherError(f"Android did not confirm launching {profile.component}: {result}")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", metavar="PATH", help="path to Android SDK adb")
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("devices", help="list connected Android guests/devices")
    verify = subs.add_parser("verify", help="check the APK's SHA-256 without using ADB")
    verify.add_argument("apk", type=Path)
    run = subs.add_parser("run", help="launch the exact APK on a selected Android guest")
    run.add_argument("apk", type=Path)
    run.add_argument("--serial", required=True, help="exact target shown by the devices command")
    run.add_argument("--install", action="store_true", help="install only if the package is not present")
    args = parser.parse_args(argv)
    try:
        if args.command == "devices":
            found = devices(find_adb(args.adb))
            for serial, status in found.items():
                print(f"{serial}\t{status}")
            if not found:
                print("No Android targets. Start your guest or connect an authorized Android device.")
        else:
            profile = read_profile()
            if args.command == "verify":
                path = verify_apk(args.apk, profile)
                print(f"Verified {path.name}: {profile.sha256}")
            else:
                print(launch(args.apk, profile, find_adb(args.adb), args.serial, args.install))
                print("Android reported a successful activity start.")
    except LauncherError as exc:
        print(f"gd10-launcher: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
