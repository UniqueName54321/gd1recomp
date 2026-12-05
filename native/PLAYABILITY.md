# Native playability checklist

This tracks functional milestones, not matching-function or byte percentages.
A diagnostic or isolated function test is not a playable build.

| Gate | Required evidence | N2 |
| --- | --- | --- |
| Reproducible Linux x86-64 executable | CMake configure, build, and tests from a clean checkout with documented dependencies | Reproducible N1 diagnostic and pinned Cocos 2.0.4 preview |
| Local original resources | Reject the incorrect fingerprint; read the pinned APK locally, decode an original texture, load atlas metadata, and locate the original track | Verified by diagnostics |
| Native display | Create a real window and GL context, render the verified texture and check framebuffer output | Original scenery, player icon and record sprites rendered with Cocos; offscreen framebuffer verified |
| Native source execution | Run selected reconstructed C++ through owned, typed host interfaces; do not execute the original ELF | Adds reconstructed player presentation, level settings and per-record object placement |
| Compatible Cocos engine | Build an upstream source candidate on the host; verify scene ownership, scheduler, sprite atlas and event routing against the native runtime | Scene graph, scheduler, action and texture verified with 2.0.4; exact 2.0.1 Linux backend still open |
| Built-in level data | Resolve and verify the original Stereo Madness object and settings records from a lawful local reference; decode in memory, never distribute the records | Exact 1,958 object records recovered from the verified APK |
| PlayLayer and gameplay | Construct the actual scene, instantiate player and level objects, use original-coordinate collision and gravity, and step play through the end portal | Static placement only; full PlayLayer, effects, live collision and end portal unported |
| Audio and synchronization | Decode and play the original local track and validate delay/seek, restarts and timing | Resource read only |
| Native input and recovery | Human keyboard/mouse input drives jumping and flight; demonstrate a death, retry and restart | Window close/Escape only |
| Stereo Madness completion | A human plays from native launch through the completion screen and records a repeatable clear, with no Android emulation, ADB, or original Android executable running | Not attempted |
| Alpha publication | Document supported host and build/run inputs, audit payload for proprietary material, confirm all above gates, and use the native pre-release convention | Not eligible |

For a first full playthrough, record the tested commit, Linux distribution
and GPU/driver, build and launch commands, the verification result for the
local APK, desktop input used, observed death and successful retry, and
completion screen. Do not include proprietary resources in repository
fixtures or downloadable artifacts. Window visibility, a scripted replay,
and a partial level each fall short of the release gate.
