#!/usr/bin/env python3
"""Copy the abstract of paper/k2/main.tex into the "description" field of .zenodo.json.

Zenodo renders the description as HTML and typesets $...$ with MathJax, so the math is
kept as LaTeX and only the text markup is converted. Run before tagging a release:
    python3 paper/k2/tools/sync_zenodo_abstract.py
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TEX = ROOT / 'paper/k2/main.tex'
ZEN = ROOT / '.zenodo.json'


SHARED = ('theorem', 'corollary', 'proposition', 'lemma', 'definition', 'remark')


def labels(tex):
    """Numbers of \\label{}s in theorem-like environments: these share one counter,
    reset per section (\\newtheorem{theorem}{Theorem}[section]). Starred envs are unnumbered."""
    body = tex[tex.index('\\begin{document}'):]
    tok = re.compile(r'\\(section)\*?\{|\\begin\{(%s)\}|\\label\{([^}]*)\}' % '|'.join(SHARED))
    sec = cnt = 0; cur = None; refs = {}
    for m in tok.finditer(body):
        if m.group(1):
            if not m.group(0).startswith('\\section*'):
                sec += 1; cnt = 0
            cur = None
        elif m.group(2):
            cnt += 1; cur = '%d.%d' % (sec, cnt)
        elif cur:
            refs.setdefault(m.group(3), cur); cur = None
    return refs


def brace_macro(s, name, open_, close):
    """Replace \\name{...} (balanced braces, may contain math) by open_ ... close."""
    key = '\\' + name + '{'
    while True:
        i = s.find(key)
        if i < 0:
            return s
        j = i + len(key); d = 1
        while d:
            d += {'{': 1, '}': -1}.get(s[j], 0); j += 1
        s = s[:i] + open_ + s[i + len(key):j - 1] + close + s[j:]


def split_math(s):
    """Yield (is_math, chunk) for $...$ segments."""
    parts = re.split(r'(\$[^$]*\$)', s)
    for p in parts:
        if p:
            yield p.startswith('$'), p


def text_markup(s, refs):
    s = s.replace('\\-', '')
    s = re.sub(r'\\ref\{([^}]*)\}', lambda m: refs.get(m.group(1), '?'), s)
    s = s.replace('~', ' ').replace('---', '—').replace('--', '–')
    s = s.replace("\\`a", 'à').replace('\\`{a}', 'à')
    # \code{...} may contain \_ ; handle innermost braces only
    s = s.replace('\\_', '_')
    s = re.sub(r'\\(medskip|noindent|smallskip|bigskip)\b', '', s)
    s = s.replace('\\\\', '<br>')
    return s


def convert(body, refs):
    body = body.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')  # math too: MathJax reads text
    body = re.sub(r'\\code\{([^{}]*)\}', lambda m: '<code>' + m.group(1).replace('\\_', '_').replace('\\-', '') + '</code>', body)
    body = brace_macro(body, 'textbf', '<strong>', '</strong>')
    body = brace_macro(body, 'emph', '<em>', '</em>')
    out = ''.join(c if m else text_markup(c, refs) for m, c in split_math(body))
    out = re.sub(r'\\begin\{enumerate\}(\[[^\]]*\])?', '</p><ol>', out)
    out = out.replace('\\end{enumerate}', '</ol><p>')
    out = re.sub(r'\s*\\item\s*', '<li>', out)
    out = re.sub(r'(<li>.*?)(?=<li>|</ol>)', lambda m: m.group(1).strip() + '</li>', out, flags=re.S)
    paras = [p.strip() for p in re.split(r'\n\s*\n', out)]
    html = ''.join('<p>' + ' '.join(p.split()) + '</p>' for p in paras if p)
    html = re.sub(r'<p>\s*</p>', '', html)
    left = re.findall(r'(?<!\$)\\[A-Za-z]+(?![^$]*\$)', re.sub(r'\$[^$]*\$', '', html))
    if left:
        sys.exit('unconverted macros outside math: %s' % sorted(set(left)))
    return html


def main():
    tex = TEX.read_text()
    m = re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}', tex, re.S)
    html = convert(m.group(1), labels(tex))
    z = json.loads(ZEN.read_text())
    z['description'] = html
    ZEN.write_text(json.dumps(z, ensure_ascii=False, indent=2) + '\n')
    print(html)


if __name__ == '__main__':
    main()
