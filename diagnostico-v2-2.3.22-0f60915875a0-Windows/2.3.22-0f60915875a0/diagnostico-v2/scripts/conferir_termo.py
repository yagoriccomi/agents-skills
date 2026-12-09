"""Confere a consistência do Termo de Autorização do arquivo montado contra o registro do diagnóstico. Somente leitura.

Obrigatório em `apresentar.py` (a apresentação não conclui com Termo inconsistente) e reaproveitado por
`email-diagnostico-tributario/scripts/conferir_comunicacao.py --termo`.

Falha quando:
  - o Termo não lista exatamente as linhas confirmadas do layout (nome e quantidade);
  - uma linha traz valor diferente do confirmado (ou valor sem "Sim");
  - o total do Termo não é a soma das linhas "Sim";
  - uma oportunidade ESTIMADA ou "a apurar" aparece no Termo (estimativa não é objeto de autorização);
  - uma linha vem "Sim" sem decisão expressa registrada no layout (`decisao_autorizacao {por, data, referencia}`): nenhuma oportunidade nasce autorizada,
    nem por grau de risco nem pelo padrão do modelo;
  - a cobertura não está completa e o Termo não traz a faixa PRELIMINAR / NÃO VALIDADO.
Aviso (não falha): linhas em "Não" por padrão provisório. "Não" aqui significa "sem decisão expressa registrada", não rejeição.
"""
from decimal import Decimal
from pathlib import Path
import sys

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frentes import estado_cobertura

MARCA = 'PRELIMINAR — NÃO VALIDADO'


def _num(v):
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, (int, float, Decimal)):
        return Decimal(str(v)).quantize(Decimal('0.01'))
    return None


