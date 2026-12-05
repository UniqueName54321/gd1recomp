# gd1recomp: Geometry Dash 1.0 matching reconstruction

Read this file before changing the reconstruction. These instructions govern
this project only; follow the user's current milestone and preserve unrelated
work already in the checkout.

## Branches and release gates

- **`main`:** byte-exact matching only. Keep the original compiler profile,
  provenance, baselines, ownership rules, and verification gate. Releases
  use `v0.x.0` tags for major coverage milestones. Do not create `v0.3.0`
  until the machine-readable verifier report from a clean checkout shows
  at least 30% RobTop-attributed executable symbol byte coverage and the
  full gate passes. Use exact byte totals, not a rounded percentage:
  `10 * executable_bytes_exact >= 3 * executable_bytes_total` for the
  `game` domain. No native work contributes to either quantity.
- **`native-port`:** functional progress, not matching percentages.
  Keep portable runtime, compatibility code, and native tests in
  `native/`. Consume verified matching source without rewriting its
  isolated ABI slices for portability; put adaptations behind native
  interfaces. Preserve the meaning and scope of the matching verifier and
  `evidence/progress.json` on this branch as well.
- **Sync is one-way.** After a verified matching milestone, check whether
  `native-port` is behind. Merge a verified `main` commit into a sync
  branch based on `native-port`. Run the full matching gate and any
  existing native build and tests before updating `native-port`.
  Never merge the native branch back into `main`. If a native contributor
  identifies a matching improvement, submit a separate matching-only
  change and verify it on `main` first.
- **Native release gate:** tag experimental releases `native-v0.x.0-alpha`
  and mark them as GitHub pre-releases. For `native-v0.1.0-alpha`, verify
  a human-controlled, end-to-end Stereo Madness clear from a standalone
  build on a supported host, from launch through the completion screen,
  with no Android guest, emulation, ADB, or Android game binary running.
  Record the commit, host and commands, and test manual input, death and retry.
- Preserve `v0.1.0` and `v0.2.0`. Do not create a new release tag before its
  own gate passes. No proprietary data or raw dumps in either branch, tags,
  release artifacts, test fixtures, issues, or pull requests.

## Objective and boundaries

- Recover readable, typed C++ for the **pinned Android Geometry Dash 1.0 APK,
  version code 2**, targeting `lib/armeabi/libgame.so` (32-bit ARM/Thumb).
  `tools/elf32.py` enforces the reference APK SHA-256. A similar APK, a later
  version, or a desktop executable is not an interchangeable reference.
- Favor exact matching over adding breadth. Give an unresolved or
  behavior-checked implementation a separate status, with its known
  differences. Do not claim the whole native library, launcher, or game is
  rebuilt when only an isolated slice is verified.
- Do not distribute the original APK, native library, levels, game assets,
  SDK, or generated executables in milestone archives. The launcher uses the
  user's supplied APK in a compatible Android guest; it is not a native port.
- Do not copy original instruction bytes, emit original instruction sequences
  as inline assembly or raw data, hand-patch generated instructions, or mask
  differing bytes to earn an exact verdict. Keep comparison and analysis of
  the reference separate from generated code. Ordinary relocations resolving
  verified symbol addresses are allowed and must be documented.

## Working layout

| Path | Purpose |
| --- | --- |
| `src/` | Recovered C++ and explicit matcher rosters. Class declarations are partial ABI views, not interchangeable complete headers. |
| `tools/match.py`, `tools/place_gameplay.py` | GCC compilation, assembly/link, dependency references, original-address placement and full-span byte verification. |
| `tools/check_motion.py`, `tools/check_collisions.py`, `tools/check_level.py`, `tools/check_scene.py`, `tools/check_frames.py`, `tools/check_init*.py` | Original-vs-rebuilt ARM differential harnesses. Use the compiled fixture, not a host approximation. |
| `tools/progress.py`, `tools/test_progress.py` | Reproducible count/byte coverage, ownership rules and metric tests. |
| `reference/` | Hand-authored matching and ABI notes. Generate any optional decompiler output locally and keep it out of Git. |
| `evidence/` | Stable fingerprint, native symbol inventory, verification results and milestone write-ups. Keep prior reports identifiable when updating an aggregate snapshot. |
| `PROGRESS.md` | Generated summary; regenerate from a successful fresh matcher report. |
| `native/` (native branch only) | Standalone port, compatibility code and native tests; never a matching input or coverage source. |
| `build/`, `dist/` | Local verification products and source-only deliverable archives. Do not commit compiled fixtures or include them in ZIPs. |

