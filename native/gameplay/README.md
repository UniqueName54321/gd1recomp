# Portable compilation of selected matching source

This is an isolated N1 library, `gd10_native_gameplay`. CMake invokes
[`select_sources.py`](select_sources.py) to select unchanged blocks from
`src/`: tempo and track filename dispatch, frame mapping and string
tokenizers, record-to-field conversion and ball frame selection, section
indexing, a falling predicate, and rectangle predicates. The selector
requires unique anchors, and the generated include preserves the original
source filenames and line ranges for compiler diagnostics. The build does
not link the Android ELF, copy ARM instructions, or duplicate implementations
in the native source tree.

The [host interfaces](include/gd10/native_gameplay.hpp) use C++ strings,
string views, containers, explicit point and rectangle values, and double
precision for original gravity and Y velocity. A local object scope owns
small adapters for the legacy array, string and dictionary calls. These
aren't Cocos objects and don't claim compatibility with Cocos vtables,
callback layouts or the ARM class definitions. The public API copies out
data before the scope expires. It fails explicitly on malformed object
record pairs and inputs that cannot be represented at the original C
string/index boundary, rather than promising original undefined behavior.

`native_gameplay` in CTest exercises normal and fallback frame lookup,
track and tempo lookups, delimiters and duplicate keys, clamping, signed
section boundaries, the double-precision falling predicate, and contact
at rectangle edges. These are independent native checks, not additions
to the matching coverage numerator. Full object initialization,
`PlayLayer::init`, action scheduling, player integration, and the engine
scene graph are not linked into this native library.
