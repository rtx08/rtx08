#!/usr/bin/env python3
"""Keep the age in the hero panel current (the hero is static artwork with an id'd age line)."""
import re
from pathlib import Path

from profile_config import age_today

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def main() -> None:
    age = age_today()
    for mode in ("dark", "light"):
        path = ASSETS / f"hero-{mode}.svg"
        text = path.read_text(encoding="utf-8")
        new, n = re.subn(r'(<text[^>]*id="age-value"[^>]*>)[^<]*(</text>)', rf"\g<1>{age} years old\g<2>", text)
        if n != 1:
            raise SystemExit(f"age line not found in {path.name}")
        if new != text:
            path.write_text(new, encoding="utf-8")
    print(f"age = {age}")


if __name__ == "__main__":
    main()
