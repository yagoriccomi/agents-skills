"""Medição das regras Python novas (29/11/2026) nos acervos existentes, sem reexecutar diagnósticos e sem gravar nas
bases: os papéis vão a uma pasta temporária.

Uso: python -I -X utf8 medir_regras.py [rotina ...]
Saída: JSON com, por empresa e rotina, estado, tempo e indícios (id, classe, valor, linhas), separando casos conhecidos
(usados no desenvolvimento) de empresas não usadas.
"""
import json
import sys
import tempfile
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import base_dados  # noqa: E402
from rotinas import _comum as c  # noqa: E402

ACERVOS = AQUI / '_acervos'
CONHECIDAS = {n: ACERVOS / n for n in ('449', '453', '451') if (ACERVOS / n).is_dir()}
NAO_USADAS = {p.name.rsplit(' - ', 1)[-1]: str(p) for p in ACERVOS.glob('*')
              if p.is_dir() and ' - ' in p.name and p.name.rsplit(' - ', 1)[-1] not in CONHECIDAS
              and (p / '2. Diagnóstico' / '_Análise das consultas' / '_base').is_dir()}
ROTINAS = ['beneficio_icms_saida', 'suspensao_pis_cofins', 'credito_ajuste_saidas_isentas', 'ciap_interrompido',
           'difal_uso_ativo', 'cerealista_credito_vedado', 'receitas_financeiras', 'saldo_negativo_nao_pedido',
           'retencoes_nao_deduzidas', 'frete_autonomo_presumido', 'combustivel', 'imobilizado']


def medir(rotinas=ROTINAS):
    import importlib
    out = {'conhecidas': {}, 'nao_usadas': {}}
    for grupo, empresas in (('conhecidas', CONHECIDAS), ('nao_usadas', NAO_USADAS)):
        for num, cli in sorted(empresas.items()):
            cli = Path(cli)
            if c.copia_de_teste(cli):
                out[grupo][num] = {'recusada': 'cópia de teste (_COPIA_DE_TESTE.txt): dados alterados, não é referência'}
                continue
            res = {}
            for r in rotinas:
                mod = importlib.import_module(f'rotinas.{r}')
                tmp = Path(tempfile.mkdtemp())
                try:
                    ctx = c.contexto(cliente=cli, base=base_dados.pasta_base(cli))
                    ctx['base'] = tmp
                    t = time.time()
                    p = mod.executar(tmp, ctx)
                    res[r] = {'estado': p['estado'], 'segundos': round(time.time() - t, 2), 'motivo': p['motivo'][:160],
                              'indicios': [{'id': i['id'], 'classe': i.get('categoria'), 'natureza': i.get('natureza'), 'valor': i['valor_referencia'],
                                            'linhas': i['linhas']} for i in p['indicios']]}
                except Exception as e:          # noqa: BLE001
                    res[r] = {'estado': 'erro', 'erro': f'{type(e).__name__}: {e}'[:300]}
            out[grupo][num] = res
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps(medir(sys.argv[1:] or ROTINAS), ensure_ascii=False, indent=1))
