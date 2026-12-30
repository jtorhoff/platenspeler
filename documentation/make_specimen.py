"""Write the specimen page from the built fonts.

Build the fonts first, then run from anywhere:

    venv/bin/python documentation/make_specimen.py [output file]

The page is a single file with Platenspeler VF embedded, so it also works
when opened straight from disk. It is written next to this script unless an
output file is given.
"""

import base64
import sys
from html import escape
from pathlib import Path

import uharfbuzz as hb
from fontTools import unicodedata  # newer than Python's own tables
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from make_images import TEXT

DOCS = Path(__file__).resolve().parent
FONTS = DOCS.parent / "fonts"
VARIABLE = FONTS / "variable" / "PlatenspelerVF[slnt,wght].ttf"
WEBFONT = FONTS / "webfonts" / "PlatenspelerVF[slnt,wght].woff2"

WEIGHTS = [
    (100, "Thin", "Platenspeler", "nl"),
    (300, "Light", "Gramofon", "pl"),
    (400, "Regular", "Проигрыватель", "ru"),
    (500, "Medium", "Plattenspieler", "de"),
    (700, "Bold", "Πικάπ", "el"),
]

# The first text in the field to type in. It shows what is typical of the font:
# W, w and Q, the 7 and the 4, and an i with and without a notch.
TRY = "Which Quartz hi-fi won in 1974?"
TRY_SIZE = 48
TRY_SLANTS = [0, 2.5, 5, 7.5, 10]
TRY_SIZES = [12, 14, 16, 20, 24, 32, 40, 48, 64, 80, 96, 120, 160, 200]

# (language, weight, size class, text); "italic" in the class sets it in italic
HEADLINES = [
    ("en", 700, "xl", "Side A starts quietly"),
    ("en", 300, "l", "First pressing, fifty copies, all gone by Friday afternoon"),
    ("en", 700, "l italic", "Quiet please, the needle is down"),
    ("en", 500, "l", "When the last song fades, the groove goes on"),
    ("en", 700, "l", "Quartz keeps every turn on time"),
    ("nl", 500, "l", "Jij & ik op 45 toeren"),
    ("de", 700, "m", "Welche Seite spielen wir zuerst?"),
    ("ru", 500, "m", "Тише, пластинка крутится"),
    ("el", 100, "m", "Ο δίσκος γυρίζει ακόμα"),
    ("vi", 700, "m", "Thả kim xuống và lắng nghe"),
    ("en", 400, "m italic", "Lift the arm, flip it over, begin again"),
    ("nl", 300, "m", "Wie draait de volgende plaat?"),
]

