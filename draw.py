#!/usr/bin/env python3
"""Draw the news-image entry for Saturday 5 December 2026.

A pure-stdlib renderer: it decodes the bitmap font blob embedded below
(see genfont.py for how the blob is made), paints a 1024x1024 newspaper
front page into an RGB buffer, and writes it out as a PNG with a
hand-rolled encoder (struct + zlib). No network, no files besides this
script and the font blob, so the output is byte-identical on every run.

Usage: python3 draw.py [output-path]   (default: entry.png)
"""

import base64
import binascii
import os
import struct
import sys
import zlib

# ---------------------------------------------------------------- font blob
# Base64 of the packed glyph set built by genfont.py (DejaVu Sans Mono,
# regular + bold, at 28/14/13/11/10 px). Filled in by a later edit.
FONT_BLOB = "Rk5UMQYBHBEAYwAgEQAAAAAhERQAPAHAAAHAAAHAAAHAAAHAAAHAAAHAAAHAAAHAAAHAAAHAAAHAAAHAAAAAAAAAAAAAAAHAAAHAAAHAAAHAAAAiERQAPB48AB48AB48AB48AB48AB48AB48AB48AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAjERQAPAPOAAOOAAOOAAOOAAecAD//gD//gD//gA44AA44AA44AA44AP/+AP/+AP/+ABxwADjgADjgADjgADjgAAAkERkASwCAAACAAACAAAfwAA/8AB/8AD7cADyAADyAADyAAB/AAB/wAAf8AAH8AACeAACeACCeADjeAD/8AD/4AA/wAACAAACAAACAAACAAAAlERQAPB4AAD8AAHOAAGOAAOGAAGOAAHOAAD8DAB4eAADwAAeAADw8ACB/AADnAADjgADDgADjgADnAAB/AAA8AAAmERQAPAPgAA/4AB/4AB4YAB4AAB4AAA8AAA+AAB/AAD/HgHnngHH3AHD3AHB/AHh/AHg+AHw+AD/+AB//AA/PgAAnERQAPAHAAAHAAAHAAAHAAAHAAAHAAAHAAAHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAoERkASwBwAABwAADgAAHgAAHgAAHAAAPAAAPAAAOAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAOAAAPAAAPAAAHAAAHgAAHgAADgAABwAABwAAApERkASw8AAAcAAAeAAAOAAAPAAAHAAAHgAAHgAAHgAADgAADwAADwAADwAADwAADwAADgAAHgAAHgAAHgAAHAAAPAAAOAAAeAAAcAAA8AAAAqERQAPAHAAAHAAAHAADHEAD3eAB/8AAfwAAfwAB/8AD3eADHEAAHAAAHAAAHAAAAAAAAAAAAAAAAAAAAAAAAAAAArERAAMAHAAAHAAAHAAAHAAAHAAAHAAH//AH//AH//AAHAAAHAAAHAAAHAAAHAAAHAAAAAAAAsEQkAGwPgAAPgAAPgAAPgAAPAAAPAAAOAAAeAAAcAAAAtEQoAHg/4AA/4AA/4AA/4AAAAAAAAAAAAAAAAAAAAAAAAAAAuEQUADwPgAAPgAAPgAAPgAAPgAAAvERcARQAOAAAOAAAcAAAcAAA4AAA4AABwAABwAADgAADgAAHAAAHAAAOAAAOAAAOAAAcAAAcAAA4AAA4AABwAABwAADgAADgAAAAwERQAPAPgAA/4AB/4AB48ADw8ADweADweADweAD3eAD3eAD3eADweADweADweADweADw8AB48AB/4AA/4AAPgAAAxERQAPAfgAB/gAB/gABngAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAB//AB//AB//AAAyERQAPA/gAD/4AD/8ADh8ACA8AAA8AAA8AAA8AAB8AAB4AADwAAHgAAPAAAeAAA8AAB4AADwAAD/+AD/+AD/+AAAzERQAPA/gAD/4AD/8ADg8ACAeAAAcAAA8AAf4AAfgAAf4AAB8AAAeAAAeAAAeAAAeAAAeADg+AD/8AD/4AA/gAAA0ERQAPAB4AAD4AAH4AAH4AAP4AAf4AAd4AA54AB54ABx4ADh4AHh4AH//AH//AH//AAB4AAB4AAB4AAB4AAB4AAA1ERQAPB/8AB/8AB/8ABwAABwAABwAABwAAB/gAB/4AB/8ABB8AAA+AAAeAAAeAAAeACA+ADB8AD/8AD/4AA/gAAA2ERQAPAH4AAf8AA/8AB8MAB4EADwAAD3wAD/8AD/8AD4+AD4eADweADweADweADweAB4eAB4+AB/8AA/4AAPwAAA3ERQAPD/+AD/+AD/+AAA8AAA8AAB8AAB4AAB4AADwAADwAAHwAAHgAAHgAAPAAAPAAAfAAAeAAAeAAA8AAA8AAAA4ERQAPAPgAA/4AB/8AB48ADweADweADwcAB48AA/4AAfwAB/4AB48ADweADgeADgeADweAD4+AB/8AA/4AAfwAAA5ERQAPAfgAA/4AB/4AD48ADw8ADweADgeADgeADweADw+AD4+AB/+AB/+AAfeAAAcAAA8ABh8AB/4AB/wAA/AAAA6EQ8ALQPgAAPgAAPgAAPgAAPgAAAAAAAAAAAAAAAAAAAAAAPgAAPgAAPgAAPgAAPgAAA7ERMAOQPgAAPgAAPgAAPgAAPgAAAAAAAAAAAAAAAAAAAAAAPgAAPgAAPgAAPgAAPAAAPAAAOAAAeAAAcAAAA8ERAAMAADAAAPAAB/AAH+AAf4AD/AAH8AAHgAAH4AAD/AAA/4AAH+AAB/AAAPAAADAAAAAAA9EQ0AJ3//AH//AH//AAAAAAAAAAAAAH//AH//AH//AAAAAAAAAAAAAAAAAAA+ERAAMEAAAHgAAH4AAH/AAA/wAAH+AAB/AAAfAAB/AAH+AA/wAH/AAH4AAHgAAEAAAAAAAAA/ERQAPAPwAA/4AB/8ABw8ABAeAAA8AAA8AAB4AADwAAHgAAPAAAPAAAPAAAPAAAAAAAAAAAPAAAPAAAPAAAPAAABAERcARQPwAA/8AB/+AD4eADgGAHgHAHD3AGH/AOP/AOOPAOcHAOcHAOcHAOOPAOP/AHH/AHD3AHgAADwAAB8GAA/+AAf+AAH4AABBERQAPAPgAAPgAAfwAAfwAAfwAA9wAA94AA94AA44AB48AB48AB48AB/8AD/+AD/+ADweAHgeAHgPAHgPAHgPAABCERQAPD/wAD/8AD/+ADw+ADweADweADw+AD/8AD/wAD/8ADw+ADweADwPADwPADwPADwfADweAD/+AD/8AD/wAABDERQAPAH4AAf+AA/+AA+GAB8CAB4AAD4AADwAADwAADwAADwAADwAADwAAD4AAB4AAB8CAA+GAA/+AAf+AAH4AABEERQAPD/AAD/wAD/4ADx8ADw+ADweADweADweADwfADwfADwfADwfADweADweADweADw+ADx8AD/4AD/wAD/AAABFERQAPD/+AD/+AD/+ADwAADwAADwAADwAAD/8AD/8AD/8ADwAADwAADwAADwAADwAADwAADwAAD/+AD/+AD/+AABGERQAPD/+AD/+AD/+AD4AAD4AAD4AAD4AAD/8AD/8AD/8AD4AAD4AAD4AAD4AAD4AAD4AAD4AAD4AAD4AAD4AAABHERQAPAH4AAf+AA/+AB8GAB4AAD4AADwAADwAADwAADx+ADx+ADx+ADwOADwOAD4OAB4OAB8OAA/+AAf+AAH4AABIERQAPDweADweADweADweADweADweADweAD/+AD/+AD/+ADweADweADweADweADweADweADweADweADweADweAABJERQAPD/+AD/+AD/+AAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAD/+AD/+AD/+AABKERQAPAf8AAf8AAf8AAA8AAA8AAA8AAA8AAA8AAA8AAA8AAA8AAA8AAA8AAA8AAA8AAB8AHB4AH/4AH/wAB/gAABLERQAPDwPADweADw8ADx8ADz4ADzwAD3gAD/AAD/AAD/gAD/wAD7wADz4ADx4ADx8ADw8ADw+ADweADwfADwPAABMERQAPB4AAB4AAB4AAB4AAB4AAB4AAB4AAB4AAB4AAB4AAB4AAB4AAB4AAB4AAB4AAB4AAB4AAB//AB//AB//AABNERQAPHwfAHw/AH4/AH4/AH4/AH5/AH9/AH9vAHvvAHvvAHvvAHvPAHnPAHgPAHgPAHgPAHgPAHgPAHgPAHgPAABOERQAPDwOAD4OAD4OAD4OAD8OAD8OAD+OADuOADuOADnOADnOADjOADjuADj+ADh+ADh+ADg+ADg+ADg+ADgeAABPERQAPAPgAA/4AB/8AB48ADweADweADweAHweAHgfAHgfAHgfAHgfAHweADweADweADweAB48AB/8AA/4AAPgAABQERQAPD/wAD/8AD/+ADw+ADweADwfADwfADwfADweADw+AD/+AD/8AD/wADwAADwAADwAADwAADwAADwAADwAAABRERcARQPgAA/4AB/8AB48ADweADweADweAHweAHgfAHgfAHgfAHgfAHweADweADweADweAB48AB/8AA/4AAP4AAB8AAA8AAAIAABSERQAPD/gAD/4AD/8ADw+ADweADweADweADweADw8AD/8AD/wAD/wADz4ADx8ADw8ADw+ADweADwfADwPADwPgABTERQAPAfwAA/8AB/8AD4cADwEADwAADwAAD8AAD/AAB/wAAf8AAH8AAA+AAAeAAAeACAeADg+AD/8AD/4AA/gAABUERQAPH//AH//AH//AAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAABVERQAPHgeAHgeAHgeAHgeAHgeAHgeAHgeAHgeAHgeAHgeAHgeAHgeAHgeAHgeADweADweAD4+AB/8AB/4AAfwAABWERQAPHgPAHgPAHgeADweADweADweADwcABw8AB48AB48AB48AA44AA94AA94AA94AAdwAAfwAAfwAAfwAAPgAABXERQAPPAHgPAHgPAHgPAHAHAHAHHHAHPHAHPnAHPnAHPnAHvvAHtvAD9+AD9+AD4+AD4+AD4+AD4+AD4+ADweAABYERQAPHgPAHweADweAB48AB48AA94AA/wAAfwAAPgAAPgAAPgAAfwAAfwAA/4AA94AB48AD48ADweAHgfAHgPAABZERQAPPgPAHgPAHweADweAD48AB48AB94AA94AAfwAAfwAAPgAAPgAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAABaERQAPD//AD//AD//AAA/AAA+AAB8AAD8AAD4AAHwAAPgAAPgAAfAAA+AAA+AAB8AAD4AAD4AAD//AD//AD//AABbERkASwP4AAP4AAP4AAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAOAAAP4AAP4AAP4AABcERcARTgAADgAABwAABwAAA4AAA4AAAcAAAcAAAeAAAOAAAOAAAHAAAHAAADgAADgAABwAABwAAA4AAA4AAAcAAAcAAAOAAAOAABdERkASw/gAA/gAA/gAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAA/gAA/gAA/gAABeERQAPAPAAAPgAAfwAA/4AB94AB48ADweAHgPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABfEQcAFQAAAAAAAAAAAAAAAP//gP//gP//gABgERYAQh4AAA8AAAeAAAOAAAHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABhEQ8ALQ/wAB/8AB/8ABAeAAAeAAf+AB/+AD/+AH4eAHweAHweAHw+AD/+AB/+AA+eAABiERUAPzwAADwAADwAADwAADwAADwAADzwAD38AD/8AD4+AD4eADweADwPADwPADwPADweAD4eAD4+AD/8AD38ADzwAABjEQ8ALQH4AAf+AA/+AB8EAB4AAB4AADwAADwAADwAAB4AAB4AAB8EAA/+AAf+AAH4AABkERUAPwAeAAAeAAAeAAAeAAAeAAAeAAeeAB/eAD/+AD5+ADw+AHgeAHgeAHgeAHgeAHgeADw+AD5+AD/+AB/eAA+eAABlEQ8ALQPwAA/4AB/8AD4+ADweAHwPAH//AH//AH//AHgAADwAAD4GAB/+AA/+AAP4AABmERUAPwD+AAH+AAP+AAPAAAPAAAPAAD/+AD/+AD/+AAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAAPAAABnERUAPweeAB/+AB/+AD4+ADw+ADweAHgeAHgeAHgeAHweADw+AD4+AB/+AB/+AAeeAAAeAAAeABA8AB/8AB/4AA/gAABoERUAPzwAADwAADwAADwAADwAADwAADzwAD38AD/8AD48AD4+ADweADweADweADweADweADweADweADweADweADweAABpERcARQHgAAHgAAHgAAHgAAHgAAAAAAAAAAAAAB/gAB/gAB/gAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAAHgAD//AD//AD//AABqER0AVwDwAADwAADwAADwAADwAAAAAAAAAAAAAA/wAA/wAA/wAADwAADwAADwAADwAADwAADwAADwAADwAADwAADwAADwAADwAADwAAHwAAHgAD/gAD/AAD+AAABrERUAPzwAADwAADwAADwAADwAADwAADwfADw8ADx4ADzwAD/gAD/AAD/gAD/gAD7wADx4ADx4ADw8ADw+ADweADwPAABsERUAP3+AAH+AAH+AAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAfAAAPAAAP+AAH+AAD+AABtEQ8ALXccAH/+AH/+AHvPAHHPAHHHAHHHAHHHAHHHAHHHAHHHAHHHAHHHAHHHAHHHAABuEQ8ALTzwAD/8AD/8AD48AD4+ADweADweADweADweADweADweADweADweADweADweAABvEQ8ALQPgAA/4AB/8AD4+ADweADweAHgeAHgeAHgeADweADweAD4+AB/8AA/4AAPgAABwERUAPzzwAD38AD/8AD4+AD4eADweADwPADwPADwPADweAD4eAD4+AD/8AD38ADzwADwAADwAADwAADwAADwAADwAAABxERUAPw+eAB/eAD/+AD5+ADw+AHgeAHgeAHgeAHgeAHgeADw+AD5+AD/+AB/eAAeeAAAeAAAeAAAeAAAeAAAeAAAeAAByEQ8ALQ8+AA9/AA//AA/DAA+AAA8AAA8AAA8AAA8AAA8AAA8AAA8AAA8AAA8AAA8AAABzEQ8ALQfwAA/8AB/8AD4IADwAAD8AAB/wAA/4AAP8AAA8AAAeABA8AB/8AB/4AAfwAAB0ERMAOQeAAAeAAAeAAAeAAD/+AD/+AD/+AAeAAAeAAAeAAAeAAAeAAAeAAAeAAAeAAAPAAAP+AAP+AAD+AAB1EQ8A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"

