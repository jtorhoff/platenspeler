"""Mark the glyphs whose shapes overlap.

Some apps, mainly on Apple systems, leave gaps where two shapes of a glyph
overlap unless the glyph is marked. The variable fonts keep all overlaps, so
that the weights can be interpolated. In the static fonts only a few accented
letters have them, such as those with a cedilla or an ogonek.
"""

from pathlib import Path

import pathops
from fontTools.pens.areaPen import AreaPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import OVERLAP_COMPOUND, flagOverlapSimple

FONTS = Path(__file__).resolve().parent.parent / "fonts"


def area(shape, glyphs=None):
    """The area of an outline; holes run the other way round and count as less."""
    pen = AreaPen(glyphs)
    shape.draw(pen)
    return abs(pen.value)


def overlaps(glyphs, name):
    """Whether the glyph gets smaller when its overlaps are counted only once."""
    outline = pathops.Path()
    glyphs[name].draw(outline.getPen(glyphSet=glyphs))
    merged = pathops.simplify(outline, fix_winding=True, keep_starting_points=False)
    return area(glyphs[name], glyphs) - area(merged) > 1


def main():
    for path in sorted(FONTS.glob("*/*")):
        if path.suffix not in (".ttf", ".woff2"):
            continue
        font = TTFont(path)
        glyf = font["glyf"]
        # Shapes that only touch in one weight or angle can overlap in another.
        axes = {axis.axisTag: axis for axis in font["fvar"].axes} if "fvar" in font else {}
        places = [{"wght": 100}, {"wght": 700}] if axes else [None]
        if "slnt" in axes:
            slanted = axes["slnt"].minValue
            places += [place | {"slnt": slanted} for place in places]
        sets = [font.getGlyphSet(location=place) for place in places]
        names = [
            name
            for name in font.getGlyphOrder()
            if glyf[name].numberOfContours
            and any(overlaps(glyphs, name) for glyphs in sets)
        ]
        for name in names:
            glyph = glyf[name]
            if glyph.isComposite():
                glyph.components[0].flags |= OVERLAP_COMPOUND
            else:
                glyph.flags[0] |= flagOverlapSimple
        font.save(path)
        print(path.name, len(names), "glyphs marked")


if __name__ == "__main__":
    main()
