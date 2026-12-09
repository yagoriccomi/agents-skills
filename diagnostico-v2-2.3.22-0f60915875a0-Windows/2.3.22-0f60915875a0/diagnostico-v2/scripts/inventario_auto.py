"""Inventário automático das consultas: o que EXISTE e o que dá para dizer do arquivo SEM concluir nada sobre a análise.

Três planos que nunca se fundem:
  1. identificado: o arquivo existe na pasta e tem código do catálogo (descoberta, `frentes.descobrir_consultas`);
  2. lido (fato do arquivo): `lido_com_dados`, `lido_sem_dados`, `ilegivel` (não abre) ou `nao_lida_formato` (.xls/.xlsb: sem leitor);
  3. analisado (decisão do analista): analisada, analisada_sem_apontamentos, parcial, nao_executada, apoio, inaplicavel.
Abrir o arquivo, ter dados ou não ter dados NÃO torna a consulta analisada. Nada neste módulo classifica: só lê e sugere.

Somente leitura: abre read_only, lê no máximo as primeiras linhas e fecha sempre (sem close() o openpyxl prende o arquivo e trava o Excel de automação).

Uso (gera a PROPOSTA para o analista revisar; não altera nada):
    python inventario_auto.py "<pasta do cliente>" [especificacao.json] > consultas_inventario.proposta.json
"""
import csv
import json
from pathlib import Path
import sys
import zipfile

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

sys.path.insert(0, str(Path(__file__).resolve().parent))

LEITURAS = ('lido_com_dados', 'lido_sem_dados', 'ilegivel', 'nao_lida_formato')
ERROS_DE_ABERTURA = (OSError, zipfile.BadZipFile, KeyError, ValueError, InvalidFileException, csv.Error, UnicodeError, EOFError)
MAX_LINHAS = 4


def _linha_util(valores):
    return any(v is not None and str(v).strip() != '' for v in valores)


def ler_consulta(arquivo):
    """Leitura do arquivo (fato). Devolve {'situacao','abas','linhas_de_dados','motivo'}; nunca levanta por arquivo ruim.
    Resultado memorizado pelo SHA-256 do conteúdo (verificacao.memo_valor): mesma planilha não é relida."""
    arquivo = Path(arquivo)
    try:
        import sys as _sys
        _aqui = str(Path(__file__).resolve().parent)
        if _aqui not in _sys.path:
            _sys.path.insert(0, _aqui)
        from verificacao import memo_valor, sha256
        partes = [sha256(arquivo), arquivo.suffix.lower()]
    except OSError:
        return _ler_consulta(arquivo)
    return memo_valor('ler_consulta', partes, lambda: _ler_consulta(arquivo))


def _ler_consulta(arquivo):
    arquivo = Path(arquivo)
    ext = arquivo.suffix.lower()
    if ext in ('.xls', '.xlsb'):
        return {'situacao': 'nao_lida_formato', 'abas': [], 'linhas_de_dados': None, 'motivo': f'formato {ext} sem leitor'}
    if ext == '.csv':
        for enc in ('utf-8-sig', 'cp1252'):
            try:
                with arquivo.open(encoding=enc, newline='') as f:
                    amostra = f.read(4096)
                    f.seek(0)
                    uteis = 0
                    for linha in csv.reader(f, delimiter=';' if amostra.count(';') > amostra.count(',') else ','):
                        uteis += _linha_util(linha)
                        if uteis > 1:
                            break
                return {'situacao': 'lido_com_dados' if uteis > 1 else 'lido_sem_dados', 'abas': ['csv'],
                        'linhas_de_dados': 1 if uteis > 1 else 0, 'motivo': None}
            except ERROS_DE_ABERTURA as erro:
                ultimo = f'{type(erro).__name__}: {erro}'
        return {'situacao': 'ilegivel', 'abas': [], 'linhas_de_dados': None, 'motivo': ultimo}
    wb = None
    try:
        wb = load_workbook(arquivo, read_only=True, data_only=True)
        abas, com_dados = wb.sheetnames, 0
        for ws in wb.worksheets:
            # Arquivos do MA declaram dimensão A1 mesmo com milhares de linhas: no modo read_only o openpyxl confiaria nela e leria 1 linha.
            if hasattr(ws, 'reset_dimensions'):
                ws.reset_dimensions()
            uteis = 0
            for linha in ws.iter_rows(values_only=True):
                uteis += _linha_util(linha)
                if uteis > 1:
                    break
            com_dados += uteis > 1
        return {'situacao': 'lido_com_dados' if com_dados else 'lido_sem_dados', 'abas': abas,
                'linhas_de_dados': 1 if com_dados else 0, 'motivo': None}
    except ERROS_DE_ABERTURA as erro:
        return {'situacao': 'ilegivel', 'abas': [], 'linhas_de_dados': None, 'motivo': f'{type(erro).__name__}: {erro}'}
    finally:
        if wb is not None:
            wb.close()


def proposta(raiz, spec=None, catalogo=None, achados=None):
    """Proposta de `consultas_inventario` para o analista. Não decide nada além de `sem_apontamentos`."""
    import frentes as F
    spec = spec or {}
    catalogo = catalogo or F.carregar_catalogo()
    cfg = spec['descoberta_consultas'] if 'descoberta_consultas' in spec else F.DESCOBERTA_PADRAO
    base = Path(raiz).resolve() / cfg.get('pasta', '.')
    codigos, ignorados = F.descobrir_consultas(raiz, cfg, catalogo)
    declarado = set((spec.get('consultas_inventario') or {})) | set(spec.get('consultas') or {})
    saida = {}
    for codigo, arqs in sorted(codigos.items()):
        leitura = ler_consulta(base / arqs[0])
        item = {'nome': catalogo['consultas'][codigo]['nome'], 'arquivos': arqs, 'leitura': leitura,
                'ja_declarada': codigo in declarado}
        if leitura['situacao'] == 'ilegivel':
            item['estado_sugerido'] = {'estado': 'nao_classificada', 'acao': 'corrigir ou gerar de novo a consulta antes de analisar',
                                       'motivo': leitura['motivo']}
        else:
            item['estado_sugerido'] = {'estado': 'nao_classificada',
                                       'acao': 'analista declara: analisada (com frentes), analisada_sem_apontamentos (com verificação), apoio (com papel), '
                                               'parcial ou inaplicavel'}
            if leitura['situacao'] == 'lido_sem_dados':
                item['estado_sugerido']['sugestao_nao_aplicada'] = 'analisada_sem_apontamentos: o arquivo não tem linha de dados; confirme se a consulta foi gerada para o período certo'
        saida[codigo] = item
    return {'versao': 1, 'raiz': str(Path(raiz).resolve()), 'consultas': saida, 'arquivos_fora_do_catalogo': ignorados}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    spec = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8-sig')) if len(sys.argv) > 2 else {}
    print(json.dumps(proposta(sys.argv[1], spec), ensure_ascii=False, indent=2))
