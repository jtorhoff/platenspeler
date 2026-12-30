"""Give the variable fonts a closed 4 at small sizes.

The 4 is open at the top. In small text the gap only blurs, so the variable
fonts get an optical size axis that swaps in the closed 4 up to 22 px. Browsers
and many apps set this axis to the font size by themselves. No outlines change
along the axis, so it adds next to nothing to the file size.

The static fonts cannot know their size. There the closed 4 is available as
stylistic set 1.
"""

from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.ttLib.tables._f_v_a_r import Axis
from fontTools.varLib.featureVars import addFeatureVariations

FONTS = Path(__file__).resolve().parent.parent / "fonts"
SMALLEST, SWITCH, DEFAULT = 8, 22, 24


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
    axis.minValue, axis.defaultValue, axis.maxValue = SMALLEST, DEFAULT, DEFAULT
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
    for size in (SMALLEST, DEFAULT):
        value = otTables.AxisValue()
        value.Format = 1
        value.AxisIndex = place
        value.Flags = 2 if size == DEFAULT else 0  # leave the default unnamed
        value.ValueNameID = font["name"].addMultilingualName({"en": f"{size}pt"}, font)
        value.Value = size
        values.append(value)
    values.sort(key=lambda value: value.AxisIndex)
    stat.DesignAxisCount, stat.AxisValueCount = len(axes), len(values)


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
        font.save(path)
        print(path.name, len(swaps), "closed forms up to", SWITCH)


if __name__ == "__main__":
    main()
