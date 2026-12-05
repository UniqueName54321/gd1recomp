#!/usr/bin/env bash
# Verify the current gd1recomp matching baseline without using an existing build/.
set -euo pipefail

usage() {
    cat <<'USAGE'
Usage: tools/verify_release.sh APK --toolchain NDK_GCC_DIR [matcher options]

Requires Python 3, Unicorn, GNU ARM binutils, and GCC 4.4.3 from Android NDK r8.
The caller supplies the hash-pinned APK. Relative argument paths are resolved
from the caller's working directory. The script creates and removes its own
build directory, so do not pass --out.

Matcher options (passed through unchanged):
  --assembler PATH --linker PATH
  --qemu-i386 PATH [--i386-loader PATH --i386-libdir PATH]
USAGE
}

if [[ ${1:-} == --help || ${1:-} == -h ]]; then usage; exit 0; fi
if (( $# < 2 )); then usage >&2; exit 2; fi
apk=$1
shift
for arg in "$@"; do
    if [[ $arg == --out || $arg == --out=* ]]; then
        printf 'verify_release.sh controls the build directory; omit --out.\n' >&2
        exit 2
    fi
done

tools=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
root=$(dirname -- "$tools")
tmp=$(mktemp -d "${TMPDIR:-/tmp}/gd1recomp-verify.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
build="$tmp/build"
export PYTHONDONTWRITEBYTECODE=1
export LC_ALL=C

if ! python3 -c 'import unicorn' >/dev/null 2>&1; then
    printf 'The ARM tests need Python Unicorn. Install it in your current Python environment.\n' >&2
    exit 1
fi

python3 "$tools/match.py" "$apk" "$@" --out "$build"
diff -u -- "$root/evidence/arm-byte-matches.tsv" "$build/matches.tsv"
diff -u -- "$root/evidence/frames-private-matches.tsv" "$build/frames/private-matches.tsv"
diff -u -- "$root/evidence/init-private-matches.tsv" "$build/init-private-matches.tsv"
diff -u -- "$root/evidence/completion-private-matches.tsv" "$build/completion-private-matches.tsv"

# Pin suite summaries as well as their exit codes, so a skipped suite or a
# removed case cannot pass solely by returning success.
run_suite() {
    local summary=$1
    shift
    python3 "$@" 2>&1 | tee "$tmp/suite.log"
    if ! grep -Fxq -- "$summary" "$tmp/suite.log"; then
        printf 'Missing expected test summary: %s\n' "$summary" >&2
        exit 1
    fi
}

run_suite 'PASS: 27 original-vs-rebuilt ARM cases' \
    "$tools/check_motion.py" "$apk" "$build/gameplay.elf"
run_suite 'PASS: 32 original-vs-rebuilt ARM collision cases' \
    "$tools/check_collisions.py" "$apk" "$build/gameplay.elf"
run_suite 'PASS: 19 original-vs-rebuilt ARM level-entry cases' \
    "$tools/check_level.py" "$apk" "$build/level/gameplay.elf"
run_suite 'PASS: 11 original-vs-rebuilt ARM scene-loading cases' \
    "$tools/check_scene.py" "$apk" "$build/scene/gameplay.elf" \
    "$build/frames/frames.elf" "$build/gameplay.elf" "$build/level/gameplay.elf"
run_suite 'PASS 118 frame/tokenizer/equality ARM differential cases' \
    "$tools/check_frames.py" "$apk" "$build/frames/frames.elf"
run_suite 'PASS 5 ARM init differential cases' \
    "$tools/check_init.py" "$apk" "$build/play_init/gameplay.elf" \
    --scene-fixture "$build/init_entry/gameplay.elf" \
    --create-fixture "$build/level/gameplay.elf" \
    --start-fixture "$build/gameplay.elf"
run_suite 'PASS 10 original-vs-rebuilt ARM cases (Cocos doubles)' \
    "$tools/check_init_helpers.py" "$apk" "$build/init_helpers/gameplay.elf"
run_suite '28 ARM audio lookup and allocator-lifetime cases passed.' \
    "$tools/check_init_audio.py" "$apk" "$build/init_audio/gameplay.elf"

run_suite 'PASS: 7 original-vs-rebuilt player startup cases' \
    "$tools/check_player_init.py" "$apk" "$build/player_init/gameplay.elf"
run_suite 'PASS 14 ARM lifecycle differential and 0 oracle-only cases' \
    "$tools/check_lifecycle.py" "$apk" \
    --fixture "$build/play_reset/gameplay.elf" --fixture "$build/lifecycle_owners/gameplay.elf" \
    --fixture "$build/player_death/gameplay.elf" --fixture "$build/level/gameplay.elf" \
    --fixture "$build/play_init/gameplay.elf" --fixture "$build/gameplay.elf"
run_suite 'PASS 9 ARM constructor/destructor ownership differential cases' \
    "$tools/check_lifecycle_owners.py" "$apk" "$build/lifecycle_owners/gameplay.elf"

run_suite 'PASS 7 ARM gravity sweep and camera-shake differential cases' \
    "$tools/check_visual_effects.py" "$apk" "$build/visual_camera_effects/gameplay.elf"

run_suite 'PASS 14 ship transition differential cases (controlled Cocos/math collaborators)' \
    "$tools/check_ship_visual.py" "$apk" "$build/ship_visual/gameplay.elf"
run_suite 'PASS: 9 original-vs-rebuilt visual object state cases' \
    "$tools/check_visual_objects.py" "$apk" "$build/visual_objects/gameplay.elf"

run_suite 'PASS 20 ARM visual differential and 0 oracle-only cases' \
    "$tools/check_visual.py" "$apk" --fixture "$build/camera/gameplay.elf" \
    --fixture "$build/visual_objects/gameplay.elf" --fixture "$build/visual_camera_effects/gameplay.elf" \
    --fixture "$build/gameplay.elf"

run_suite 'PASS 6 ARM completion differential and 0 oracle-only cases' \
    "$tools/check_completion.py" "$apk" --fixture "$build/complete_flow/gameplay.elf" \
    --fixture "$build/end_portal/gameplay.elf"
run_suite 'PASS: 14 original-vs-rebuilt end portal cases' \
    "$tools/check_end_portal.py" "$apk" "$build/end_portal/gameplay.elf" \
    --lifetime "$build/end_portal_lifetime/gameplay.elf"
run_suite 'PASS 15 completion-screen differential cases (controlled Cocos/random collaborators)' \
    "$tools/check_end_level_ui.py" "$apk" "$build/end_level_ui/gameplay.elf"
run_suite 'PASS 27 ARM percentage, statistics and persistence differential cases' \
    "$tools/check_completion_stats.py" "$apk" "$build/completion_stats/gameplay.elf"
run_suite 'PASS 3 ARM level archive differential cases' \
    "$tools/check_level_archive.py" "$apk" "$build/level_archive/gameplay.elf"

run_suite 'PASS: 21 original-vs-rebuilt checkpoint capture and ownership cases' \
    "$tools/check_checkpoint.py" "$apk" "$build/checkpoint/gameplay.elf"
run_suite 'PASS 8 ARM practice differential and 0 oracle-only cases' \
    "$tools/check_practice.py" "$apk" --fixture "$build/gameplay.elf" \
    --fixture "$build/play_reset/gameplay.elf" --fixture "$build/player_death/gameplay.elf" \
    --fixture "$build/play_init/gameplay.elf" --fixture "$build/complete_flow/gameplay.elf" \
    --fixture "$build/practice_restore/gameplay.elf" --fixture "$build/checkpoint/gameplay.elf" \
    --fixture "$build/practice_state/gameplay.elf"
run_suite 'PASS 8 ARM practice policy and tick differential cases' \
    "$tools/check_practice_state.py" "$apk" "$build/practice_state/gameplay.elf" "$build/gameplay.elf"
run_suite 'PASS 13 ARM practice HUD and pause/resume differential cases' \
    "$tools/check_practice_hud.py" "$apk" "$build/practice_hud/gameplay.elf" "$build/practice_pause/gameplay.elf"
run_suite 'PASS 7 ARM practice object state differential cases' \
    "$tools/check_practice_objects.py" "$apk" "$build/practice_objects/gameplay.elf" \
    "$build/visual_objects/gameplay.elf" "$build/accessors.o"

run_suite 'PASS 6 ARM practice pause overlay control differential cases' \
    "$tools/check_practice_ui.py" "$apk" "$build/practice_ui/gameplay.elf"

run_suite '6 ARM object-init differentials passed' \
    "$tools/check_object_init.py" "$apk" "$build/object_init/gameplay.elf" "$build/level/gameplay.elf"
run_suite '134 ARM object-setup differential cases passed' \
    "$tools/check_object_setup.py" "$apk" "$build/object_setup/gameplay.elf"
run_suite 'PASS 31 ARM object transform, collision modifier and glow differential cases' \
    "$tools/check_object_transform.py" "$apk" "$build/object_transform/gameplay.elf"
run_suite '14 ARM ring presentation cases passed' \
    "$tools/check_object_special.py" "$apk" "$build/object_special/gameplay.elf" \
    --reset-fixture "$build/practice_objects/gameplay.elf"
run_suite '7 ARM circle-wave cases passed' \
    "$tools/check_object_special_wave.py" "$apk" "$build/object_special_wave/gameplay.elf"
run_suite 'PASS 19 ARM object-flow differential and 0 oracle-only cases' \
    "$tools/check_object_flow.py" "$apk" --fixture "$build/level/gameplay.elf" \
    --fixture "$build/frames/frames.elf" --fixture "$build/gameplay.elf" \
    --fixture "$build/practice_objects/gameplay.elf" --fixture "$build/object_transform/gameplay.elf" \
    --fixture "$build/object_setup/gameplay.elf" --fixture "$build/object_init/gameplay.elf" \
    --fixture "$build/object_special/gameplay.elf"

python3 "$tools/check_init_trace.py" "$apk"
python3 -m unittest discover -s "$tools" -p test_progress.py 2>&1 | tee "$tmp/tracker.log"
grep -Eq '^Ran 9 tests? in ' "$tmp/tracker.log"
grep -Fxq 'OK' "$tmp/tracker.log"
python3 "$tools/progress.py" "$apk" --matches "$build/matches.tsv" --check "$root/PROGRESS.md"
python3 "$tools/progress.py" "$apk" --matches "$build/matches.tsv" --json > "$tmp/progress.json"
diff -u -- "$root/evidence/progress.json" "$tmp/progress.json"

printf '\nRelease verified: matching rosters, 669 ARM differential cases (458 baseline + 211 object construction), 9 tracker tests, static init trace, and both progress snapshots.\n'
