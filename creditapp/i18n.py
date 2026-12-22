"""English and Bahasa Melayu for the web pages.

English is the source language: every string a visitor sees is written in English in the templates
or the code, and `creditapp/lang_ms.py` maps each one to Malay. A string with no Malay entry falls
back to English, and tests/test_i18n.py fails if any string is missing, so nothing slips through.

Text built by the engine (habit levels, months late, reasons) and by the validator (error messages)
follows a few fixed patterns, which `phrase` and `error` translate. The JSON API stays in English.
"""
import re

from markupsafe import Markup

from .lang_ms import MS
from .pro import PRO

LANGS = {"en": "English", "ms": "Bahasa Melayu"}
DEFAULT = "en"
TABLES = {"en": {}, "ms": MS}


def word(level, text):
    """The English source for `text` at a reading level: professional wording swaps in industry
    terms (creditapp/pro.py); simple wording is the text as written."""
    return PRO.get(text, text) if level == "pro" else text


def tr(lang, text, **values):
    """Plain-text translation of `text`, with {placeholders} filled in."""
    s = TABLES.get(lang, {}).get(text, text)
    return s.format(**values) if values else s


def t(lang, text, **values):
    """Translation for templates. The strings are our own, so they may hold HTML; values are escaped
    unless they are already safe (like the hint() macro's output)."""
    s = Markup(TABLES.get(lang, {}).get(text, text))
    return s.format(**values) if values else s


# ------------------------------------------------------------- engine text: levels, values, reasons
# Malay patterns for the English the engine writes: tried in order, first match wins.
_MS_PATTERNS = [
    (re.compile(r"^(\d+) months? late$"), r"lewat \1 bulan"),
    (re.compile(r"^(\d+) months?$"), r"\1 bulan"),
    (re.compile(r"^(.+) \(nothing paid\)$"), r"\1 (tiada bayaran)"),
    (re.compile(r"^above (.+), up to (.+)$"), r"melebihi \1, sehingga \2"),
    (re.compile(r"^up to (.+)$"), r"sehingga \1"),
    (re.compile(r"^above (.+)$"), r"melebihi \1"),
    (re.compile(r"^(.+) to (.+)$"), r"\1 hingga \2"),
]


def phrase(lang, text):
    """A habit level or value from the engine ('1 month late', 'up to RM3.8k') in `lang`."""
    if lang != "ms":
        return text
    if text in MS:
        return MS[text]
    for pattern, repl in _MS_PATTERNS:
        if pattern.match(text):
            return pattern.sub(repl, text)
    return text


def label(lang, text):
    """A field or habit name; field names like 'Bill amount, month 2' are translated part by part."""
    if lang != "ms":
        return text
    return ", ".join(MS.get(part, part) for part in text.split(", "))


def localise_result(result, lang):
    """A copy of engine.score()'s result with every word in `lang` (numbers and decisions unchanged)."""
    if lang != "ms":
        return result
    attributes = [dict(a, label=label(lang, a["label"]), bin=phrase(lang, a["bin"]),
                       value_text=phrase(lang, a["value_text"])) for a in result["attributes"]]
    ranked = sorted((a for a in attributes if a["points_lost"] > 0), key=lambda a: -a["points_lost"])
    return dict(result, attributes=attributes,
                reasons=[f"{a['label']}: {a['bin']}" for a in ranked[:len(result["reasons"])]])


# ------------------------------------------------------------- validator and upload messages
_MS_ERRORS = [
    (re.compile(r"^(.+) is required\.$"), "{0} wajib diisi."),
    (re.compile(r"^(.+) must be a whole number\.$"), "{0} mesti nombor bulat."),
    (re.compile(r"^(.+) must be a number\.$"), "{0} mesti nombor."),
    (re.compile(r"^(.+) must be between (.+) and (.+)\.$"), "{0} mesti antara {1} hingga {2}."),
]
_MS_FILE_ERRORS = [
    (re.compile(r"^Missing columns?: (.+)\.$"), "Lajur tiada dalam fail: {0}."),
    (re.compile(r"^Too many rows: the limit is (.+) customers per file\.$"), "Terlalu banyak baris: had ialah {0} pelanggan setiap fail."),
    (re.compile(r"^No valid customer rows were found\. First problem: Row (\d+): (.+)$"),
     "Tiada baris pelanggan yang sah. Masalah pertama: Baris {0}: {1}"),
]


def error(lang, message):
    """A validation or upload error message in `lang`."""
    if lang != "ms":
        return message
    if message in MS:
        return MS[message]
    m = re.match(r"^Row (\d+): (.+)$", message)
    if m:
        return f"Baris {m[1]}: {error(lang, m[2])}"
    for pattern, template in _MS_ERRORS:
        m = pattern.match(message)
        if m:
            return template.format(label(lang, m[1]), *m.groups()[1:])
    for pattern, template in _MS_FILE_ERRORS:
        m = pattern.match(message)
        if m:
            parts = list(m.groups())
            if len(parts) == 2:
                parts[1] = error(lang, parts[1])
            return template.format(*parts)
    return message
