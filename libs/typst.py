"""Reuse the translations in the project's oeisguide and oeisrtlguide environments."""

import json
import re
import shutil
from pathlib import Path

import click
from libs.CommandGenerator import CommandGenerator


# Only the guide's small vocabulary is supported. Sequence data never passes
# through this conversion, and TeX preambles and font settings are ignored.
MACROS = {
    'oeistranslationwarning': 'translation-warning',
    'oeissource': 'source-link()',
    'paragraph': 'section',
    'oeiskeys': 'keys',
    'oeisexamples': 'examples()',
    'oeisformat': 'entry-format',
    'oeiscompression': 'compression()',
    'oeisformulas': 'formulas()',
    'oeiscredits': 'credits',
    'oeismark': 'oeis-mark()',
    'oeislatin': 'latin',
    'LRE': 'latin',
    'texttt': 'mono',
    'textbf': 'strong',
}


def guide_source(path: Path) -> str:
    lang = path.stem.removeprefix('oeis-pdf-')
    guide = re.search(r'\\begin\{(oeis(?:rtl)?guide)\}\{([^{}]*)\}(.*?)\\end\{\1\}',
                      path.read_text(encoding='utf-8-sig'), re.DOTALL)
    if not guide:
        raise ValueError(f'Missing OEIS guide in {path}')
    environment, index_title, body = guide.groups()

    def convert(match: re.Match) -> str:
        if expr := match['math']:
            return '$' + expr + '$'
        if macro := match['macro']:
            if macro not in MACROS:
                raise ValueError(f'Unsupported guide command in {path}: {macro}')
            return '#' + MACROS[macro]
        char = match[0]
        return {'{': '[', '}': ']'}.get(char, '\\' + char)

    # The Thai guide sets XeTeX's line breaking locale inside the environment.
    body = re.sub(r'(?m)^\\XeTeXlinebreaklocale "[^"]+"\s*', '', body)
    # Typst content arguments must immediately follow the function or preceding argument.
    body = re.sub(r'(\\oeis(?:keys|credits)|\})\s+(?=\{)', r'\1', body)
    body = re.sub(r'\\\((?P<math>[ab01]|c_[01])\\\)|\\(?P<macro>[A-Za-z]+)(?:\{\})?|[{}\\#*_@$<>~\[\]]',
                  convert, body)
    rtl = 'true' if environment == 'oeisrtlguide' else 'false'
    return (f'#import "oeis.typ": *\n'
            f'#show: book.with("{lang}", {json.dumps(index_title, ensure_ascii=False)}, is-rtl: {rtl})\n'
            f'{body}')


def write_typst(out: Path, commands: list[CommandGenerator]) -> None:
    root = Path(__file__).resolve().parents[1]
    # A custom output folder should also compile as a standalone Typst project.
    if not (out / 'oeis.typ').exists():
        shutil.copyfile(root / 'typst' / 'oeis.typ', out / 'oeis.typ')
    for path in (root / 'tex').glob('oeis-pdf-*.tex'):
        source = guide_source(path)
        with click.open_file(out / path.with_suffix('.typ').name, 'w', encoding='utf-8', atomic=True) as output:
            output.write(source)

    with click.open_file(out / 'oeis.json', 'w', encoding='utf-8', atomic=True) as output:
        json.dump([command.typst_entry() for command in commands], output, ensure_ascii=False)
