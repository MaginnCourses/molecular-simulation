#!/usr/bin/env python3
"""Convert a 2022 LaTeX source chapter to a Quarto-ready markdown fragment.

Wraps pandoc for the bulk LaTeX-to-Markdown translation (see DECISIONS.md,
decision 4a), then applies the project-specific cleanup pandoc doesn't know
about:

- Figure blocks become Quarto's native ![]() syntax.
- Label/cross-reference syntax follows decision 4e (fig:foo -> #fig-foo,
  @fig-foo; same for eq: and sec:).
- Equation/eqnarray environments: pandoc does NOT extract \\label{} from
  these the way it does for figures - it dumps the whole environment as an
  opaque raw math blob with the label uselessly stuck inside. This script
  extracts the label and rewrites to Quarto's `$$...$$ {#eq-xxx}` form.
- Old plain-TeX \\cases{A,&cond\\cr B,&cond} becomes amsmath's
  \\begin{cases}...\\end{cases}, which MathJax and LaTeX both render
  correctly (pandoc's own math parser doesn't understand \\cases, which is
  what causes the label-extraction problem above for those equations).
- Bold-symbol macros ({\\bf r}, \\boldrho, etc.) are substituted via a
  per-chapter lookup table passed in by the caller (decision 4d's ~30-symbol
  table; there's no way to auto-detect vector vs. tensor/matrix meaning).

Usage: convert_chapter.py <source.tex> [--figures-dir figures]
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict

# fig:foo -> fig-foo, eq:bar -> eq-bar, sec:baz -> sec-baz (decision 4e).
LABEL_PREFIX_MAP = {"fig": "fig", "eq": "eq", "sec": "sec"}

# [ \t]* before \end{...} matters: inside a numbered list item, pandoc
# indents continuation lines, so the closing tag isn't at column 0.
EQUATION_BLOCK_RE = re.compile(
    r"\$\$\\begin\{(equation|eqnarray)\}\n(.*?)\n[ \t]*\\end\{\1\}\$\$", re.DOTALL
)
LABEL_LINE_RE = re.compile(r"\n?\\label\{([a-zA-Z]+:[a-zA-Z0-9_-]+)\}")

# Old plain-TeX \cases{A,&cond\cr B,&cond} -> amsmath \begin{cases}...\end{cases}.
CASES_START = r"\cases{"

# style="(width|height):X" - \includegraphics[height=...] is just as common
# as [width=...] in the source notes.
FIGURE_BLOCK_RE = re.compile(
    r'<figure(?:\s+id="([^"]+)")?[^>]*>\s*'
    r'(?:<div class="center">\s*)?'
    r'<img src="([^"]+)"(?:\s+style="(width|height):([^"]+)")?\s*/>\s*'
    r"(?:</div>\s*)?"
    r"<figcaption>(.*?)</figcaption>\s*"
    r"</figure>",
    re.DOTALL,
)

# The trailing \]+ (not just \]) matters: pandoc represents an equation
# ref's link text as e.g. "[\[eq:mci1\]]" (escaped brackets as literal
# display text, inside the real link brackets) - figure refs don't have
# this extra escaped pair, but equation refs always do.
CROSSREF_RE = re.compile(
    r'\[[^\]]+\]+\(#([a-zA-Z]+:[a-zA-Z0-9_-]+)\)'
    r'\{reference-type="ref"\s+reference="[^"]+"\}'
)

# Quarto's @fig-x / @eq-x / @sec-x crossrefs already render as "Figure N" /
# "Equation N" / "Section N". The 2022 notes write that word by hand before
# \ref{}, which would otherwise duplicate it (e.g. "Figure Figure 1").
LEADING_LABEL_WORD_RE = re.compile(
    r"\b(?:Figure|Fig\.|Equation|Eq\.|Section|Sec\.)\s+$", re.IGNORECASE
)


def run_pandoc(tex_path: Path) -> str:
    result = subprocess.run(
        ["pandoc", "-f", "latex", "-t", "markdown", str(tex_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def quarto_label(raw_label: str) -> str:
    prefix, _, rest = raw_label.partition(":")
    prefix = LABEL_PREFIX_MAP.get(prefix, prefix)
    rest = re.sub(r"[^a-zA-Z0-9]+", "-", rest).strip("-")
    return f"{prefix}-{rest}"


def convert_figure_blocks(md: str, figures_dir: str) -> str:
    def replace(match: re.Match) -> str:
        raw_label, src, dimension, size, caption = match.groups()
        caption = " ".join(caption.split())
        attrs = []
        if raw_label:
            attrs.append(f"#{quarto_label(raw_label)}")
        if dimension:
            attrs.append(f'{dimension}="{size}"')
        attr_str = "{" + " ".join(attrs) + "}" if attrs else ""
        return f"![{caption}]({figures_dir}/{Path(src).name}){attr_str}"

    return FIGURE_BLOCK_RE.sub(replace, md)


def convert_crossrefs(md: str) -> str:
    out = []
    pos = 0
    for match in CROSSREF_RE.finditer(md):
        before = md[pos : match.start()]
        before = LEADING_LABEL_WORD_RE.sub("", before)
        out.append(before)
        out.append(f"@{quarto_label(match.group(1))}")
        pos = match.end()
    out.append(md[pos:])
    return "".join(out)


def _find_matching_brace(s: str, open_pos: int) -> int:
    depth = 0
    for i in range(open_pos, len(s)):
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    raise ValueError(f"unbalanced braces starting at {open_pos}")


def convert_cases(md: str) -> str:
    out = []
    pos = 0
    while True:
        idx = md.find(CASES_START, pos)
        if idx == -1:
            out.append(md[pos:])
            break
        out.append(md[pos:idx])
        open_brace = idx + len(r"\cases")
        close_brace = _find_matching_brace(md, open_brace)
        content = md[open_brace + 1 : close_brace]
        # \cases always sits inside an outer $$...$$ block (equation/eqnarray),
        # so any $...$ inline-math delimiters in its rows are now nested
        # inside already-active math - invalid, would show as literal $ signs.
        content = content.replace("$", "")
        rows = [r.strip() for r in content.split(r"\cr") if r.strip()]
        rows = [row.replace("&", " & ") for row in rows]
        body = " \\\\\n".join(rows)
        out.append("\\begin{cases}\n" + body + "\n\\end{cases}")
        pos = close_brace + 1
    return "".join(out)


def convert_equation_labels(md: str) -> str:
    def replace(match: re.Match) -> str:
        content = match.group(2)
        label_match = LABEL_LINE_RE.search(content)
        content = LABEL_LINE_RE.sub("", content).strip()
        if label_match:
            label = quarto_label(label_match.group(1))
            return f"$$\n{content}\n$$ {{#{label}}}"
        return f"$$\n{content}\n$$"

    return EQUATION_BLOCK_RE.sub(replace, md)


def convert_bold_macros(md: str, mapping: Dict[str, str]) -> str:
    """mapping: bare symbol (e.g. 'r', r'\\Gamma') -> macro call (e.g. r'\\vect{r}').

    Per decision 4d, this table is per-chapter and reviewed by Ed - there's
    no way to auto-detect whether a bold symbol means a vector or a
    tensor/matrix.
    """
    for symbol, replacement in mapping.items():
        # Inner braces must come as a pair. With independent optional
        # braces, "\ddot{{\bf r}}" matched "{\bf r}}" and swallowed the
        # closing brace of \ddot, leaving unbalanced math.
        sym = re.escape(symbol)
        pattern = re.compile(
            r"\{\\bf\s*(?:\{\s*" + sym + r"\s*\}|" + sym + r")\s*\}"
        )
        md = pattern.sub(lambda m, r=replacement: r, md)
    return md


# \begin{center}...\end{center} wrapping a \begin{verbatim} code snippet
# becomes a pandoc "::: center" div, not a proper code block - fenced as
# plain prose font, not monospace. Scoped to this one pattern for now;
# a non-code ::: center block would need different handling if one turns
# up in a later chapter.
CENTER_DIV_RE = re.compile(r"::: center\n(.*?)\n:::\n", re.DOTALL)

# When a figure caption contains inline math, pandoc sometimes fully
# renders it as HTML (unicode Greek + <em>/<sub>) instead of keeping it as
# $...$ - inconsistent with how math survives everywhere else in the
# document. Converts it back.
# \s+ (not a literal space) after <span matters: pandoc's ~80-column line
# wrapping can insert a line break right there.
MATH_SPAN_RE = re.compile(r'<span\s+class="math inline">(.*?)</span>', re.DOTALL)
GREEK_UNICODE_TO_LATEX = {
    "π": r"\pi", "ζ": r"\zeta", "α": r"\alpha", "β": r"\beta", "γ": r"\gamma",
    "δ": r"\delta", "ε": r"\epsilon", "θ": r"\theta", "λ": r"\lambda",
    "μ": r"\mu", "ρ": r"\rho", "σ": r"\sigma", "τ": r"\tau", "φ": r"\phi",
    "ω": r"\omega", "Γ": r"\Gamma", "Δ": r"\Delta", "Θ": r"\Theta",
    "Λ": r"\Lambda", "Π": r"\Pi", "Σ": r"\Sigma", "Φ": r"\Phi", "Ω": r"\Omega",
}  # fmt: skip

CAL_LETTER_RE = re.compile(r"\{\\cal\s+([A-Za-z])\}")


def convert_math_spans(md: str) -> str:
    def replace(match: re.Match) -> str:
        inner = match.group(1)
        inner = re.sub(r"<sub>(.*?)</sub>", r"_{\1}", inner)
        inner = re.sub(r"<sup>(.*?)</sup>", r"^{\1}", inner)
        inner = re.sub(r"</?em>", "", inner)
        for uni, latex in GREEK_UNICODE_TO_LATEX.items():
            inner = inner.replace(uni, latex + " ")
        return f"${inner.strip()}$"

    return MATH_SPAN_RE.sub(replace, md)


def convert_verbatim_center(md: str) -> str:
    return CENTER_DIV_RE.sub(lambda m: f"```\n{m.group(1)}\n```\n", md)


def convert_cal_letters(md: str) -> str:
    """{\\cal V} -> \\mathcal{V}: same deprecated plain-TeX font-switching
    command as {\\cal O} in the Introduction chapter, modernized the same
    way there. Not a decision-4d semantic macro (that's for bold symbols) -
    just a syntax update, same rendered result either way.
    """
    # After _ or ^, the braces must stay: "_{\cal N}" -> "_{\mathcal{N}}".
    # "_\mathcal{N}" works in MathJax but is an error in LaTeX.
    md = re.sub(r"([_^])\{\\cal\s+([A-Za-z])\}",
                lambda m: f"{m.group(1)}{{\\mathcal{{{m.group(2)}}}}}", md)
    return CAL_LETTER_RE.sub(lambda m: f"\\mathcal{{{m.group(1)}}}", md)


def convert_custom_macros(md: str, mapping: Dict[str, str]) -> str:
    """Direct replacement for Ed's own preamble macros (\\boldrho, \\boldpi,
    \\boldPsi - defined in notes.tex, not in this chapter's own source, so
    pandoc has no idea what they mean when a chapter is converted standalone).
    mapping: raw macro (e.g. r'\\boldrho') -> replacement (e.g. r'\\vect{\\rho}').
    """
    for macro, replacement in mapping.items():
        md = md.replace(macro, replacement)
    return md


def convert(
    tex_path: Path,
    figures_dir: str = "figures",
    bold_macros: Dict[str, str] = None,
    custom_macros: Dict[str, str] = None,
) -> str:
    md = run_pandoc(tex_path)
    md = convert_cases(md)
    md = convert_verbatim_center(md)
    md = convert_cal_letters(md)
    md = convert_math_spans(md)
    md = convert_equation_labels(md)
    md = convert_figure_blocks(md, figures_dir)
    md = convert_crossrefs(md)
    if bold_macros:
        md = convert_bold_macros(md, bold_macros)
    if custom_macros:
        md = convert_custom_macros(md, custom_macros)
    return md


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="source .tex file")
    parser.add_argument("--figures-dir", default="figures")
    args = parser.parse_args()
    sys.stdout.write(convert(args.source, args.figures_dir))


if __name__ == "__main__":
    main()