LANGUAGES = [
    ("en", "English", "A record has one long groove on each side. The needle follows it from the edge to the label, and the walls move it just enough to make music."),
    ("nl", "Nederlands", "Een plaat heeft aan elke kant één lange groef. De naald volgt die van de rand naar het label, en de wanden bewegen hem net genoeg om muziek te maken."),
    ("de", "Deutsch", "Eine Schallplatte hat auf jeder Seite eine einzige lange Rille. Die Nadel folgt ihr vom Rand bis zum Etikett, und schon kleinste Auslenkungen genügen, um daraus Musik zu machen."),
    ("fr", "Français", "Un disque n’a qu’un seul long sillon par face. L’aiguille le suit du bord jusqu’à l’étiquette, et ses parois la font bouger juste assez pour créer de la musique."),
    ("es", "Español", "Un disco tiene un solo surco largo en cada cara. La aguja lo sigue desde el borde hasta la etiqueta, y sus paredes la mueven lo justo para que suene la música."),
    ("pt", "Português", "Cada lado de um disco tem um único sulco, longo e contínuo. A agulha segue-o da borda ao rótulo, e as paredes do sulco fazem-na vibrar apenas o suficiente para criar música."),
    ("it", "Italiano", "Su ogni lato di un disco c’è un solo, lungo solco. La puntina lo percorre dal bordo fino all’etichetta, e le pareti del solco la fanno vibrare quel tanto che basta perché nasca la musica."),
    ("pl", "Polski", "Płyta ma po każdej stronie jeden długi rowek. Igła podąża nim od krawędzi aż do etykiety, a jego ścianki poruszają nią akurat tyle, by powstała muzyka."),
    ("cs", "Čeština", "Deska má na každé straně jednu dlouhou drážku. Jehla ji sleduje od okraje až ke štítku a stěny drážky s ní pohybují právě tolik, aby vznikla hudba."),
    ("hu", "Magyar", "A lemez mindkét oldalán egyetlen hosszú barázda fut. A tű a szélétől a címkéig követi, a barázda falai pedig épp annyira mozgatják, hogy zene szülessen."),
    ("ro", "Română", "Un disc are pe fiecare față un singur șanț lung. Acul îl urmează de la margine până la etichetă, iar pereții șanțului fac acul să vibreze exact cât trebuie ca să se nască muzica."),
    ("tr", "Türkçe", "Bir plağın her yüzünde tek bir uzun oluk vardır. İğne onu kenardan etikete kadar izler; oluğun duvarları iğneyi müzik çıkaracak kadar titreştirir."),
    ("sv", "Svenska", "En skiva har ett enda långt spår på varje sida. Nålen följer det från kanten in till etiketten, och spårets väggar rör den precis så mycket att det blir musik."),
    ("is", "Íslenska", "Á hvorri hlið plötunnar er ein löng rás. Nálin fylgir henni frá brúninni að miðjunni og veggir rásarinnar hreyfa hana rétt nóg til að úr verði tónlist."),
    ("vi", "Tiếng Việt", "Mỗi mặt đĩa than chỉ có một rãnh dài duy nhất. Kim đi theo rãnh từ mép đĩa vào đến nhãn, và hai vách rãnh làm kim rung vừa đủ để tạo nên âm nhạc."),
    ("ru", "Русский", "На каждой стороне пластинки всего одна длинная канавка. Игла идёт по ней от края к этикетке, а стенки канавки раскачивают её ровно настолько, чтобы зазвучала музыка."),
    ("uk", "Українська", "На кожному боці платівки є лише одна довга канавка. Голка рухається нею від краю до етикетки, а стінки канавки змушують її вібрувати рівно настільки, щоб зазвучала музика."),
    ("bg", "Български", "Всяка страна на плочата има само една дълга бразда. Иглата я следва от ръба до етикета, а стените ѝ я движат точно толкова, че да зазвучи музика."),
    ("sr", "Српски", "Свака страна плоче има само један дугачак жлеб. Игла га прати од ивице до етикете, а његови зидови је померају таман толико да настане музика."),
    ("kk", "Қазақша", "Күйтабақтың әр бетінде бір ғана ұзын ойық бар. Ине оны шетінен ортасындағы жапсырмаға дейін қуалап өтеді, ал ойықтың қабырғалары инені музыка шығатындай ғана тербелтеді."),
    ("el", "Ελληνικά", "Κάθε πλευρά ενός δίσκου έχει ένα μόνο μακρύ αυλάκι. Η βελόνα το ακολουθεί από την άκρη ως την ετικέτα, και τα τοιχώματά του την κινούν ακριβώς όσο χρειάζεται για να γεννηθεί η μουσική."),
]

# Sentences that start with a capital W
WARM = (
    "Warm sound starts with a clean record. Wipe it with a soft brush, wait until "
    "the platter runs at full speed, and lower the arm slowly. Why hurry? What you "
    "hear first is only the crackle of the lead-in. When the music comes, it fills "
    "the room. We usually play both sides."
)

# (size, line height, weight, column width class, paragraphs)
SIZES = [
    (40, 1.2, 400, "wide", [TEXT[0][0]]),
    (28, 1.3, 400, "wide", [TEXT[0][1], WARM]),
    (20, 1.45, 400, "two", [TEXT[0][2], TEXT[1][0]]),
    (20, 1.45, 400, "two italic", [TEXT[1][1], WARM]),
    (16, 1.5, 400, "two", [*TEXT[0], WARM]),
    (14, 1.5, 400, "three", TEXT[0] + TEXT[1][:2]),
    (12, 1.5, 400, "three", TEXT[0] + TEXT[1][:2]),
]

GROUPS = [
    "Latin capitals", "Latin lowercase", "Ligatures", "Cyrillic", "Greek",
    "Figures", "Punctuation", "Currency and math", "Arrows and symbols",
    "Accents", "Alternates",
]  # fmt: skip


class Shaper:
    def __init__(self, font):
        self.names = font.getGlyphOrder()
        self.font = hb.Font(hb.Face(hb.Blob.from_file_path(str(VARIABLE))))

    def glyphs(self, text, feature=None, language=None):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        if language:
            buf.language = language
        # On its own a letter is the start of a word; show its usual form.
        hb.shape(self.font, buf, {"calt": False} | ({feature: True} if feature else {}))
        return [self.names[info.codepoint] for info in buf.glyph_infos]


