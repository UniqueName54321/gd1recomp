# Contributing to gd1recomp

## Provenance and excluded material

Use your own lawful copy of the hash-pinned retail APK as a local reference.
Submit hand-authored C++, tools, documentation, or test fixtures whose source
and permissions you can explain. Do not use or submit leaked proprietary
source, internal SDKs, or code obtained under confidentiality, even if
rewritten or pasted as evidence. Disclose any third-party material and its
license before submitting it. If the provenance is unclear, stop and ask
in an issue without including the material itself.

Never attach APKs, audio, levels, artwork, extracted libraries, compiled
fixtures, disassembly dumps, raw Ghidra exports, credentials, or private
details to a commit, release, issue, or pull request. Keep local analyses
outside Git. Use symbol names and addresses, concise behavioral findings,
and synthetic tests to document reference behavior. Use a GitHub
no-reply commit address if you do not want to publish your email.

## Choose a target branch

- Open matching and verifier changes against **`main`**. Its `v0.x.0`
  releases follow verified coverage milestones. The next one, `v0.3.0`,
  requires at least 30% verified RobTop-attributed executable symbol bytes
  and a passing clean-checkout matching gate.
- Open standalone port changes against **`native-port`**. Put native code,
  adapters, build files, and native tests under `native/`; do not use
  the matching source tree for portable approximations. Submit evidence
  of what actually builds or plays. Do not put native work in the matching
  manifests or coverage totals.

Sync verified matching improvements in the direction `main` → `native-port`
only. At a verified matching milestone, open a sync PR against
`native-port` from a branch based on it. Merge the verified `main` commit,
record its SHA in the PR, and run the matching gate and the native tests
available on that branch. Do not use a native-to-main merge, even to
bring back a small matching change; submit that change separately to
`main` with its original ARM matching evidence.

Native release tags are `native-v0.x.0-alpha`. Mark experimental GitHub
releases as **pre-releases**. Before `native-v0.1.0-alpha`, record a
human-controlled Stereo Madness completion with a standalone native build,
without Android emulation, the ADB launcher or an Android game binary.
A menu, demo, bot replay or partial level does not satisfy the gate. Include
the build/run commands and supported host, and verify that the release
does not package game data. Version future native releases by functional
playability; the matching percentage is not a port metric.

Do not move `v0.1.0` or `v0.2.0`, or create a new tag before its gate passes.
The excluded-material policy above applies to both tracks and their releases.

## Matching changes

1. Start from the pinned build described in the README. Identify the exact
   symbol, extent, ARM/Thumb mode, ABI and dependencies.
2. Explain what is inferred versus observed. Use source-level fixes and
   normal relocations only. Never copy machine instructions, patch the
   compiler's output, or mask differences.
3. Keep verification doubles separate from production code. Add differential
   cases for branches, ownership, failure or boundaries relevant to the
   change.
4. Regenerate the reports as documented in [AGENTS.md](AGENTS.md). Report
   regressions and the exact delta by function and executable-span bytes.
   Do not change attribution just to raise coverage.
5. Include the compiler profile and exact test commands in the PR; list
   what could not be tested. Run the release checker on a clean checkout.
   When adding cases or matches, also update its expected counts and the
   verdict snapshots; do not reduce or skip existing coverage.

Submit only contributions you are authorized to make available under
the repository's [license](LICENSE) and [license scope](NOTICE.md).
