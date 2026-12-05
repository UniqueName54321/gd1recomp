#!/usr/bin/env sh
# Probe the exact source-only upstream tag. No dependencies are fetched.
set -eu

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 /path/to/cocos2d-2.0-rc2-x-2.0.1" >&2
    exit 2
fi
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
tree=$(CDPATH='' cd -- "$1" && pwd)
revision=bf92165f2060afc184de2ac8651ea438a04eb030
if [ "$(git -C "$tree" rev-parse HEAD)" != "$revision" ]; then
    echo "Expected the pinned upstream revision $revision." >&2
    exit 2
fi
if ! git -C "$tree" diff --quiet HEAD -- cocos2dx; then
    echo "Expected unmodified upstream sources." >&2
    exit 2
fi
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT HUP INT TERM

cx="$tree/cocos2dx"
echo "Attempting unmodified Cocos core compilation for Linux..."
if "${CXX:-c++}" -std=gnu++98 -fPIC -DLINUX -I"$cx" -I"$cx/include" \
    -I"$cx/platform" -I"$cx/cocoa" -I"$cx/kazmath/include" \
    -c "$cx/cocos2d.cpp" -o "$out/cocos2d-linux.o" >"$out/cocos.log" 2>&1; then
    echo "Unexpected Cocos compile success; inspect checkout/header provenance." >&2
    exit 1
fi
if ! grep -q 'CCPlatformDefine.h.*No such file or directory' "$out/cocos.log"; then
    cat "$out/cocos.log" >&2
    exit 1
fi
echo "Full engine blocked: this revision has no Linux CCPlatformDefine.h backend."

km="$cx/kazmath"
"${CC:-cc}" -std=gnu99 -I"$here/kazmath-compat" -I"$km/include" "$here/kazmath_smoke.c" \
    "$km/src/mat4.c" "$km/src/mat3.c" "$km/src/vec3.c" "$km/src/vec4.c" \
    "$km/src/aabb.c" "$km/src/plane.c" "$km/src/quaternion.c" "$km/src/utility.c" \
    -lm -o "$out/kazmath-smoke"
"$out/kazmath-smoke"
