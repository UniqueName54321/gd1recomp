# Pinned 1.0 object-frame and tokenizer slice

## The lookup is not a runtime dictionary

The pinned ARM implementation does not build or query an object-frame
dictionary for these conversions. At `0x1bb7c0` the forward mapping runs
`atoi` and branches through a 44-entry PIC switch table, with 40 recognized
numeric IDs. Entries 0, 14, 37, 38 and values outside the table take the
default, returning the **original input pointer**, not a fabricated frame.
This also allows textual frame names to pass through when `atoi` produces 0.
The reverse mapping at `0x1ba584` is a chain of case-sensitive string
comparisons followed by an autoreleased Cocos string formatted with `"%i"`;
unknown frame names likewise return the original pointer. No initialization
or mutable storage is necessary. The per-record key/value dictionary is
a separate operation in `GameObject::stringSetupToDict`.

`src/frames_abi.h` contains the frame names, exact IDs and original literal
locations. In particular, 9 maps to `pit_01_001.png` and 39 to
`spike_02_001.png`. The dispatch table reports those IDs even though their
case blocks are not in numeric order. The full function spans (464 and
4,668 bytes) match, and the compiler-generated 176-byte table at
`0x4a1ab0` and the original literal locations are tested separately.
Only the two exported function spans count toward the tracked dynamic
inventory; table and literal bytes are not executable.

## Scene and object splitting

| Meaning | Original Thumb entry | Full bytes | Status |
|---|---:|---:|---|
| Semicolon scene-record splitter | `0x192af0` | 344 | exact |
| Comma object-field splitter | `0x1b71cc` | 344 | exact |
| Scene string equality | `0x192d00` | 36 | exact |
| Object string equality | `0x1b73dc` | 36 | exact |

The splitters accept `const char* input, const char* separator` and return
an autoreleased `CCArray*` of Cocos strings. They match identical source with
distinct PC-relative empty-string locations. They split the remainder at the
first delimiter, append a token, and advance by **one byte** rather than the
length of the delimiter. Leading and repeated delimiters emit empty tokens,
but a trailing delimiter emits no additional final empty token. Empty input
emits no tokens. At their actual call sites the delimiters are one-byte
strings. The equality helpers call old libstdc++ `std::string::compare`.
These four internal ARM symbols are stripped; their explicitly pinned spans
are checked separately and do not enter the exported progress denominator.

Run `python3 tools/check_frames.py "$APK" build/frames/frames.elf` for 118
differential cases (all forward and reverse frame mappings, boundary and
unknown-input identity, token splitting, and equality). Cocos array/string
calls, libc `atoi`, and legacy libstdc++ string operations are mocked, but the
original and rebuilt lookup and tokenizer instructions execute in ARM
Unicorn. The fixture is not a production engine implementation.
