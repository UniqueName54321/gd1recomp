"""Remove unused GCC ABI scaffolding from the lifecycle placement fixture."""
import re

# Not exported from the pinned ELF as independently attributable entries.
ABI_VARIANTS = ("_ZN9PlayLayerC2Ev", "_ZN12PlayerObjectC2Ev", "_ZN12PlayerObjectD2Ev")
VTABLES = {"_ZTV9PlayLayer": 496, "_ZTV12PlayerObject": 808}


def remove_scaffolding(path,variants=ABI_VARIANTS,vtables=VTABLES):
    text = path.read_text()
    for symbol in variants:
        section = re.compile(
            rf"(?ms)^\s*\.section\s+\.text\.{symbol},[^\n]*\n"
            rf".*?^\s*\.size\s+{symbol},[^\n]*$")
        text, count = section.subn("", text)
        if count != 1:
            raise ValueError(f"Expected one ABI-only variant: {symbol}")
    for vtable, size in vtables.items():
        # Do not link fake virtual-method tables. Check their compiler-derived
        # extent before using the original address to resolve the GOT imports.
        pattern = (
            rf"(?m)^\s*\.section\s+\.data\.rel\.ro(?:\.{vtable})?,[^\n]+\n"
            rf"[\s\S]*?^\s*\.size\s+{vtable},\s*{size}\s*\n"
            rf"{vtable}:\n(?:\s*\.word[^\n]+\n){{{size//4}}}")
        text, count = re.subn(pattern, "\n", text)
        if count != 1:
            raise ValueError(f"Expected one compiler-derived {size}-byte table: {vtable}")
    if "__stack_chk_" in text:
        raise ValueError("Unexpected stack guard in lifecycle fixture")
    path.write_text(text)