def find_alternates(font, cmap):
    """Map glyphs without a character to text that shows them on their own.

    Returns {glyph name: (text, feature, language)}.
    """
    shaper, encoded, found = Shaper(font), set(cmap.values()), {}
    chars = [chr(code) for code in cmap]
    ligatures = [a + b for a in "ft" for b in "fbhijklt"]
    ligatures += ["ff" + b for b in "bhijklt"]
    accented = ["J\u0301", "j\u0301", "ÍJ\u0301", "íj\u0301"]
    tries = [(text, None, None) for text in ligatures + accented]
    tries += [(text, None, "nl") for text in accented]
    for language in ("tr", "ca", "mh", "bg", "sr", "ba", "se"):
        tries += [(char, None, language) for char in chars]
    for feature in ("case", "tnum", "numr", "dnom", "ss01", "calt"):
        tries += [(char, feature, None) for char in chars]
    for text, feature, language in tries:
        glyphs = shaper.glyphs(text, feature, language)
        if len(glyphs) == 1 and glyphs[0] not in encoded:
            found.setdefault(glyphs[0], (text, feature, language))
    return found


def group_of(name, char):
    if char is None:
        return "Alternates"
    if len(char) > 1 and not unicodedata.combining(char[-1]):
        return "Ligatures"
    code, category = ord(char[0]), unicodedata.category(char[0])
    if 0xFB00 <= code <= 0xFB06:
        return "Ligatures"
    if category in ("Mn", "Sk", "Lm"):
        return "Accents"
    if category in ("Nd", "No"):
        return "Figures"
    if category in ("Sc", "Sm") and not 0x2190 <= code <= 0x21FF:
        return "Currency and math"
    script = unicodedata.name(char[0], "").split()[0]
    if category[0] == "L" and script == "GREEK":
        return "Greek"
    if category[0] == "L" and script == "CYRILLIC":
        return "Cyrillic"
    if category in ("Lu", "Lt"):
        return "Latin capitals"
    if category[0] == "L":
        return "Latin lowercase"
    if category[0] in "PZC":
        return "Punctuation"
    return "Arrows and symbols"


def outline(font, name, slant=0):
    """The glyph as SVG paths in the lightest and boldest weight."""
    paths = []
    for weight in (100, 700):
        glyphs = font.getGlyphSet(location={"wght": weight, "slnt": -slant})
        pen = SVGPathPen(glyphs, ntos=lambda value: str(round(value)))
        # Explicit commands keep the two paths point for point comparable.
        pen._lineTo = lambda point, pen=pen: pen._commands.append(
            f"L{round(point[0])} {round(point[1])}"
        )
        glyphs[name].draw(pen)
        paths.append(pen.getCommands())
    return paths


def glyph_cells(font):
    cmap = font.getBestCmap()
    alternates = find_alternates(font, cmap)
    chars = {}
    for code, name in sorted(cmap.items()):
        chars.setdefault(name, chr(code))
    groups = {group: [] for group in GROUPS}
    names = font.getGlyphOrder()
    encoded = [name for _, name in sorted(cmap.items())]
    order = list(dict.fromkeys(encoded + names))
    assert set(order) == set(names)
    for name in order:
        feature = language = None
        char = chars.get(name)
        text = char
        if char is None and name in alternates:
            text, feature, language = alternates[name]
        group = group_of(name, char or (text if not (feature or language) else None))
        blank = char is not None and unicodedata.category(char)[0] in "ZC"
        drawn = not blank and (
            text is None or (char and unicodedata.category(char) == "Mn")
        )

        info = []
        if char:
            info.append(f"U+{ord(char):04X} {unicodedata.name(char, '').capitalize()}")
        elif text and feature == "calt":
            info.append(f"{text} at the start of a word")
        elif text and feature:
            info.append(f"{text} with the {feature} feature")
        elif text and language:
            info.append(f"{text} in text marked as {language}")
        elif text:
            info.append("Typed as " + " + ".join(text))
        else:
            info.append("Used inside other glyphs or picked automatically")

        attributes = f'data-name="{escape(name)}" data-info="{escape(info[0])}"'
        if drawn:
            light, bold = outline(font, name)
            italic_light, italic_bold = outline(font, name, slant=10)
            body = (
                '<svg viewBox="0 -1000 1000 1300" aria-hidden="true">'
                f'<path transform="scale(1 -1)" d="{light}" data-light="{light}" '
                f'data-bold="{bold}" data-italic-light="{italic_light}" '
                f'data-italic-bold="{italic_bold}"/></svg>'
            )
        elif blank:
            body = '<span class="blank" aria-hidden="true"></span>'
        else:
            style = f" style=\"font-feature-settings:'{feature}'\"" if feature else ""
            lang = f' lang="{language}"' if language else ""
            body = f"<span{lang}{style}>{escape(text)}</span>"
        label = escape(f"{name}, {info[0]}")
        groups[group].append(
            f'<button type="button" aria-label="{label}" {attributes}>{body}</button>'
        )
    return groups, len(names)