# ------------------------------------------------------------------- layout
W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (26, 26, 26)
GREY = (92, 88, 80)
NAVY = (20, 33, 61)
GOLD = (198, 160, 78)
STRIP = (232, 224, 206)
WHITE = (255, 255, 255)

TITLE = "SATURDAY, 5 DECEMBER 2026"
SUBHEAD = ("Hormuz on edge  \u2022  Fort Hood execution  \u2022  Kyiv hit  "
           "\u2022  Bitcoin below $41,000  \u2022  Gambia votes with marbles")
FOOTER = ("All 50 stories first reported on Saturday 5 December 2026  "
          "\u2022  Sources: Reuters, AP, AFP, BBC, Al Jazeera")

# (section title, bar colour, [(headline, detail), ...])
SECTIONS = [
    ("UKRAINE & EUROPE", (47, 93, 138), [
        ("Russia hits Kyiv and a Dnipro dam",
         "At least 12 killed in strikes on Kyiv and Dnipro"),
        ("EU, NATO and Ukraine: set a talks date",
         "Joint call on Russia to agree a date for peace talks, without delay"),
        ("Russia summons UK and French envoys",
         "Moscow protests over an alleged fake Macron call transcript"),
        ("AfD seeks first-ever state premier",
         "Siegmund bid in Saxony-Anhalt; vote Tue, three seats short"),
        ("Belgium PM calls budget talks for Mon",
         "De Wever seeks deal to avert collapse; E10bn savings needed"),
        ("France to halve tourist visas for Russians",
         "Minister Barrot: cut phased in between 2025 and 2027"),
        ("France deports Swedish academic Malm",
         "Climate scholar held overnight in Paris, then expelled"),
        ("Paris marks 100 years since Monet died",
         "Water Lilies at the Orangerie; he died 5 Dec 1926"),
        ("WEF offers chair to Lagarde",
         "Outgoing ECB chief to start around Mar 2027"),
    ]),
    ("MIDDLE EAST", (180, 85, 45), [
        ("Iran claims US F-16 downed by friendly fire",
         "Tehran says a second US jet hit it near Hormuz; US reviewing"),
        ("Doha Forum: no exit plan for US-Iran war",
         "Araghchi: \u2018at any moment things can go out of control\u2019"),
        ("MI6 chief warns of AI and cyber risks",
         "Metreweli: expect broad cyber disruption; Russia a threat"),
        ("Saudi coalition vows decisive response",
         "Strikes on Houthis after missile and drone attacks on Riyadh"),
        ("Tanker hit off Fujairah, crew safe",
         "Indian-flagged MT Desh Viraat hit; 33 crew safe"),
        ("Iran claims seizure of US drone boat",
         "IRGC says it took a US unmanned vessel in the Strait of Hormuz"),
        ("Vance meets Qatari and Emirati officials",
         "US vice-president coordinates Iran communication channels"),
        ("Araghchi: Iran would hit US bases",
         "Tehran says it cannot strike US soil, so bases are the target"),
        ("Hezbollah launches political campaign",
         "Qassem announces campaign amid explosives-case protests"),
    ]),
    ("UNITED STATES", (31, 58, 95), [
        ("Fort Hood shooter executed by firing squad",
         "Nidal Hasan, first US military execution since 1961"),
        ("Hegseth presses $1.5tn defence budget",
         "Pentagon chief urges Congress at Reagan Forum in California"),
        ("Trump pardons Billie Holiday",
         "Posthumous pardon for the jazz singer, who died in 1959"),
        ("Chef dies after NYC subway attack",
         "Chinese immigrant chef killed; a 12-year-old among those charged"),
        ("Princeton researcher freed from ICE",
         "Chinese scholar released in Virginia after a judge\u2019s ruling"),
        ("Rockies storm threatens tornadoes",
         "Strong tornadoes and damaging winds feared across southern Plains"),
        ("Astronaut to run a marathon in space",
         "Anil Menon plans a treadmill marathon aboard the space station"),
        ("Bolton sentenced to six months",
         "Ex-Trump adviser jailed over classified files"),
        ("Trump names Waltz press secretary",
         "UN ambassador starts the job on 1 January"),
    ]),
    ("MARKETS & TECH", (31, 122, 109), [
        ("Bitcoin falls below $41,000",
         "Half its value a month ago, as encryption fears spread"),
        ("Stocks slide on AI worries",
         "S&P 500 -1.5% to 7,297; Nasdaq -2.4%; Nikkei -2.7%"),
        ("Nvidia misses 10-Q filing deadline",
         "First miss since 2006 amid Huang probe; shares -7.8% Friday"),
        ("Anthropic investor warns of AI extinction",
         "Top backer says AI could end humanity \u2018within a few years\u2019"),
        ("AI labs step up safeguards on crypto",
         "Anthropic and OpenAI act against attacks on cryptography"),
        ("Oil eases as markets fall",
         "Brent crude down 1.4% as risk appetite fades"),
        ("Jobs barely move; jobless rate 4.0%",
         "BLS: payrolls down 6,000 in November"),
        ("Cognition raises $3bn at $78bn",
         "Devin maker valued at $78bn; 14,000 Citi users"),
        ("Qwen4 and MedGemma 2 land",
         "Alibaba ships 1M-token model; Google opens MedGemma"),
    ]),
    ("ASIA & INDIA", (107, 76, 154), [
        ("China\u2019s Tianwen-2 samples an asteroid",
         "First samples from 2016 HO3; due back on Earth in late 2027"),
        ("Eight hostages killed at Reko Diq mine",
         "Gunmen storm Pakistan copper-gold camp; all seven attackers killed"),
        ("Gambia votes with marbles",
         "Barrow seeks a third term; 1.15m voters drop marbles into drums"),
        ("NZ recount confirms Labour win",
         "McAnulty keeps Wairarapa on recount; margin cut to 71"),
        ("HIV drug reaches Zambia at $40",
         "Twice-yearly lenacapavir via Global Fund"),
        ("23 migrants die off Tunisia",
         "Boat sinks; four children among the dead"),
        ("Malang bullying death shocks Indonesia",
         "High-school student's death exposes abuse"),
    ]),
    ("SPORT", (166, 43, 58), [
        ("Hadjar takes first F1 pole in Abu Dhabi",
         "Rookie tops qualifying at the season-ending Grand Prix"),
        ("Inter fight back to draw 4-4",
         "Three goals down at promoted Frosinone, champions rally"),
        ("Marchand breaks 400m medley record",
         "Douglass lowers the 50m freestyle mark twice in one day"),
        ("Fan blockade delays Man Utd kick-off",
         "Coventry match starts 95 minutes late after Carrington protest"),
        ("Tiger Woods shoots 75 in comeback",
         "Second round of the Hero World Challenge after long lay-off"),
        ("Platini sues FIFA over 2015 events",
         "Former UEFA chief seeks damages, agencies report"),
        ("Dachshunds parade in Zagreb",
         "Hundreds of dogs and owners join a Christmas parade"),
    ]),
]


