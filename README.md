# Platenspeler

Platenspeler is a grotesque sans serif with round dots, open spacing, a notched i at the start of words and five weights from Thin to Bold, each with an italic. The name is Dutch for "record player".

It is a modified version of [Stack Sans](https://github.com/DylanYoungKoto/Stack-Sans), designed by Koto and Dylan Young.

It supports Latin (including Vietnamese), Cyrillic and Greek. The Cyrillic, Greek and additional Latin glyphs are drawn from Platenspeler shapes where possible, and otherwise adapted from [Google Sans](https://github.com/googlefonts/googlesans), which is also licensed under the SIL Open Font License. The letters Ɩ ɩ Ɨ ɨ Ʋ ʋ Ɣ ɣ Ɖ ɖ and the manat sign ₼ are drawn for Platenspeler, with their construction modelled on [Noto Sans](https://github.com/notofonts/latin-greek-cyrillic) by the Noto Project Authors, under the same license.

**[See the specimen](https://jtorhoff.github.io/platenspeler/)** for headlines, running text in many languages and every glyph. After rebuilding the fonts, update it with `venv/bin/python documentation/make_specimen.py`.

The 4 is open at the top, but closed in small text. The variable fonts switch by themselves in browsers and in apps that support optical sizes. In the static fonts, turn on the stylistic set "Closed 4" (`ss01`) for small text.

The spacing is made for running text. In headlines the variable fonts move the letters closer together: gradually above 24 px, up to 25 units (0.025 em) at 72 px and larger. This too happens by itself in browsers and in apps that support optical sizes; on a website, `font-optical-sizing: none` turns it off, together with the closed 4. With the static fonts, track headlines by hand, for example with `letter-spacing: -0.025em`.

The i has a small notch at the start of a word and is plain everywhere else. The Ukrainian ї is always plain. The fonts switch by themselves in browsers and in apps that support contextual alternates (the `calt` feature). Turn the feature off to always get the plain i.

The italics are derived from the upright letters. After changing the upright source, run `venv/bin/python sources/make_italic.py` before building the fonts.

**Platenspeler VF** is one font with variable weight and variable slant: any weight from 100 to 700 at any angle from 0 to 10 degrees. At 0 and 10 degrees it is the same as the upright and the italic. It has a name of its own, so it can be installed next to the other fonts. Not every app offers a slant setting or finds the italics of such a font with its italic button; for those, use the other fonts. On a website, ask for the angle instead of `italic`, because browsers may otherwise slant the letters twice:

```css
@font-face {
  font-family: "Platenspeler VF";
  src: url("PlatenspelerVF[slnt,wght].woff2") format("woff2");
  font-weight: 100 700;
  font-style: oblique 0deg 10deg;
}
em {
  font-style: oblique 10deg;
}
```

![Sample Image](documentation/platenspeler01.avif)
![Sample Image](documentation/platenspeler02.avif)
![Sample Image](documentation/platenspeler03.avif)
![Sample Image](documentation/platenspeler04.avif)
![Sample Image](documentation/platenspeler05.avif)

## Credits

Platenspeler is maintained by Juri Torhoff. The original Stack Sans was made by [Koto](https://koto.studio/) and Dylan Young; neither is involved in or endorses this modified version.

## Changelog

**Version 1.115**

- The variable fonts tighten the spacing in headlines: above 24 px the letters move closer together, by up to 25 units at 72 px and larger

**Version 1.114**

- Platenspeler VF, an additional font with variable weight and variable slant from 0 to 10 degrees

**Version 1.113**

- The Ukrainian ї is plain at the start of a word too, without the notch
- Evenly spaced dots in її

**Version 1.112**

- Hooked tails on Ҙ ҙ Ҫ ҫ, as in Chuvash, and tails that curl to the right in text marked as Bashkir
- A real hook on the Nivkh Ӻ ӻ
- Ŋ takes the form of a capital N with a hook in text marked as Northern, Inari, Skolt or Lule Sami
- The capital saltillo Ꞌ is taller than the small one
- The comma accents on Ș, Ț, Ķ, Ļ, Ņ, Ŗ and Ģ have the shape of the comma, and the caron on ď, ľ, ť and Ľ is a slimmer, straighter relative of it
- Every letter can now carry accents, including Ø, Đ, Ƙ, Ѣ, Љ and the Greek consonants
- More room between letters and marks: the caron on ť and ď, commas below, breathings and accents before Greek capitals, the circumflex over breathings, and the iota below ᾳ and ῳ
- The dot below E is centred

**Version 1.111**

- Letters for more than 40 languages, mostly in West and Central Africa, such as Mossi, Dinka and Fon: Ɩ ɩ Ɨ ɨ Ʋ ʋ Ɣ ɣ Ɖ ɖ
- The Azerbaijani manat sign ₼
- Accents now sit in the right place on Ə, Æ, æ, Œ, œ, the Cyrillic Ӕ ӕ and the Greek ζ χ, and so does the ogonek on S, s, Z and z

**Version 1.110**

- Letters for Khanty (Ᲊ ᲊ), Enets (ˮ) and Skolt Sami (Ǥ ǥ Ȟ ȟ Ǩ ǩ Ʒ ʒ Ǯ ǯ), and also Ɵ ɵ and the long s (ſ)
- Accents now sit in the right place on the Cyrillic ә, ӈ and Ӈ
- Overlapping shapes are marked as such, so that apps do not leave gaps in them
- Cleaner outlines, with straight stems in Ж, ж, ɗ and Ѫ

**Version 1.109**

- Redrawn Q with a longer, flatter tail that starts inside the bowl, like a tonearm on a record

**Version 1.108**

- The i has a small notch at the start of a word, including accented forms, ij, the Turkish ı and the Ukrainian і and ї

**Version 1.107**

- Redrawn 4 with an open top and an angled stem
- The variable fonts close the 4 up to 22 px, where the gap would only blur; the static fonts have the closed 4 as stylistic set 1

**Version 1.106**

- Redrawn w with a light version of the crossing in W

**Version 1.105**

- Redrawn W with two crossing V shapes and a lower middle stroke

**Version 1.104**

- Redrawn 7 with a straighter stem and a small tick on the bar

**Version 1.103**

- Accents sit a little higher, mainly on small letters
- Fixed the combining breve below and macron below

**Version 1.102**

- Hyphens, dashes and math signs sit a little lower

**Version 1.101**

- Renamed from Groef Sans to Platenspeler
- Straight quotes for `"` and `'`
- Clearer at small sizes: more open 5, 6, 9, G and c, more space between dots, a larger bullet, and a tabular 1 with a foot
- Cleaner outlines in Thin, and properly joined arms in the Cyrillic К and Ж
- Letters for Bambara, Dyula and Yoruba

**Version 1.100**

- Five evenly spaced weights: ExtraLight is now Thin (weight 100) and clearly lighter, Light is lighter too, and the former SemiBold is now Bold (weight 700), replacing the heavier Bold
- Italics for all weights
- Cyrillic, Greek and Vietnamese
- Ligatures for f and t
- More currency signs, fractions, spaces and combining marks, and punctuation that lines up with capitals (the `case` feature)
- Kerning reviewed for every pair of letters within each script

**Version 1.000**

- Stack Sans, on which Platenspeler is based

## License

This Font Software is licensed under the SIL Open Font License, Version 1.1.
This license is available with a FAQ at https://openfontlicense.org

## Repository Layout

This font repository structure is inspired by [Unified Font Repository v0.3](https://github.com/unified-font-repository/Unified-Font-Repository), modified for the Google Fonts workflow.
