import re
from itertools import groupby, islice

RE_BRACKET_NEEDS_LSTRIP = re.compile(r'\s+([(\[{])')
RE_BRACKET_NEEDS_RSTRIP = re.compile(r'([)\]}])\s+')
RE_RELATION = re.compile(r'\s*([<>:!=]=|=|<|>)\s*')
RE_FORMULA_AN = re.compile(r'^(?:empirical:\s*)?a\s*\(\s*n\s*\)\s*=\s*', flags=re.IGNORECASE)
RE_FORMULA_REC = re.compile(r'^recurrence:?\s*', flags=re.IGNORECASE)
RE_FORMULA_GF = re.compile(r'^g\.f\.\s*:?\s*', flags=re.IGNORECASE)
RE_FORMULA_EGF = re.compile(r'^e\.g\.f\.\s*:?\s*', flags=re.IGNORECASE)
RE_FORMULA_DGF = re.compile(
    r'^d(?:\.|irichlet)\s*g\.f\.\s*:?\s*', flags=re.IGNORECASE)
RE_AUTHOR_DATE_IN_THE_END = re.compile(
    r'-\s*_(?P<author>(?:[A-Za-z.\-]+?\s*)+?)_,?\s*(?P<date>(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d+\s+\d+)')


class CommandGenerator:
    def __init__(self, _id: str, seq_detail: dict) -> None:
        if int(_id.removeprefix('A')) != seq_detail['number']:
            raise RuntimeError(
                f"ID match error. ID input = {_id}, ID in seq_detail = {seq_detail['number']}")

        self.id: str = _id
        self.offset: str = seq_detail.get('offset', '')
        self.name: str = seq_detail.get('name', '')

        terms = [int(i) for i in seq_detail['data'].split(',')]
        self.cnt0 = 0
        while self.cnt0 < len(terms) and terms[self.cnt0] == 0:
            self.cnt0 += 1
        start = self.cnt0
        while start < len(terms) and terms[start] == 1:
            start += 1
        self.cnt1 = start - self.cnt0
        self.data = terms[start:]

        self.formula: list[str] = []
        self.formula_an: list[str] = []
        self.formula_rec: list[str] = []
        self.formula_gf: list[str] = []
        self.formula_egf: list[str] = []
        self.formula_dgf: list[str] = []

        for now_formula in [i.strip() for i in seq_detail['formula']]:
            now_formula = re.sub(RE_AUTHOR_DATE_IN_THE_END, '', now_formula)
            if re.search(RE_FORMULA_AN, now_formula):
                self.formula_an.append(re.sub(RE_FORMULA_AN, '', now_formula))
                continue
            if re.search(RE_FORMULA_REC, now_formula):
                self.formula_rec.append(
                    re.sub(RE_FORMULA_REC, '', now_formula))
                continue
            if re.search(RE_FORMULA_GF, now_formula):
                self.formula_gf.append(re.sub(RE_FORMULA_GF, '', now_formula))
                continue
            if re.search(RE_FORMULA_EGF, now_formula):
                self.formula_egf.append(
                    re.sub(RE_FORMULA_EGF, '', now_formula))
                continue
            if re.search(RE_FORMULA_DGF, now_formula):
                self.formula_dgf.append(
                    re.sub(RE_FORMULA_DGF, '', now_formula))
                continue
            self.formula.append(now_formula)

    def __lt__(self, rhs) -> bool:
        if self.data != rhs.data:
            return self.data < rhs.data
        if self.cnt1 != rhs.cnt1:
            return self.cnt1 < rhs.cnt1
        if self.cnt0 != rhs.cnt0:
            return self.cnt0 < rhs.cnt0
        return self.id < rhs.id

    @staticmethod
    def __plain_text(formula: str) -> str:
        def __f(__s: str) -> str:
            return ''.join(rf'\{ch}' if ch in r'#$%{}_&' else r'\;' if ch == ' ' else ch for ch in __s.strip())

        formula = re.sub(RE_BRACKET_NEEDS_LSTRIP,
                         lambda x: x.group(1), formula)
        formula = re.sub(RE_BRACKET_NEEDS_RSTRIP,
                         lambda x: x.group(1), formula)
        formula = re.sub(RE_RELATION, lambda x: f' {x.group(1)} ', formula)

        return ' '.join(filter(lambda x: x, r' \^{} '.join(r' \~{} '.join(
            r' \(\backslash\) '.join(rf' \seqsplit{{{__f(part3)}}} ' for part3 in part2.split('\\')) for part2 in
            part1.split('~')) for part1 in formula.split('^')).split()))

    def terms(self) -> str:
        groups = []
        if self.cnt0 or self.cnt1:
            groups.append(f"{{{self.cnt0 or ''},{self.cnt1 or ''}}}")
        for term, run in islice(groupby(self.data), 10):
            count = sum(1 for _ in run)
            groups.append(f'{term}:{count}' if count > 1 else str(term))
        return ','.join(groups)

    def formula_groups(self):
        return (
            (r'\ddagger', '‡', self.formula_an),
            (r'\circlearrowleft', '↺', self.formula_rec),
            (r'\flat', '♭', self.formula_gf),
            (r'\natural', '♮', self.formula_egf),
            (r'\diamond', '⋄', self.formula_dgf),
            (r'\dagger', '†', self.formula),
        )

    def typst_entry(self) -> dict:
        # Pass strings as JSON data, never as executable Typst markup.
        return {
            'id': self.id, 'offset': self.offset, 'terms': self.terms(), 'name': self.name,
            'formulas': [(symbol, formula) for _, symbol, group in self.formula_groups()
                         for formula in group],
        }

    def str_tex(self) -> str:
        terms = self.terms().replace('{', r'\{').replace('}', r'\}')
        return ' '.join([rf'\textbf{{{self.id}}}\index{{{self.id}}}' + (rf'\(\langle {self.offset}\rangle\)' if self.offset else ''),
                         rf'{{\ttfamily \seqsplit{{{terms}}}}}',
                         rf'\textit{{{self.__plain_text(self.name)}}}'] +
                        [rf'\({marker}\) {self.__plain_text(i)}'
                         for marker, _, group in self.formula_groups() for i in group] +
                        [rf'\href{{\oeis {self.id}/}}{{\P}}'])
