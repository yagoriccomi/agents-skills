"""Converte o e-mail .md (tabelas, listas, negrito) em HTML com estilos inline.
Uso: python md_para_html.py "caminho/E-mail.md"  -> gera o .html ao lado.
Depois: abrir o .html no navegador, Ctrl+A, Ctrl+C e colar no corpo do e-mail."""
import re, html, sys, pathlib
src_path = pathlib.Path(sys.argv[1])
lines = src_path.read_text(encoding="utf-8").split("\n")
P = 'style="font-family:Calibri,Arial,sans-serif;font-size:11pt;margin:0 0 10px 0;"'
TD = 'style="border:1px solid #bfbfbf;padding:4px 8px;font-family:Calibri,Arial,sans-serif;font-size:11pt;"'
TH = TD[:-1] + 'background:#f2f2f2;text-align:left;"'
def inline(t):
    t = html.escape(t, quote=False)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
out, i = [], 0
while i < len(lines):
    l = lines[i]
    if l.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            rows.append([c.strip() for c in lines[i].strip("|").split("|")]); i += 1
        rows = [r for r in rows if not all(re.fullmatch(r"-+", c) for c in r)]
        t = ['<table cellspacing="0" cellpadding="0" style="border-collapse:collapse;margin:0 0 12px 0;">']
        for k, r in enumerate(rows):
            tag, st = ("th", TH) if k == 0 else ("td", TD)
            t.append("<tr>" + "".join(f"<{tag} {st}>{inline(c)}</{tag}>" for c in r) + "</tr>")
        t.append("</table>"); out.append("\n".join(t)); continue
    if re.match(r"^\d+\. ", l):
        items = []
        while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
            items.append(re.sub(r"^\d+\. ", "", lines[i])); i += 1
        out.append('<ol style="margin:0 0 10px 20px;padding:0;">' + "".join(f"<li {P}>{inline(x)}</li>" for x in items) + "</ol>"); continue
    if l.startswith("- "):
        items = []
        while i < len(lines) and lines[i].startswith("- "):
            items.append(lines[i][2:]); i += 1
        out.append('<ul style="margin:0 0 10px 20px;padding:0;">' + "".join(f"<li {P}>{inline(x)}</li>" for x in items) + "</ul>"); continue
    if l.strip():
        out.append(f"<p {P}>{inline(l)}</p>")
    i += 1
doc = f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(src_path.stem)}</title></head><body style="background:#fff;max-width:800px;">' + "\n".join(out) + "</body></html>"
dst = src_path.with_suffix(".html")
dst.write_text(doc, encoding="utf-8")
print(dst)
