"""Build Platenspeler VF, one font with variable weight and variable slant.

The upright and the italic source have the same points, because the italic is
derived from the upright. Their masters can therefore share one design space,
in which the slant runs from 0 to 10 degrees. The slant axis counts the other
way round: leaning to the right is negative.

It has a family name of its own, so that it can be installed next to the other
fonts. Run make_italic.py first if the upright source has changed.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import glyphsLib
import yaml
from fontTools.designspaceLib import AxisDescriptor
from fontTools.ttLib import TTFont
from glyphsLib import to_designspace
from glyphsLib.classes import GSComponent

from make_italic import ANGLE, decompose, is_upright

SOURCES = Path(__file__).resolve().parent
FONTS = SOURCES.parent / "fonts"
FAMILY = "Platenspeler VF"
FILE = "PlatenspelerVF[slnt,wght].ttf"
WEIGHTS = {"Thin": 100, "Light": 300, "Regular": 400, "Medium": 500, "Bold": 700}


def draw_turned_shapes(font):
    """Replace turned components by outlines, as make_italic.py does."""
    masters = {master.id for master in font.masters}
    new = [
        (layer, decompose(font, layer))
        for glyph in font.glyphs
        if not is_upright(glyph)
        for layer in glyph.layers
        if layer.layerId in masters
        and any(
            isinstance(shape, GSComponent)
            and tuple(shape.transform)[:4] != (1, 0, 0, 1)
            for shape in layer.shapes
        )
    ]
    for layer, paths in new:
        layer.shapes = paths


def shape_of(glyph):
    """What has to be the same in all masters."""
    return (
        [component.baseGlyph for component in glyph.components],
        [[point.segmentType for point in contour] for contour in glyph],
    )


def write_masters(folder):
    upright = glyphsLib.GSFont(str(SOURCES / "Platenspeler.glyphspackage"))
    italic = glyphsLib.GSFont(str(SOURCES / "Platenspeler-Italic.glyphs"))
    draw_turned_shapes(upright)
    space = to_designspace(upright, minimal=True, propagate_anchors=True)
    slanted = to_designspace(italic, minimal=True, propagate_anchors=True)
    for one, two in zip(space.sources, slanted.sources, strict=True):
        assert one.location == two.location and one.font.kerning == two.font.kerning
        for glyph in one.font:
            other = two.font[glyph.name]
            same = shape_of(glyph) == shape_of(other) and glyph.width == other.width
            assert same, f"{glyph.name}: run make_italic.py first"

    axis = AxisDescriptor()
    axis.name, axis.tag = "Slant", "slnt"
    axis.minimum, axis.default, axis.maximum = -ANGLE, 0, 0
    space.addAxis(axis)
    for source in space.sources:
        source.location = {**source.location, "Slant": 0}
    for source in slanted.sources:
        source.location = {**source.location, "Slant": -ANGLE}
        source.name = f"Slanted {source.styleName}"
        space.addSource(source)
    for source in space.sources:
        info = source.font.info
        info.familyName = source.familyName = FAMILY
        info.styleMapFamilyName = info.styleMapStyleName = None
        info.postscriptFontName = info.postscriptFullName = None
        source.filename = f"{source.styleName.replace(' ', '')}.ufo"
        source.path = str(folder / source.filename)
        source.font.save(source.path)
    space.instances = []
    space.lib["public.skipExportGlyphs"] = [
        glyph.name for glyph in upright.glyphs if not glyph.export
    ]
    space.write(folder / "PlatenspelerVF.designspace")


def config():
    styles = [
        {"name": name, "coordinates": {"wght": weight, "slnt": 0}}
        for name, weight in WEIGHTS.items()
    ] + [
        {
            "name": f"{name} Italic".replace("Regular ", ""),
            "coordinates": {"wght": weight, "slnt": -ANGLE},
        }
        for name, weight in WEIGHTS.items()
    ]
    values = [{"name": name, "value": weight} for name, weight in WEIGHTS.items()]
    values[2] |= {"linkedValue": WEIGHTS["Bold"], "flags": 2}
    return {
        "sources": ["PlatenspelerVF.designspace"],
        "familyName": FAMILY,
        "outputDir": "fonts",
        "buildStatic": False,
        "splitItalic": False,  # one file for all angles
        "fvarInstances": {FILE: styles},
        "stat": {
            FILE: [
                {"name": "Weight", "tag": "wght", "values": values},
                {
                    "name": "Slant",
                    "tag": "slnt",
                    "values": [
                        {"name": "Roman", "value": 0, "flags": 2},
                        {"name": "Italic", "value": -ANGLE},
                    ],
                },
            ]
        },
    }


def main():
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        write_masters(folder)
        (folder / "config.yaml").write_text(yaml.safe_dump(config(), sort_keys=False))
        subprocess.run(
            [sys.executable, "-m", "gftools.builder", "config.yaml"],
            cwd=folder,
            check=True,
        )
        font = TTFont(folder / "fonts" / "variable" / FILE)
        names = font["name"]
        for style in font["fvar"].instances:
            style_name = names.getDebugName(style.subfamilyNameID).replace(" ", "")
            style.postscriptNameID = names.addMultilingualName(
                {"en": f"{FAMILY.replace(' ', '')}-{style_name}"}, font
            )
        font.save(FONTS / "variable" / FILE)
        font.flavor = "woff2"
        font.save(FONTS / "webfonts" / FILE.replace(".ttf", ".woff2"))
        print(FILE)


if __name__ == "__main__":
    main()