# --------------------------------------------------------------------- fonts
def decode_font(blob_b64):
    """Parse the packed blob into {(bold, size): (advance, {ch: glyph})}."""
    raw = base64.b64decode(blob_b64)
    assert raw[:4] == b"FNT1", "bad font blob magic"
    nvar = raw[4]
    pos = 5
    fonts = {}
    for _ in range(nvar):
        bold, size, advance = struct.unpack(">BBB", raw[pos:pos + 3])
        pos += 3
        count = struct.unpack(">H", raw[pos:pos + 2])[0]
        pos += 2
        glyphs = {}
        for _ in range(count):
            cp, w, h, ln = struct.unpack(">HBBH", raw[pos:pos + 6])
            pos += 6
            glyphs[chr(cp)] = (w, h, raw[pos:pos + ln])
            pos += ln
        fonts[(bool(bold), size)] = (advance, glyphs)
    return fonts


# -------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def fill_rect(self, x, y, w, h, color):
        r, g, b = color
        for yy in range(y, y + h):
            base = (yy * self.w + x) * 3
            for xx in range(w):
                o = base + xx * 3
                self.buf[o] = r
                self.buf[o + 1] = g
                self.buf[o + 2] = b

    def blit_text(self, text, x, y, font, color):
        """Draw text with its top-left corner at (x, y)."""
        advance, glyphs = font
        r, g, b = color
        cx = x
        for ch in text:
            glyph = glyphs.get(ch)
            if glyph is None:
                cx += advance
                continue
            w, h, data = glyph
            row_bytes = (w + 7) // 8
            for gy in range(h):
                row = data[gy * row_bytes:(gy + 1) * row_bytes]
                for gx in range(w):
                    if row[gx // 8] & (0x80 >> (gx % 8)):
                        px, py = cx + gx, y + gy
                        if 0 <= px < self.w and 0 <= py < self.h:
                            o = (py * self.w + px) * 3
                            self.buf[o] = r
                            self.buf[o + 1] = g
                            self.buf[o + 2] = b
            cx += advance

    def text_width(self, text, font):
        return len(text) * font[0]


def fit_line(text, font, max_px):
    """Truncate text with an ellipsis so it fits in max_px, at a word edge."""
    if len(text) * font[0] <= max_px:
        return text
    ellipsis = "\u2026"
    budget = max_px // font[0] - 1  # chars that fit beside the ellipsis
    if budget <= 0:
        return ellipsis
    cut = text[:budget]
    if " " in cut:
        cut = cut[:cut.rfind(" ")].rstrip()
    return cut + ellipsis


# ----------------------------------------------------------------------- png
def write_png(canvas, path):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.buf[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# -------------------------------------------------------------------- drawing
def draw_page(fonts):
    c = Canvas(W, H, PAPER)
    f_title = fonts[(True, 28)]
    f_section = fonts[(True, 14)]
    f_sub = fonts[(False, 13)]
    f_head = fonts[(True, 11)]
    f_body = fonts[(False, 11)]
    f_foot = fonts[(False, 10)]

    # Masthead.
    c.fill_rect(0, 0, W, 66, NAVY)
    c.blit_text(TITLE, 16, 19, f_title, WHITE)
    right = "50 STORIES \u2022 ONE DAY"
    c.blit_text(right, W - 16 - c.text_width(right, f_section), 24, f_section, GOLD)
    c.fill_rect(0, 66, W, 3, GOLD)

    # Sub-headline strip.
    c.fill_rect(0, 69, W, 27, STRIP)
    c.blit_text(fit_line(SUBHEAD, f_sub, W - 32), 16, 76, f_sub, INK)

    # Six sections, two columns by three rows.
    col_x = [12, 518]
    row_y = [102, 404, 706]
    col_w, row_h = 494, 294
    for i, (name, colour, stories) in enumerate(SECTIONS):
        x = col_x[i % 2]
        y = row_y[i // 2]
        c.fill_rect(x, y, col_w, 26, colour)
        label = "%s  \u2022  %d STORIES" % (name, len(stories))
        c.blit_text(label, x + 10, y + 6, f_section, WHITE)
        sy = y + 36
        for headline, detail in stories:
            c.fill_rect(x + 3, sy + 4, 5, 5, colour)
            c.blit_text(fit_line(headline, f_head, col_w - 26), x + 14, sy, f_head, INK)
            c.blit_text(fit_line(detail, f_body, col_w - 26), x + 14, sy + 13, f_body, GREY)
            sy += 28

    # Footer.
    fw = c.text_width(FOOTER, f_foot)
    c.blit_text(FOOTER, (W - fw) // 2, 1006, f_foot, GREY)
    return c


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    out_dir = os.path.dirname(out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    fonts = decode_font(FONT_BLOB)
    canvas = draw_page(fonts)
    write_png(canvas, out)
    print("wrote %s (%d bytes)" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    main()
