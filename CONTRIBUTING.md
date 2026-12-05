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
