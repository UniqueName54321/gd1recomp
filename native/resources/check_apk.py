#!/usr/bin/env python3
"""Optional local APK smoke; never writes extracted members."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe", type=Path)
    parser.add_argument("apk", type=Path)
    args = parser.parse_args()
    probe = args.probe.resolve()

    valid = subprocess.run([probe, args.apk.resolve()], capture_output=True, text=True)
    assert valid.returncode == 0, valid.stderr
    assert "135 assets, 15482427 decoded bytes (CRC-checked)" in valid.stdout, valid.stdout
    assert "1020x723" in valid.stdout and "106523 decoded bytes" in valid.stdout, valid.stdout
    print(valid.stdout, end="")

    with TemporaryDirectory(prefix="gd-apk-smoke-") as temp:
        modified = Path(temp) / "modified.apk"
        data = bytearray(args.apk.read_bytes())
        data[-1] ^= 1
        modified.write_bytes(data)
        changed = subprocess.run([probe, modified], capture_output=True, text=True)
        assert changed.returncode == 1 and "does not match" in changed.stderr, changed
        missing = subprocess.run([probe, modified.with_name("missing.apk")],
                                 capture_output=True, text=True)
        assert missing.returncode == 1 and "Could not open" in missing.stderr, missing
    print("Fingerprint rejection and missing-file handling passed")


if __name__ == "__main__":
    main()
