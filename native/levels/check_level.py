#!/usr/bin/env python3
"""Verify data-only recovery with a lawful, locally supplied APK."""
import argparse
from pathlib import Path
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe", type=Path)
    parser.add_argument("apk", type=Path)
    args = parser.parse_args()
    probe = args.probe.resolve()
    result = subprocess.run([probe, args.apk.resolve()], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert result.stdout == "Stereo Madness: 35007 setup bytes, 1958 object records, 1 settings record\n"
    print(result.stdout, end="")
    with tempfile.TemporaryDirectory() as tmp:
        changed = Path(tmp) / "rejected.apk"
        contents = bytearray(args.apk.read_bytes())
        contents[-1] ^= 1
        changed.write_bytes(contents)
        result = subprocess.run([probe, changed], capture_output=True, text=True)
        assert result.returncode == 1 and "does not match" in result.stderr and not result.stdout, result
    print("Level recovery accepted the pinned APK and rejected a modified one")


if __name__ == "__main__":
    main()