def set_word(font, word, weight=400):
    """Return the word as [(SVG path, start, bounds, end)], one for each glyph."""
    glyphs, names = font.getGlyphSet(location={"wght": weight}), font.getGlyphOrder()
    shaper = hb.Font(hb.Face(hb.Blob.from_file_path(str(VARIABLE))))
    shaper.set_variations({"wght": weight})
    buf = hb.Buffer()
    buf.add_str(word)
    buf.guess_segment_properties()
    hb.shape(shaper, buf)
    letters, x = [], 0
    for info, position in zip(buf.glyph_infos, buf.glyph_positions):
        glyph = glyphs[names[info.codepoint]]
        pen, bounds = SVGPathPen(glyphs), BoundsPen(glyphs)
        glyph.draw(pen)
        glyph.draw(bounds)
        x_min, y_min, x_max, y_max = bounds.bounds or (0, 0, 0, 0)  # a space has none
        start, x = x, x + position.x_advance
        bounds = (start + x_min, y_min, start + x_max, y_max)
        letters.append((pen.getCommands(), start, bounds, x))
    return letters


def height_figure(font, word, names, extra=(), half=False):
    """Draw a word between lines for the heights of the letters.

    One unit of the font is one unit of the SVG. Extra heights get a line
    without a name, only as long as the word. Two halves fill one row. Long
    words get a wider drawing, which makes them smaller on the page.
    """
    known = {
        "Ascender": round(set_word(font, "l")[0][2][3]),
        "Cap height": font["OS/2"].sCapHeight,
        "x-height": font["OS/2"].sxHeight,
        "Baseline": 0,
        "Descender": round(set_word(font, "p")[0][2][1]),
    }
    heights = [(known[name], name) for name in names]
    letters = set_word(font, word)
    # How much wider the drawing is than usual. Labels and margins grow with it,
    # so that they have the same size in all figures.
    unit = 1 if half else max(1, letters[-1][3] / 4380)
    width, margin = 2864 if half else round(5800 * unit), round(150 * unit)
    height = 950 + round(690 * unit)
    base = round((height + heights[0][0] + heights[-1][0]) / 2 + 35 * unit)
    # The minus hangs in the margin, so that the figures line up below each other.
    # The names line up on the left in all figures, and the longest of them ends
    # where the lines end.
    em = font["head"].unitsPerEm
    minus = set_word(font, "\N{MINUS SIGN}2")[1][1] / em
    longest = max(set_word(font, name)[-1][2][2] for name in known) / em
    lines = texts = ""
    for value, name in heights:
        y, number = base - value, str(value).replace("-", "\N{MINUS SIGN}")
        hang = f' dx="{-minus:.3f}em"' if value < 0 else ""
        lines += f'<path d="M{margin} {y}H{width - margin}"/>'
        texts += f'<text x="{margin}" y="{y}"{hang} dy="-.5em" class="number">{number}</text>'
        texts += (
            f'<text x="{width - margin}" y="{y}" dx="{-longest:.3f}em" dy="-.5em" '
            f'class="{name.split()[0].lower()}">{name}</text>'
        )
    shift = round((width - letters[0][2][0] - letters[-1][2][2]) / 2)
    if half:
        shift -= 126  # to the middle between the numbers and the names
    drawn = "".join(
        f'<path transform="translate({x + shift} {base}) scale(1 -1)" d="{path}"/>'
        for path, x, *_ in letters
    )
    # Upright lines where the space of one letter ends and the next one starts
    top, bottom = base - heights[0][0], base - heights[-1][0]
    edges = [x + shift for x in [letters[0][1]] + [end for *_, end in letters]]
    guides = "".join(f'<path d="M{x} {top}V{bottom}"/>' for x in edges)
    guides += "".join(f'<path d="M{edges[0]} {base - y}H{edges[-1]}"/>' for y in extra)
    label = f"{word} between lines for " + ", ".join(
        f"{name[0].lower()}{name[1:]} {value}" for value, name in heights
    )
    # On narrow pages the word moves to where the lines start.
    return (
        f'<svg class="{"half" if half else "whole"}" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="{label}" '
        f'style="--start:{margin - edges[0]}px;--unit:{unit:.3g}">'
        f'<g class="word lines">{guides}</g>'
        f'<g class="lines heights">{lines}</g>'
        f'<g class="word">{drawn}</g>{texts}</svg>'
    )