Keep `src/level.cpp` and `src/level_abi.h` isolated from gameplay ABI views.
The level fixture is `build/level/gameplay.elf`; run
`python3 tools/check_level.py "$APK" build/level/gameplay.elf` after changes.
The scene and frame fixtures are separately linked as
`build/scene/gameplay.elf` and `build/frames/frames.elf`. The reconstructed
scene parser must remain byte-exact. See [the level-loading map](reference/LEVEL-LOADING.md)
and [init ABI notes](reference/PLAYLAYER-INIT.md) before editing scene startup.
The full initializer is exact in `build/play_init/gameplay.elf`; it must not
overlap the adjacent `startGame` symbol. Its ABI view is isolated from the
scene/level views. Keep loader data dependencies address-only where they
refer to original asset contents, such as audio effects charts. Do not
bundle those assets. Run the startup/ownership case with all three overlays
enabled (scene, create and start) so it exercises rebuilt callers as well
as rebuilt init. Lifecycle fixtures are linked separately from scenes.
Keep their constructor/destructor ABI views isolated, never link simulated
vtable slots into the reconstruction, and do not count local aliases or
copied vtable data as executable matches. Keep camera, visual object,
ship and effect fixtures isolated as well. Preserve ARM soft-float
operation order, getter evaluation order, CCPoint temporaries and
action callback adjustment in this path. The entry dispatch table is
checked separately in its original non-executable section.

Keep end-portal lifetime, completion flow, results UI, stats, and per-level
archive ABI views isolated. Preserve callback order and virtual receiver
adjustment. The result and achievement tables are checked as non-executable
data; the stripped portal point helper has its own exact roster. Keep
synthetic dictionary and Cocos collaborators in the test harnesses only.
See [the completion milestone](evidence/MILESTONE-12.md) and
[progress/stats notes](reference/PROGRESS-STATS.md) for scope and proof.

Checkpoint capture/lifetime, player and layer restore, automatic checkpoint
policy, pause, and HUD use separate ABI slices. Preserve the strict signed
distance, borrowed ship portal, float velocity narrowing and gravity call,
and the original mark/store/cleanup order. The matcher must compare all 334
Milestone 12 entries by identity and span. Keep object presentation
membership separate from trigger consumption. See
[the practice flow](reference/PRACTICE-FLOW.md).

The object construction pass keeps lifetime, numeric and frame setup,
transforms, ring, and circle-wave ABI shapes in separate bundles. Check
compiler-generated setup and glow tables independently; they are
non-executable and do not add coverage. Preserve the two setup paths,
sprite ownership order, hardcoded dimensions and original malformed-input
behavior. Treat unrelated engine calls as dependencies, not replacement
production code. See [the object flow](reference/OBJECT-FLOW.md).

## Matching workflow

1. Identify the exact mangled symbol, ELF address, mode, original byte count,
   call sites and neighboring boundaries. Thumb symbols use an odd address
   tag; clear that bit for file-span comparisons, preserve it for branch ABI.
2. Trace the original control flow and dependencies. Cross-check decompiler
   pseudocode against disassembly, calling convention and relevant caller
   behavior. Treat guessed class-field names and type interpretations as
   provisional; note their offsets and evidence near the implementation.
3. Implement the smallest coherent source slice. Match source-level constant
   types, signedness, evaluation order, base-pointer adjustment, scope,
   aggregate size/return ABI and object lifetimes before changing compiler
   options. Prefer a common already-verified dependency over a duplicate.
   Never link competing partial class layouts together as though they were
   standalone game implementations.
4. Keep function manifests explicit. `exact` requires every byte of the linked
   original symbol span to match, including in-span literal pools and resolved
   relocations. Compare externally placed jump/data tables separately, and
   do not count non-executable table bytes in the code tracker. Nonmatching
   translations should have a specific tested behavior claim or analysis note;
   missing and different expected-exact functions are release failures.
5. Keep the compiler profile pinned (Android NDK r8 GCC 4.4.3, existing Thumb/
   PIC flags). Introduce a per-function profile only with reproducible code
   generation evidence and a regression check. The existing alternate
   stack-layout profile is for verification fixtures only. The XScale tune
   for the initializer, scenery helpers, `flipGravity` and settings decoder
   preserves `-march=armv5te`; use it only where confirmed by match results.
   Importing complete compiled sections, including assembler-local labels,
   is not permission to alter instructions or call sequences.
6. Use placed NOBITS dependency labels/linker fixtures only to resolve
   reference addresses. Fixtures are not a complete or standalone engine.
   A mock in an ARM differential test is not a reconstructed production
   subsystem. Note which imports, vtable slots, or side effects are mocked.

## Build and regression gate

Run from the project root on a Linux host with Python, GNU ARM binutils,
the specified GCC from NDK r8, and Python Unicorn for differential tests.
Set the following environment variables for your own toolchain and APK
locations; do not add machine-specific paths to tracked files.

```sh
APK="/path/to/pinned/Geometry Dash 1.0.apk"
TC="/path/to/android-ndk-r8/toolchains/arm-linux-androideabi-4.4.3/prebuilt/linux-x86"

python3 tools/inspect_apk.py "$APK"
python3 tools/match.py "$APK" --toolchain "$TC"
python3 tools/check_motion.py "$APK" build/gameplay.elf
python3 tools/check_collisions.py "$APK" build/gameplay.elf
python3 tools/check_level.py "$APK" build/level/gameplay.elf
python3 tools/check_scene.py "$APK" build/scene/gameplay.elf build/frames/frames.elf build/gameplay.elf build/level/gameplay.elf
python3 tools/check_frames.py "$APK" build/frames/frames.elf
python3 tools/check_init_trace.py "$APK"
python3 tools/check_init.py "$APK" build/play_init/gameplay.elf \
  --scene-fixture build/init_entry/gameplay.elf \
  --create-fixture build/level/gameplay.elf --start-fixture build/gameplay.elf
python3 tools/check_init_helpers.py "$APK" build/init_helpers/gameplay.elf
python3 tools/check_init_audio.py "$APK" build/init_audio/gameplay.elf
python3 -m unittest discover -s tools -p 'test_progress.py'
python3 tools/progress.py "$APK" --matches build/matches.tsv --write PROGRESS.md
python3 tools/progress.py "$APK" --matches build/matches.tsv --json > evidence/progress.json
python3 tools/progress.py "$APK" --matches build/matches.tsv --check PROGRESS.md
```