def conferir_termo(candidato, montagem, registro):
    """Devolve (falhas, avisos). `montagem` é o montagem.json da tentativa; `registro` o achados.json da versão."""
    termo = (montagem or {}).get('termo')
    if not termo:
        return [], []
    falhas, avisos = [], []
    wb = load_workbook(candidato, data_only=True)
    try:
        if termo['aba'] not in wb.sheetnames:
            return [f"TERMO-AUSENTE: aba {termo['aba']!r} não existe no arquivo"], []
        ws = wb[termo['aba']]
        esperadas = {}
        for l in montagem['linhas']:
            if l.get('estimada'):      # linha estimada da tabela principal nunca entra no Termo
                continue
            esperadas.setdefault(l['tipo'], []).append(l)
        preliminares = [a for a in registro['achados'] if a['status'] == 'pendente'
                        and (a.get('apresentacao') or {}).get('classe') in ('estimada', 'a_apurar')]
        for bloco in termo['blocos']:
            cab, tot, aut, val = bloco['coluna_cabecalho'], bloco['coluna_total'], bloco['coluna_autorizacao'], bloco['coluna_valor']
            linha_cab = next((r for r in range(1, ws.max_row + 1) if str(ws[f'{cab}{r}'].value or '').strip() == bloco['texto_cabecalho']), None)
            if linha_cab is None:
                falhas.append(f"TERMO-SEM-CABECALHO: {bloco['tipo']} não encontrado na coluna {cab}")
                continue
            itens, linha_total = [], None
            for r in range(linha_cab + 1, ws.max_row + 1):
                rotulo = ws[f'{tot}{r}'].value
                if isinstance(rotulo, str) and rotulo.strip().upper().startswith(bloco['texto_total'].upper()):
                    linha_total = r
                    break
                nome = ws[f'{cab}{r}'].value
                if nome not in (None, ''):
                    itens.append((str(nome).strip(), str(ws[f'{aut}{r}'].value or '').strip(), _num(ws[f'{val}{r}'].value)))
            if linha_total is None:
                falhas.append(f"TERMO-SEM-TOTAL: {bloco['tipo']} sem a linha {bloco['texto_total']!r}")
                continue
            exp = {}
            for l in esperadas.get(bloco['tipo'], []):
                exp.setdefault(l['item'], []).append(Decimal(str(l['valor'])).quantize(Decimal('0.01')))
            nomes_termo = sorted(n for n, _, _ in itens)
            nomes_esperados = sorted(n for n, vs in exp.items() for _ in vs)
            if nomes_termo != nomes_esperados:
                falhas.append(f"TERMO-ITENS-DIFERENTES: {bloco['tipo']}: Termo {len(nomes_termo)} item(ns) x confirmados {len(nomes_esperados)}; "
                              f"só no Termo {sorted(set(nomes_termo) - set(nomes_esperados))[:3]}; só nos confirmados {sorted(set(nomes_esperados) - set(nomes_termo))[:3]}")
            soma = Decimal('0.00')
            for nome, autorizado, valor in itens:
                if autorizado == 'Sim':
                    soma += valor or Decimal('0.00')
                    if valor not in exp.get(nome, []):
                        falhas.append(f"TERMO-VALOR-DIFERENTE: {nome!r} com Sim traz {valor} e o confirmado é {exp.get(nome)}")
                elif valor not in (None, Decimal('0.00')):
                    falhas.append(f"TERMO-VALOR-SEM-AUTORIZACAO: {nome!r} traz {valor} sem estar marcado Sim")
            total = _num(ws[f'{val}{linha_total}'].value) or Decimal('0.00')
            if total != soma:
                falhas.append(f"TERMO-TOTAL-DIVERGENTE: {bloco['tipo']} total {total} x soma das linhas Sim {soma}")
            linhas_do_tipo = {}
            for l in esperadas.get(bloco['tipo'], []):
                linhas_do_tipo.setdefault(l['item'], []).append(l)
            for nome, autorizado, _ in itens:
                if autorizado != 'Sim':
                    continue
                reg = (linhas_do_tipo.get(nome) or [{}])[0]
                dec = reg.get('decisao_autorizacao') or {}
                if reg.get('autorizacao_termo') != 'Sim' or any(not str(dec.get(c) or '').strip() for c in ('por', 'data', 'referencia')):
                    falhas.append(f"TERMO-SIM-SEM-DECISAO-EXPRESSA: {nome!r} vem Sim sem decisão registrada (por, data, referencia) no layout")
            n_nao = sum(1 for _, a, _ in itens if a != 'Sim')
            if n_nao:
                avisos.append(f"TERMO-PADRAO-NAO: {n_nao} de {len(itens)} linha(s) de {bloco['tipo']} em Não por padrão provisório "
                              '(sem decisão expressa registrada; não é rejeição)')
            for a in preliminares:
                titulo = str(a['apresentacao']['titulo']).strip()
                if any(titulo == n for n, _, _ in itens):
                    falhas.append(f"TERMO-COM-ESTIMADA: {a['id']} ({a['apresentacao']['classe']}) não pode constar do Termo")
        if estado_cobertura(registro) != 'cobertura_completa':
            topo = ' '.join(str(c.value) for linha in ws.iter_rows(min_row=1, max_row=6) for c in linha if c.value)
            if MARCA not in topo:
                falhas.append(f'TERMO-SEM-FAIXA: cobertura {estado_cobertura(registro)} exige a faixa "{MARCA}" no topo do Termo')
    finally:
        wb.close()
    return falhas, avisos


if __name__ == '__main__':  # uso: python conferir_termo.py <candidato.xlsm> <montagem.json> <achados.json>
    import json
    sys.stdout.reconfigure(encoding='utf-8')
    montagem = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8-sig'))
    registro = json.loads(Path(sys.argv[3]).read_text(encoding='utf-8-sig'))
    f, a = conferir_termo(sys.argv[1], montagem, registro)
    for x in f:
        print('FALHA', x)
    for x in a:
        print('AVISO', x)
    print(f'RESULTADO TERMO: {len(f)} falha(s)')
    sys.exit(1 if f else 0)