def check_coverage(font):
    texts = [TRY] + [text for *_, text in HEADLINES]
    texts += [name + text for _, name, text in LANGUAGES]
    texts += [word for _, _, word, _ in WEIGHTS]
    texts += [text for *_, paragraphs in SIZES for text in paragraphs]
    missing = set("".join(texts)) - {chr(code) for code in font.getBestCmap()}
    if missing:
        sys.exit(f"The font has no glyphs for: {' '.join(sorted(missing))}")


def build():
    font = TTFont(VARIABLE)
    check_coverage(font)
    groups, count = glyph_cells(font)

    weights = "\n".join(
        f'<li style="font-weight:{weight}"><span class="word" lang="{language}">{word}'
        f'</span><span class="word italic" lang="{language}">{word}</span>'
        f'<span class="name">{name} {weight}</span></li>'
        for weight, name, word, language in WEIGHTS
    )
    styles = "\n".join(
        f'<div class="style"><h3>{name} {weight}</h3>'
        f'<p style="font-weight:{weight}">{escape(TRY)}</p></div>'
        for weight, name, *_ in WEIGHTS
    )
    try_sizes = "".join(
        f'<option value="{size}"{" selected" if size == TRY_SIZE else ""}>{size} px</option>'
        for size in TRY_SIZES
    )
    try_slants = "".join(
        f'<option value="{slant}">{slant}°</option>' for slant in TRY_SLANTS
    )
    headlines = "\n".join(
        f'<p class="{size}" lang="{language}" style="font-weight:{weight}">'
        f"{escape(text)}</p>"
        for language, weight, size, text in HEADLINES
    )
    sizes = "\n".join(
        f'<div class="size"><h3>{size} px{" italic" if "italic" in width else ""}</h3>'
        f'<div class="{width}" '
        f'style="font-size:{size}px;line-height:{leading};font-weight:{weight}">'
        + "".join(f"<p>{escape(text)}</p>" for text in paragraphs)
        + "</div></div>"
        for size, leading, weight, width, paragraphs in SIZES
    )
    languages = "\n".join(
        f'<div lang="{code}"><h3>{name}</h3><p>{escape(text)}</p></div>'
        for code, name, text in LANGUAGES
    )
    glyphs = "\n".join(
        f'<section><h3>{group} <span class="count">{len(cells)}</span></h3>'
        f'<div class="grid">{"".join(cells)}</div></section>'
        for group, cells in groups.items()
        if cells
    )
    picker = "".join(
        f'<label><input type="radio" name="weight" value="{weight}"'
        f'{" checked" if weight == 400 else ""}><span>{name}</span></label>'
        for weight, name, *_ in WEIGHTS
    )
    grooves = "".join(
        f'<circle r="{784 - 22 * i}" stroke-width="{5.5 if i % 5 == 2 else 1.4}"/>'
        for i in range(23)
    )
    cap_height = font["OS/2"].sCapHeight
    page = (DOCS / "specimen_template.html").read_text(encoding="utf-8")
    for key, value in {
        "FONT": base64.b64encode(WEBFONT.read_bytes()).decode(),
        "COUNT": f"{count:,}",
        "GROOVES": grooves,
        "WEIGHTS": weights,
        "TRY": escape(TRY),
        "TRY_SIZE": str(TRY_SIZE),
        "TRY_SIZES": try_sizes,
        "TRY_SLANTS": try_slants,
        "STYLES": styles,
        "HEADLINES": headlines,
        "SIZES": sizes,
        "LANGUAGES": languages,
        "HEIGHTS": "\n".join(
            [
                # The crossing in the W ends below the capitals.
                height_figure(
                    font,
                    "Wavelength",
                    ("Ascender", "x-height", "Baseline", "Descender"),
                    extra=(cap_height, 650),
                ),
                height_figure(font, "Quartz", ("Cap height", "x-height", "Baseline")),
                height_figure(font, "78s", ("Cap height", "x-height", "Baseline"), half=True),
                height_figure(font, "45", ("Cap height", "Baseline"), half=True),
            ]
        ),
        "PICKER": picker,
        "GLYPHS": glyphs,
    }.items():
        page = page.replace("{{" + key + "}}", value)
    return page, count


def main():
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCS / "specimen.html"
    page, count = build()
    output.write_text(page, encoding="utf-8")
    print(f"{output} ({count} glyphs, {len(page) // 1024} KB)")


if __name__ == "__main__":
    main()
