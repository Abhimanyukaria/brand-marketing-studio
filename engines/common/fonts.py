"""Font loader reading TrueType fonts from brand/assets/fonts/."""

import os
from typing import Any, Optional
from PIL import ImageFont


FONT_DIR = os.path.join("brand", "assets", "fonts")
SYSTEM_FONT_FALLBACKS = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
]


def _find_font(candidates) -> Optional[str]:
    for name in candidates:
        p = os.path.join(FONT_DIR, name)
        if os.path.exists(p):
            return p
    # Fallback: first .ttf/.otf in FONT_DIR
    if os.path.isdir(FONT_DIR):
        for fn in sorted(os.listdir(FONT_DIR)):
            if fn.lower().endswith((".ttf", ".otf")):
                return os.path.join(FONT_DIR, fn)
    for sys_font in SYSTEM_FONT_FALLBACKS:
        if os.path.exists(sys_font):
            return sys_font
    return None


def get_font(size: int, bold: Any = False, serif: bool = False) -> ImageFont.FreeTypeFont:
    """Return a PIL FreeTypeFont for display serif or sans-serif weights."""
    if serif:
        p = _find_font(["PlayfairDisplay-Bold.ttf", "CormorantGaramond-Bold.ttf", "Poppins-Bold.ttf"])
    elif bold == "semi":
        p = _find_font(["Poppins-SemiBold.ttf", "Poppins-Bold.ttf"])
    elif bold:
        p = _find_font(["Poppins-Bold.ttf", "Poppins-SemiBold.ttf"])
    else:
        p = _find_font(["Poppins-Regular.ttf", "Poppins-Medium.ttf"])
    if p:
        return ImageFont.truetype(p, size)
    return ImageFont.load_default()
