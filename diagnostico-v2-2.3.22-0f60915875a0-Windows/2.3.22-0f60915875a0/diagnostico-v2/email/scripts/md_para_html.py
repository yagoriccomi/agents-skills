"""Converte o e-mail .md (tabelas, listas, negrito) em HTML com estilos inline.
Uso (e-mail FINAL, validação obrigatória):
    python md_para_html.py "E-mail.md" --pacote "<versão do diagnóstico>" [--termo "<candidato.xlsm>" --montagem "<montagem.json>"]
  Só gera o .html se conferir_comunicacao.py terminar sem falhas (faixa de cobertura, estimativas, Termo).
Uso (rascunho, NÃO enviar): python md_para_html.py "E-mail.md" --rascunho  -> o HTML sai com faixa "RASCUNHO NÃO CONFERIDO".
Depois: abrir o .html no navegador, Ctrl+A, Ctrl+C e colar no corpo do e-mail."""
import argparse, re, html, sys, pathlib
try:  # saída em UTF-8 mesmo com python -I (mensagens com acento); só AttributeError é tolerado, com aviso (padrão D1/D4 da F0)
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
except AttributeError:
    print("aviso: saída sem reconfigure; mensagens podem perder acentos", file=sys.stderr)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
_ap = argparse.ArgumentParser()
_ap.add_argument("md")
_ap.add_argument("--pacote")
_ap.add_argument("--termo")
_ap.add_argument("--montagem")
_ap.add_argument("--rascunho", action="store_true")
_args = _ap.parse_args()
src_path = pathlib.Path(_args.md)
if _args.pacote:
    import conferir_comunicacao
    _falhas, _avisos = conferir_comunicacao.main([_args.pacote, str(src_path)] + (["--termo", _args.termo, "--montagem", _args.montagem] if _args.termo or _args.montagem else []))
    for _x in _falhas:
        print("FALHA", _x)
    for _x in _avisos:
        print("AVISO", _x)
    if _falhas:
        print(f"HTML NÃO GERADO: conferir_comunicacao reprovou ({len(_falhas)} falha(s)). Corrija o e-mail e rode de novo.")
        sys.exit(2)
elif not _args.rascunho:
    print("ERRO: a conferência do e-mail é obrigatória. Informe --pacote <versão> (e --termo/--montagem) ou use --rascunho (HTML marcado, NÃO enviar).")
    sys.exit(2)
lines = src_path.read_text(encoding="utf-8").split("\n")
if _args.pacote and lines[0].startswith('**Assunto:** [Projeto ') and ' - Levantamento de Oportunidades e Compliance' in lines[0]:
    from _irma import scripts_diagnostico
    scripts_diagnostico('gerar_entrega.py')
    from gerar_entrega import mensagem_conferida
    dst = src_path.with_suffix('.html')
    dst.write_text(mensagem_conferida(_args.pacote, html=True), encoding='utf-8')
    print(dst)
    sys.exit(0)
if not _args.pacote:
    lines = ["> RASCUNHO NÃO CONFERIDO — não enviar. Falta rodar conferir_comunicacao.py com o pacote da versão.", ""] + lines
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
        barras = rows[0][-1] == 'Uso da capacidade mensal'
        for k, r in enumerate(rows):
            tag, st = ("th", TH) if k == 0 else ("td", TD)
            cells = [f"<{tag} {st}>{inline(c)}</{tag}>" for c in r]
            if barras and k and re.fullmatch(r'(?:100|[1-9]?[0-9])%', r[-1]):
                pct = r[-1]
                cells[-1] = (f'<td {TD} width="175"><table role="presentation" width="100%" cellspacing="0" cellpadding="0">'
                             f'<tr><td width="{pct}" bgcolor="#16705b" height="10" style="font-size:1px;line-height:10px">&nbsp;</td>'
                             f'<td bgcolor="#e3ede9"></td></tr></table>{pct}</td>')
            t.append("<tr>" + "".join(cells) + "</tr>")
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
    if l.startswith("> "):  # aviso de cobertura: faixa vermelha, impossível de passar despercebida
        out.append('<p style="font-family:Calibri,Arial,sans-serif;font-size:11pt;margin:0 0 12px 0;padding:8px 10px;background:#c00000;color:#ffffff;font-weight:bold;">' + inline(l[2:]) + "</p>")
    elif l.strip():
        out.append(f"<p {P}>{inline(l)}</p>")
    i += 1
doc = f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(src_path.stem)}</title></head><body style="background:#fff;max-width:800px;">' + "\n".join(out) + "</body></html>"
dst = src_path.with_suffix(".html")
dst.write_text(doc, encoding="utf-8")
print(dst)
