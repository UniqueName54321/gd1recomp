# Generate optional local analysis

Analysis is optional; compiling and verifying the release does not require
Ghidra or Java. If you choose to inspect the pinned executable, use your own
lawfully obtained APK. Keep all output local and out of Git.

```sh
mkdir -p local-analysis
python3 tools/inspect_apk.py "$APK" \
  --symbols local-analysis/native-symbols.tsv \
  --extract-elf local-analysis/libgame.so

mkdir -p local-analysis/projects
/path/to/ghidra/support/analyzeHeadless "$PWD/local-analysis/projects" GD10 \
  -import "$PWD/local-analysis/libgame.so" -scriptPath "$PWD/tools" \
  -postScript ExportGD.java "$PWD/local-analysis/exported-pseudocode" \
  -analysisTimeoutPerFile 350 -deleteProject
```

The optional exporter was used with Ghidra 12.2 and JDK 25. It emits an
index and split pseudocode files; its default filter targets the game-code
slice. An optional second argument `all` removes that filter. Check
Ghidra's actual image base before translating addresses to ELF virtual
addresses. Neither a decompiler listing nor a renamed symbol is a source
match. Do not commit the output.
