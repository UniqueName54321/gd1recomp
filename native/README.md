# Standalone native port

This is the starting point of the **`native-port`** track. It does not yet
contain a standalone executable. The [ADB launcher](../launcher/README.md)
is a separate way to run the original APK in an Android guest.

Keep portable runtime, rendering, audio, input and storage adapters here,
along with their build and tests. Keep the ARM matching slices under
`src/` attributable to verified work from `main`. Match reports show
progress on the ARM reference, never progress on the port.

The first release gate is a human-controlled **Stereo Madness completion**
on a supported host, from native launch through the completion screen,
including a death/retry check. No Android emulation, ADB, or execution of
the original Android binary qualifies. Record the tested revision, build
and launch steps, host, input and completion evidence. The first eligible
release will be `native-v0.1.0-alpha`, marked as a GitHub pre-release.

Any proprietary content needed for local testing must be supplied from a
lawful copy and kept outside version control. `native/local-assets/` is
ignored for optional local data. Never submit an APK, original levels,
music, textures, extracted executables, or raw dumps. Releases must not
redistribute those files either.

Read [the repository workflow](../CONTRIBUTING.md) before opening a port
PR or syncing a verified `main` revision. Matching-only fixes go to
`main` first; platform-specific compatibility code stays here.