If the host cannot run the 32-bit Linux compiler directly, pass
`--qemu-i386`, `--i386-loader`, and `--i386-libdir` to the matcher.
`--assembler` and `--linker` allow explicit GNU ARM binutils paths. See the
README for the toolchain fingerprint and additional options. Supplying
`--out` keeps independent experiments out of the default `build/` directory;
use that same fixture path for the differential harnesses.

Do not promote an exact match merely because a positive control passes.
Regression checks must preserve all existing exact verdicts (Milestone 5
baseline: 229; Milestone 6: 238; Milestone 7: 246; v0.1.0: 259; Milestone 10: 278; Milestone 11: 291; Milestone 12: 334; Milestone 13 / v0.2.0: 403; Milestone 14: 437).
Rerun the 250 v0.1.0 ARM differential cases: 78 original motion/collision/level
cases, 11 scene cases, 118 frame/tokenizer/equality cases, 5 full init
cases, 10 scenery helper cases, and 28 audio lookup cases. Also rerun
the 30 Milestone 10 player initialization, death/reset and ownership cases,
plus the 50 Milestone 11 ARM cases: 20 camera/visibility/physics, 14 ship,
9 object state and 7 gravity-overlay and shake cases (330 total).
Milestone 12 adds 65 cases: 6 finish-flow, 14 portal, 15 results,
27 percentage and statistics, and 3 level-archive cases (395 total).
Milestone 13 adds 63 cases (458 total), distributed across checkpoint
capture/ownership, integrated practice flow, automatic policy and timer,
HUD and pause/resume, object state, and pause overlay controls. Milestone 14 adds 211 initialization,
setup, transform, ring/effect, and object-flow cases (669 total).
The harnesses compare independently compiled linked fixture
overlays. Do not present cases run only on the original APK as
differential successes. Run the
nine tracker tests and static init verifier. Keep tests focused on observed
1.0 behavior, including failure paths, lifetime and ownership, and the
actual order of side effects. Identify what is only traced, original code
used as an oracle, or mocked. Rerun from a clean archive extraction before
publishing when practical. Track all eight verified stripped helpers
separately from dynamic-symbol counts, and exclude jump-table bytes from
executable totals.

## Ownership and coverage

- Keep RobTop game/application functions separate from recognized Cocos2d-x,
  audio, XML/image/network libraries and toolchain/runtime code.
- Only add ownership rules backed by identifiable ABI names from the pinned
  ELF; keep ambiguous/shared support code or conflicting entries unattributed.
  A namespace in an argument type is not ownership evidence, and a nearby
  address alone does not prove provenance.
- Use unique normalized function entries and the union of file-backed
  executable symbol spans. Aliases and overlapped addresses are not additional
  bytes. State the dynamic-symbol denominator, stripped/local blind spots,
  and the inclusion of in-symbol literal pools. Keep jump tables in
  non-executable sections out of executable-byte totals.
- The current baseline is 81,550 / 352,222 RobTop-attributed executable
  symbol span bytes (23.15%), up from 74,936 in v0.2.0 (Milestone 13),
  69,332 in M12, 54,936 in M11, 46,292 in M10 and 38,216 at v0.1.0. A generic matched symbol
  such as `xComp` can remain unattributed. Do not change ownership or the
  denominator just to reach a coverage goal.
- Distinguish original behavior observations, tracked translations and exact
  matches in the milestone report. Record totals, deltas, tests, blockers,
  and the next smallest useful source-matching target.

## Collaboration and handoff

Keep edits scoped to the assigned slice. Do not revert overlapping work or
reuse the common build directory for simultaneous experiments. Store
temporary disassembly, local packages, and debug objects outside tracked
deliverables. Include `AGENTS.md`, the regenerated `PROGRESS.md`, source,
tools, tests and evidence in the source-only archive, and retain the prior
milestone separately so progress can be checked across releases.

## Public release boundaries

See [CONTRIBUTING.md](CONTRIBUTING.md) for the no-leaked-source and
provenance policy. Do not commit raw disassembly, Ghidra outputs,
compiled artifacts, executable versions of fixtures, or the contents
of a local APK. The public tree omits bulk binary-derived export files.
Keep release coverage mechanically tied to verified code and unchanged
ownership rules. `./tools/verify_release.sh` exercises the complete
current regression gate from an isolated build directory. The two
publications stay available under the immutable `v0.1.0` and `v0.2.0` tags.
