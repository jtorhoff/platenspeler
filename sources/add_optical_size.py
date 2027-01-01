"""Give the variable fonts an optical size axis.

Browsers and many apps set this axis to the font size by themselves. Two things
depend on it.

The 4 is open at the top. In small text the gap only blurs, so the closed 4 is
swapped in up to 22 px.

The spacing is made for running text and looks loose in headlines. Above 24 px
the letters move closer together, evenly up to 72 px, where every glyph is 25
units narrower. The space is taken off the right side, as tracking does, so
outlines, accents and kerning stay where they are.

The static fonts cannot know their size. There the closed 4 is available as
stylistic set 1, and headlines can be tracked by hand.
"""

from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables._f_v_a_r import Axis
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.featureVars import addFeatureVariations
from fontTools.varLib.varStore import OnlineVarStoreBuilder

FONTS = Path(__file__).resolve().parent.parent / "fonts"
SMALLEST, SWITCH, DEFAULT, LARGEST = 8, 22, 24, 72
TIGHTER = 25  # units taken off every glyph at the largest size
HEADLINES = {"opsz": (0, 1, 1)}  # rises from the default size to the largest


def variation_stores(font):
    """Every table that lists regions of the design space."""
    if "HVAR" in font:
        yield font["HVAR"].table.VarStore
    if "MVAR" in font:
        yield font["MVAR"].table.VarStore
    if "GDEF" in font and getattr(font["GDEF"].table, "VarStore", None):
        yield font["GDEF"].table.VarStore


def add_axis(font):
    axis = Axis()
    axis.axisTag = "opsz"
    axis.minValue, axis.defaultValue, axis.maxValue = SMALLEST, DEFAULT, LARGEST
    axis.axisNameID = font["name"].addMultilingualName({"en": "Optical Size"}, font)
    font["gvar"].ensureDecompiled()  # needs the old number of axes
    font["fvar"].axes.append(axis)
    for instance in font["fvar"].instances:
        instance.coordinates["opsz"] = DEFAULT
    font["avar"].segments["opsz"] = {-1.0: -1.0, 0.0: 0.0, 1.0: 1.0}

    for store in variation_stores(font):
        regions = store.VarRegionList
        regions.RegionAxisCount += 1
        for region in regions.Region:
            everywhere = otTables.VarRegionAxis()
            everywhere.StartCoord = everywhere.PeakCoord = everywhere.EndCoord = 0
            region.VarRegionAxis.append(everywhere)


def add_to_stat(font):
    stat = font["STAT"].table
    axes, values = stat.DesignAxisRecord.Axis, stat.AxisValueArray.AxisValue
    # The italic or slant axis has to stay last.
    place = next(i for i, axis in enumerate(axes) if axis.AxisTag in ("ital", "slnt"))
    record = otTables.AxisRecord()
    record.AxisTag = "opsz"
    record.AxisNameID = font["fvar"].axes[-1].axisNameID
    axes.insert(place, record)
    for order, axis in enumerate(axes):
        axis.AxisOrdering = order
    for value in values:
        if value.AxisIndex >= place:
            value.AxisIndex += 1
    for size in (SMALLEST, DEFAULT, LARGEST):
        value = otTables.AxisValue()
        value.Format = 1
        value.AxisIndex = place
        value.Flags = 2 if size == DEFAULT else 0  # leave the default unnamed
        value.ValueNameID = font["name"].addMultilingualName({"en": f"{size}pt"}, font)
        value.Value = size
        values.append(value)
    values.sort(key=lambda value: value.AxisIndex)
    stat.DesignAxisCount, stat.AxisValueCount = len(axes), len(values)


def tighten(font):
    """Make every glyph narrower as the size goes up, and return how many."""
    order = font.getGlyphOrder()
    glyphs = {name for name in order if font["hmtx"][name][0]}  # not the accents
    assert min(font["hmtx"][name][0] for name in glyphs) > TIGHTER

    # Apps read the widths from HVAR. Its entries are shared between glyphs, so
    # every glyph gets a new one with the change at large sizes added.
    hvar, axes = font["HVAR"].table, font["fvar"].axes
    old = hvar.VarStore
    supports = [region.get_support(axes) for region in old.VarRegionList.Region]
    new = OnlineVarStoreBuilder([axis.axisTag for axis in axes])
    places = {}
    for name in order:
        place = hvar.AdvWidthMap.mapping[name]
        data = old.VarData[place >> 16]
        new.setSupports([supports[i] for i in data.VarRegionIndex] + [HEADLINES])
        change = -TIGHTER if name in glyphs else 0
        places[name] = new.storeDeltas([*data.Item[place & 0xFFFF], change])
    hvar.VarStore = new.finish()
    moved = hvar.VarStore.optimize(use_NO_VARIATION_INDEX=False)
    hvar.AdvWidthMap.mapping = {name: moved[place] for name, place in places.items()}

    # The outlines carry the widths too, as four extra points after their own:
    # left, right, top and bottom. Only the right one moves.
    glyf, gvar = font["glyf"], font["gvar"]
    for name in glyphs:
        glyph = glyf[name]
        if glyph.isComposite():
            points = len(glyph.components)
        else:
            points = len(glyph.coordinates) if glyph.numberOfContours else 0
        deltas = [None] * points + [(0, 0), (-TIGHTER, 0), (0, 0), (0, 0)]
        gvar.variations.setdefault(name, []).append(TupleVariation(HEADLINES, deltas))
    return len(glyphs)


def closed_forms(font):
    """The glyphs swapped by stylistic set 1, as {open: closed}."""
    gsub = font["GSUB"].table
    result = {}
    for record in gsub.FeatureList.FeatureRecord:
        if record.FeatureTag == "ss01":
            for index in record.Feature.LookupListIndex:
                for table in gsub.LookupList.Lookup[index].SubTable:
                    result.update(getattr(table, "ExtSubTable", table).mapping)
    return result


def main():
    for path in sorted(FONTS.glob("*/*[[]*wght[]].*")):
        font = TTFont(path)
        if any(axis.axisTag == "opsz" for axis in font["fvar"].axes):
            print(path.name, "already has the axis")
            continue
        swaps = closed_forms(font)
        assert swaps, "stylistic set 1 is missing"
        for normal, closed in swaps.items():  # text must not reflow
            assert font["hmtx"][normal][0] == font["hmtx"][closed][0], closed
        add_axis(font)
        add_to_stat(font)
        small = (SWITCH - DEFAULT) / (DEFAULT - SMALLEST)
        # rclt runs after the figure features, so it also closes their 4s.
        addFeatureVariations(
            font, [([{"opsz": (-1, small)}], swaps)], featureTag="rclt"
        )
        tighter = tighten(font)
        font.save(path)
        print(path.name, len(swaps), "closed forms up to", SWITCH)
        print(path.name, tighter, "glyphs tighter above", DEFAULT)


if __name__ == "__main__":
    main()
