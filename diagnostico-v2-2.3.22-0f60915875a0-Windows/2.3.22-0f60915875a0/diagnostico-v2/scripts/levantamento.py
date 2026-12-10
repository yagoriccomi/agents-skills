"""Etapa A: python -I levantamento.py <especificacao.json>.

O módulo de recortes pertence ao cliente e define levantar(ctx). O motor não
decide NCM, tese, alíquota, exclusão, aprovação ou tratamento do bloco M.
"""
from __future__ import annotations
import argparse
from datetime import date
from decimal import Decimal
import hashlib
import types
import json
from pathlib import Path
import pickle
import re
import sys
import uuid

import openpyxl
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verificacao import canonico  # noqa: E402  (resolve uma vez por caminho; UNC custa ida e volta)
from contrato import carregar_spec, caminho, dinheiro, hash_base, origens_consulta, parametros_analise, salvar_json, versao_arquivo


def corte_cinco_anos(data_analise):
    d = date.fromisoformat(data_analise)
    return date(d.year - 5, d.month, 1)


def gravar_base(arquivo, df):
    """Só cria bases novas; nunca abre/salva o .xlsm com openpyxl."""
    if arquivo.with_name('~$' + arquivo.name).exists(): raise ValueError(f'Base aberta no Excel: {arquivo}')
    import os as _os
    if arquivo.exists() and _os.environ.get('DIAG_V2_TESTE_PARCIAL') != '1':
        # 2.3.16 (P1-10): o teste por ticket regrava as bases a cada aceite; o BAK ali só acumulava (2,5 GB na frente 15)
        import shutil
        backup = arquivo.parent / 'BAK' / (arquivo.stem + '_' + uuid.uuid4().hex + arquivo.suffix)
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(arquivo, backup)
    cols = [c for c in df.columns if not str(c).startswith('_')]
    if len(cols) != len(set(cols)):
        raise ValueError('Colunas repetidas na base')
    wb = openpyxl.Workbook(write_only=True)
    ws = wb.create_sheet('Base')
    ws.append(cols)
    for values in df[cols].itertuples(index=False, name=None):
        row = []
        for v in values:
            if pd.isna(v): v = None
            if hasattr(v, 'item'): v = v.item()
            if isinstance(v, pd.Timestamp): v = v.to_pydatetime()
            if isinstance(v, str):
                # Texto literal de SPED não pode virar fórmula de Excel.
                c = openpyxl.cell.WriteOnlyCell(ws, value=v)
                c.data_type = 's'
                row.append(c)
            else: row.append(v)
        ws.append(row)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    wb.save(arquivo)


FORMATOS_COMPETENCIA = ('%d/%m/%Y', '%m/%Y', '%d/%m/%Y %H:%M:%S', '%Y-%m-%d', '%Y-%m', '%Y-%m-%d %H:%M:%S')


def converter_competencia(serie, codigo=''):
    """Converte a coluna de período da consulta em datas, sem trocar dia e mês (IT04, 24/11/2026).

    O MA grava o período ora como data do Excel, ora como texto "DD/MM/AAAA" ou "MM/AAAA". O parse genérico do pandas
    lê "01/02/2022" como 2 de janeiro: cada linha cai no mês errado. Texto é lido primeiro pelos formatos brasileiros
    (e ISO); só o que nenhum formato aceita vai ao parse genérico com dayfirst=True. Linhas que continuam sem data ficam
    NaT (quem chama reprova). Recusa a coluna quando a conversão colapsa os meses: mais de 12 linhas, vários meses
    distintos no texto original e no máximo um mês distinto por ano no resultado.
    """
    if pd.api.types.is_datetime64_any_dtype(serie):
        return pd.to_datetime(serie, errors='coerce')
    datas = pd.Series(pd.NaT, index=serie.index, dtype='datetime64[ns]')
    eh_data = serie.map(lambda v: isinstance(v, (pd.Timestamp, date)))
    if eh_data.any():
        datas[eh_data] = pd.to_datetime(serie[eh_data], errors='coerce')
    texto = serie[~eh_data & serie.notna()].astype(str).str.strip()
    for formato in FORMATOS_COMPETENCIA:
        faltam = texto[datas.loc[texto.index].isna()]
        if faltam.empty:
            break
        datas.loc[faltam.index] = pd.to_datetime(faltam, format=formato, errors='coerce')
    faltam = texto[datas.loc[texto.index].isna()]
    if not faltam.empty:
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)   # "Could not infer format": esperado neste último recurso
            datas.loc[faltam.index] = pd.to_datetime(faltam, errors='coerce', dayfirst=True)
    validas = datas.dropna()
    if len(serie) > 12 and len(texto) and not validas.empty:
        meses_texto = set(texto.str.extract(r'(?:^|\D)(\d{1,2})/(\d{4})(?:\D|$)').dropna().apply(tuple, axis=1))
        meses_texto |= set(texto.str.extract(r'^(\d{4})-(\d{2})').dropna().apply(lambda r: (r[1], r[0]), axis=1))
        por_ano = validas.dt.to_period('M').groupby(validas.dt.year).nunique()
        if len(meses_texto) > 1 and int(por_ano.max()) <= 1 and validas.dt.to_period('M').nunique() < len(meses_texto):
            raise ValueError(f'{codigo}: coluna de período convertida com no máximo um mês por ano a partir de '
                             f'{len(meses_texto)} meses distintos no texto; formato de data não reconhecido (dia e mês trocados?)')
    return datas


GRAUS = ('Baixo', 'Médio', 'Alto', 'Muito alto')


def achado_impedido(a):
    """Hipótese juridicamente impedida: valor teórico segregado, nunca crédito confirmado ou disponível."""
    return bool((a.get('apresentacao') or {}).get('impedimento'))
CAMPOS_IMPEDIMENTO = ('precedente_ou_norma', 'questao_decidida', 'alcance', 'distincoes_avaliadas',
                      'argumentos_favoraveis', 'argumentos_contrarios')
CLASSES = ('confirmada', 'estimada', 'a_apurar')


def validar_apresentacao(id, ap, decisao, calculo, linhas):
    """Metadados para levar o achado ao Sumário e ao e-mail (regra de 16/11/2026).

    confirmada: aprovado tecnicamente, entra no total confirmado.
    estimada:   indício rastreável + base para estimar valor ou faixa; fora do total confirmado.
    a_apurar:   indício concreto, sem estimativa defensável; informa o dado que destrava o cálculo.
    O grau é o risco da operação/fundamento; a documentação faltante fica em `documentos`, separada.
    """
    if ap is None:
        return None
    ap = dict(ap)
    classe = ap.get('classe')
    if classe not in CLASSES: raise ValueError(f'{id}: apresentacao.classe deve ser {CLASSES}')
    imp = ap.get('impedimento')
    if imp is not None:
        # hipótese juridicamente impedida (25/11/2026): análise do alcance do precedente ou da norma, valor teórico segregado
        if not isinstance(imp, dict) or any(not imp.get(c) for c in CAMPOS_IMPEDIMENTO):
            raise ValueError(f'{id}: apresentacao.impedimento exige {CAMPOS_IMPEDIMENTO} (alcance do precedente analisado)')
        if not isinstance(imp['distincoes_avaliadas'], list):
            raise ValueError(f'{id}: impedimento.distincoes_avaliadas é lista das distinções fáticas e jurídicas testadas')
        if ap.get('grau') not in ('Alto', 'Muito alto'):
            raise ValueError(f'{id}: hipótese juridicamente impedida usa grau Alto ou Muito alto')
    if ap.get('grau') not in GRAUS: raise ValueError(f'{id}: apresentacao.grau deve ser {GRAUS} (risco da tese/operação)')
    if not str(ap.get('titulo') or '').strip(): raise ValueError(f'{id}: apresentacao.titulo obrigatório')
    if not str(ap.get('periodo') or '').strip(): raise ValueError(f'{id}: apresentacao.periodo obrigatório')
    if decisao == 'cancelado':
        return ap
    if classe == 'confirmada':
        if decisao != 'aprovado': raise ValueError(f'{id}: só achado aprovado é confirmado')
        return ap
    if decisao == 'aprovado':
        raise ValueError(f'{id}: estimativa não entra no total confirmado; use decisao="pendente" até a aprovação técnica')
    if linhas is None or len(linhas) == 0:
        raise ValueError(f'{id}: oportunidade sem indício rastreável (nenhuma linha de origem)')
    for campo in ('premissa', 'pendencia'):
        if not str(ap.get(campo) or '').strip(): raise ValueError(f'{id}: apresentacao.{campo} obrigatório')
    docs = ap.get('documentos') or []
    if not isinstance(docs, list) or not all(isinstance(d, dict) and d.get('documento') and d.get('conferir') for d in docs):
        raise ValueError(f'{id}: documentos = [{{"documento": nota/período/documento, "conferir": o que será verificado}}]')
    if not (ap.get('catalogo') or ap.get('papel_trabalho')):
        raise ValueError(f'{id}: informar item do catálogo ou o papel de trabalho real (com pendência de mapeamento)')
    if not ap.get('catalogo'):
        ap['mapeamento_pendente'] = True
    if classe == 'a_apurar':
        if not str(ap.get('destrava') or '').strip(): raise ValueError(f'{id}: a_apurar exige o dado que destrava o cálculo')
        if ap.get('faixa') or any(k in calculo for k in ('valor_coluna', 'base_coluna', 'pis_coluna', 'cofins_coluna')):
            raise ValueError(f'{id}: a_apurar não leva valor nem faixa (valor desconhecido ≠ R$ 0,00)')
    else:
        if not any(k in calculo for k in ('valor_coluna', 'base_coluna', 'pis_coluna')):
            raise ValueError(f'{id}: estimada exige memória de cálculo sobre as linhas de origem')
        faixa = ap.get('faixa')
        if faixa is not None and (len(faixa) != 2 or Decimal(str(faixa[0])) > Decimal(str(faixa[1]))):
            raise ValueError(f'{id}: faixa = [piso, teto]')
    for s in ap.get('subtotais') or []:
        if not s.get('rotulo') or 'valor' not in s: raise ValueError(f'{id}: subtotal exige rótulo e valor')
    return ap


def rotulo_pendencia(tipo, classe, destrava=None):
    """Motivo de pendência de estimada/a apurar com o rótulo do tipo (IT17): risco não é oportunidade."""
    nome = 'Risco' if tipo == 'Risco' else 'Oportunidade'
    if classe == 'estimada':
        return f'{nome} estimad{"o" if nome == "Risco" else "a"} — pendente de validação'
    return f'{nome} identificad{"o" if nome == "Risco" else "a"} — valor a apurar: ' + str(destrava or '')


def linhas_na_largura(linhas, largura, codigo=''):
    """Ajusta cada linha à largura do cabeçalho. Sem a dimensão da aba, o openpyxl em read_only
    devolve tuplas só até a última célula gravada: a linha curta é completada com None; o excedente
    só é descartado se estiver vazio, senão é dado sem coluna e a leitura para."""
    for n, linha in enumerate(linhas, start=2):
        if len(linha) < largura:
            linha = tuple(linha) + (None,) * (largura - len(linha))
        elif len(linha) > largura:
            if any(v is not None for v in linha[largura:]):
                raise ValueError(f'{codigo}: linha {n} tem valor além das {largura} colunas do cabeçalho')
            linha = tuple(linha[:largura])
        yield linha


def demonstracao_conjunta(ctx, a, investigacao):
    """Congela o quadro e os vínculos junto do recorte. Nunca decide mérito ou disponibilidade."""
    from layout_auto import _fonte_tem_dinamica, _aba_tem_dinamica
    from validar_especificacao import _evidencia_incompleta

    def exigir(ok, motivo):
        if not ok:
            raise ValueError(f'{a["id"]}: demonstração incompleta — {motivo}')

    def texto(d, campo):
        return isinstance(d.get(campo), str) and d[campo].strip()

    inv = investigacao or {}
    exigir(isinstance(inv, dict) and all(texto(inv, k) for k in (
        'situacao', 'natureza', 'quitacao', 'sobreposicoes', 'recomendacao', 'conclusao')),
        'informe situação, natureza, quitação, sobreposições, recomendação e conclusão em investigacao')
    ev, f = a.get('evidencia'), a['fonte']
    exigir(ev and not _evidencia_incompleta(a), 'vincule a evidência à consulta ou ao recorte documental')
    exigir(a['linhas_origem'] and a['competencias'], 'faltam registros ou competências')
    exigir(hash_base(Path(a['base'])) == a['base_sha256'], 'base alterada')
    if _fonte_tem_dinamica(a):
        vinculada = ev['tipo'] == 'consulta' and ev.get('aba_origem') and _aba_tem_dinamica(f['arquivo'], ev['aba_origem'])
        if not vinculada:
            aba = inv.get('dinamica_bat')
            exigir(aba in f['abas'] and _aba_tem_dinamica(f['arquivo'], aba) and texto(inv, 'motivo_recorte'),
                   'identifique a dinâmica BAT examinada e justifique o recorte alternativo')
    fontes = inv.get('fontes')
    exigir(isinstance(fontes, list) and fontes, 'informe as fontes pertinentes e seus resultados')
    provas = []
    for origem in fontes:
        exigir(isinstance(origem, dict) and texto(origem, 'localizador'), 'identifique registro, intervalo ou consulta')
        cod, nome, sistema = [texto(origem, k) for k in ('consulta', 'arquivo', 'sistema')]
        exigir(sum(map(bool, (cod, nome, sistema))) == 1, 'cada fonte exige consulta, arquivo ou sistema')
        if cod:
            exigir(cod in ctx.spec['consultas'] or cod in ctx.fontes, f'consulta desconhecida: {cod}')
            if cod not in ctx.fontes and cod in ctx.spec['consultas']:
                cfg = ctx.spec['consultas'][cod]
                exigir(not origens_consulta(ctx.raiz, cfg['arquivo'], ctx.saida_cliente, sha256=cfg.get('sha256')),
                       f'consulta {cod} disponível e não lida')
            arq = Path(ctx.fontes[cod]['arquivo']) if cod in ctx.fontes else None
        else:
            arq = caminho(ctx.raiz, nome) if nome else None
        if arq is not None and arq.is_file():
            exigir(texto(origem, 'resultado') and not origem.get('impedimento'),
                   f'fonte disponível sem confronto: {arq.name}')
            sha = hash_base(arq)
            anteriores = [origem.get('sha256'), ctx.fontes[cod].get('sha256') if cod else None]
            exigir(all(not h or h == sha for h in anteriores), f'fonte alterada: {arq.name}')
            if nome:
                ctx.documentos[nome] = versao_arquivo(arq)
            provas.append(dict(origem, sha256=sha))
        else:
            exigir(texto(origem, 'impedimento') and not origem.get('sha256'),
                   'fonte não acessada exige impedimento verificável ou comprovante de consulta')
            provas.append(dict(origem))
    item = (ctx.spec.get('carteira') or {}).get(a['id'])
    if item is not None:
        refs = item.get('fontes_pertinentes')
        exigir(isinstance(refs, list) and a['consulta'] in refs, 'inventário de fontes pertinentes ausente na carteira')
        for ref in refs:
            campo = 'consulta' if ref in ctx.spec['consultas'] else 'arquivo' if caminho(ctx.raiz, ref).is_file() else None
            exigir(any(ref == p.get(campo) if campo else ref in (p.get('arquivo'), p.get('sistema')) for p in provas),
                   f'fonte pertinente sem destino: {ref}')
    exigir(any(p.get('consulta') == a['consulta'] and p.get('sha256') for p in provas),
           'fonte do recorte sem confronto')
    if str(a['consulta']).startswith('AP_'):
        exigir(any(p.get('consulta') and not p['consulta'].startswith('AP_') and p.get('sha256') for p in provas)
               or texto(inv, 'motivo_sem_bat'), 'vincule a consulta BAT ou explique a ausência de consulta pertinente')
    ap, mem = a.get('apresentacao') or {}, a['memoria']
    fim = inv['conclusao']
    if a['status'] != 'cancelado' and a['valor'] is not None:
        import totalizacao as TZ
        for anterior in ctx.achados:
            if (anterior['status'] == 'cancelado' or anterior['valor'] is None or anterior['tipo'] != a['tipo']
                    or anterior['fonte']['arquivo'] != f['arquivo']
                    or ctx.spec['consultas'][anterior['consulta']]['aba_base'] != ctx.spec['consultas'][a['consulta']]['aba_base']
                    or not set(anterior['linhas_origem']).intersection(a['linhas_origem'])):
                continue
            vinculos = [r for x, y in ((a, anterior), (anterior, a)) for r in TZ.relacoes(x)
                        if r['id'] == y['id'] and r['tipo'] not in ('a_conciliar', 'periodos_distintos')]
            if anterior['linhas_origem'] == a['linhas_origem'] and anterior['calculo'] == a['calculo']:
                vinculos = [r for r in vinculos if r['tipo'] in ('integral', 'alternativas', 'mesmo_fato_gerador')]
            exigir(vinculos and not TZ.validar([anterior, a]), f'sobreposição sem tratamento com {anterior["id"]}')
    if a['status'] == 'cancelado':
        exigir(fim == 'descartado_tecnicamente' and texto(inv, 'contraprova'),
               'descarte técnico exige contraprova objetiva e motivo')
    elif a['valor'] is None:
        from memoria import _busca_a_apurar
        problema = _busca_a_apurar(ctx.raiz, ap.get('busca'))
        exigir(not problema, problema)
        exigir(fim == 'inconclusivo' and ap.get('destrava') and any(p.get('impedimento') for p in provas),
               'falta impedimento real documentado e informação que destrava o cálculo')
    else:
        pasta = mem.get('pasta') or {}
        exigir(not mem.get('problemas') and pasta.get('celula_valor') and pasta.get('sha256')
               and hash_base(Path(pasta['arquivo'])) == pasta['sha256']
               and dinheiro(pasta['valor_formula']) == dinheiro(a['valor']), 'memória sem reconciliação')
        par = mem.get('confronto')
        exigir(par and dinheiro(par['diferenca']) == dinheiro(a['valor']), 'confronto numérico não reproduzido')
        if ap.get('classe') == 'estimada':
            exigir(fim == 'potencial_condicionado' and ap.get('premissa') and ap.get('pendencia'),
                   'estimativa exige premissa e condição precisa')
        else:
            exigir(fim in ('confirmado', 'revisado') and a['status'] == 'aprovado',
                   'conclusão incompatível com o aceite técnico')
        if fim == 'revisado':
            exigir(a.get('causa') and a.get('aprovado') is not None, 'revisão exige referência anterior e causa')
    return dict(inv, fontes=provas, versao=1, id=a['id'], tipo=a['tipo'], valor=a['valor'],
                vinculo_bat=ev, linhas_origem=a['linhas_origem'], exclusoes=a['exclusoes'],
                valor_anterior=a.get('aprovado'), diferenca_anterior=a.get('diferenca'), causa=a.get('causa'),
                calculo=a['calculo']['descricao'], competencias=a['competencias'], origem=a['origem'],
                base_sha256=a['base_sha256'], memoria_sha256=(mem.get('pasta') or {}).get('sha256'),
                confronto=mem.get('confronto'), condicao=ap.get('pendencia'), premissa=ap.get('premissa'))


class Contexto:
    def __init__(self, especificacao):
        self.spec_path = Path(especificacao).resolve()
        self.spec, self.raiz, self.saida = carregar_spec(especificacao)
        self.saida_cliente = self.saida
        self.cache = self.saida / "cache"
        self.corte = corte_cinco_anos(self.spec['data_analise'])
        self.fim = date.fromisoformat(self.spec['data_analise']).strftime('%Y-%m')
        self.fontes, self.dados, self.achados = {}, {}, []
        self.leituras = 0
        self.documentos = {}
        self.verificar_conteudo = bool(self.spec.get('demonstracao_conjunta'))
        # Revisão do painel final [PF] (references/carteira-painel.md): decisões do Diego por achado e por competência,
        # levadas pelo gerar_entrega.py em spec['revisao']. Descartar tira linhas ou cancela; nunca promove nem cria valor.
        self.revisao = {}
        if self.spec.get('revisao'):
            arq = caminho(self.raiz, self.spec['revisao'])
            self.revisao = json.loads(arq.read_text(encoding='utf-8-sig')).get('achados') or {}
            self.documentos[self.spec['revisao']] = versao_arquivo(arq)

    def descartadas(self, id):
        """Competências (AAAA-MM) do achado descartadas no painel final; o recorte usa na fórmula de evidência própria."""
        return set((self.revisao.get(id) or {}).get('competencias_descartadas') or [])

    def consulta(self, codigo):
        if codigo not in self.dados:
            cfg = self.spec['consultas'][codigo]
            arquivos = origens_consulta(self.raiz, cfg['arquivo'], self.saida_cliente, sha256=cfg.get('sha256'))
            if len(arquivos) != 1:
                raise ValueError(f'{codigo}: esperada uma origem, encontradas {len(arquivos)}')
            arquivo = canonico(arquivos[0])
            if not arquivo.is_relative_to(self.raiz): raise ValueError('Origem fora do cliente')
            st = arquivo.stat()
            identidade = [str(arquivo), cfg['aba_base'], st.st_size, st.st_mtime_ns]
            versao = hashlib.sha256(json.dumps(identidade).encode()).hexdigest()
            conteudo = hash_base(arquivo) if self.verificar_conteudo else None
            # 16 hex por hash: com os 64 inteiros o .tmp passava de 260 caracteres no Windows (449, 10/12/2026)
            cache = self.cache / (f'{codigo}_{versao[:16]}_{conteudo[:16]}.pkl' if conteudo else f'{codigo}_{versao[:16]}.pkl')
            import metricas as MET
            if cache.exists():
                # Cache local produzido por este motor; não importar caches de terceiros.
                with cache.open('rb') as f: payload = pickle.load(f)
                MET.registrar('leitura_consulta', codigo=codigo, cache='hit', segundos=0)
            else:
                wb = openpyxl.load_workbook(arquivo, read_only=True, data_only=True)
                try:
                    ws = wb[cfg['aba_base']]
                    # Aba bruta do MA grava a dimensão "A1": em read_only o openpyxl confia nela e não lê nada.
                    ws.reset_dimensions()
                    it = ws.iter_rows(values_only=True)
                    cab = list(next(it))
                    if any(c is None for c in cab) or len(cab) != len(set(cab)):
                        raise ValueError(f'{codigo}: cabeçalho vazio ou duplicado')
                    payload = {'dados': pd.DataFrame(linhas_na_largura(it, len(cab), codigo), columns=cab),
                               'abas': wb.sheetnames}
                finally: wb.close()
                if (arquivo.stat().st_size, arquivo.stat().st_mtime_ns) != (st.st_size, st.st_mtime_ns):
                    raise ValueError('Origem mudou durante a leitura')
                cache.parent.mkdir(parents=True, exist_ok=True)
                temporario = cache.with_suffix('.' + uuid.uuid4().hex + '.tmp')
                with temporario.open('wb') as f: pickle.dump(payload, f)
                temporario.replace(cache)
                self.leituras += 1
                MET.registrar('leitura_consulta', codigo=codigo, cache='miss', arquivo=Path(arquivo).name)
            df = payload['dados'].copy()
            df['_linha_origem'] = range(2, len(df) + 2)
            p = converter_competencia(df[cfg['coluna_periodo']], codigo)
            if p.isna().any(): raise ValueError(f'{codigo}: competência ausente/inválida')
            df['_competencia'] = p.dt.strftime('%Y-%m')
            df = df[(df['_competencia'] >= self.corte.strftime('%Y-%m')) & (df['_competencia'] <= self.fim)]
            self.fontes[codigo] = {'arquivo': str(arquivo), 'versao': versao, 'abas': payload['abas'],
                                   'linhas_origem': len(payload['dados']), 'linhas_no_corte': len(df)}
            if conteudo:
                self.fontes[codigo]['sha256'] = conteudo
            self.dados[codigo] = df
        return self.dados[codigo].copy()

    def registrar(self, *, id, tipo, consulta, linhas, filtros, exclusoes, calculo,
                  evidencia=None, aprovado=None, causa=None, decisao='pendente', bloco_m=None,
                  deducoes=(), pendencias=(), apresentacao=None, investigacao=None):
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,23}', id): raise ValueError('ID inválido')
        rev = self.revisao.get(id) or {}
        revisado = None
        if rev and decisao != 'cancelado':
            motivo_rev = 'Descartado na revisão do painel: ' + (rev.get('motivo') or 'sem motivo informado')
            fora = set(rev.get('competencias_descartadas') or [])
            linhas_fora = {int(x) for x in rev.get('linhas_descartadas') or []}
            if not rev.get('cancelado') and linhas_fora:
                tiradas = linhas[linhas['_linha_origem'].isin(linhas_fora)]
                if len(tiradas):
                    linhas = linhas[~linhas['_linha_origem'].isin(linhas_fora)]
                    exclusoes = list(exclusoes) + [(motivo_rev + f' ({len(tiradas)} linha(s) da parcela descartada)', tiradas)]
                    revisado = {'linhas_descartadas': sorted(int(x) for x in tiradas['_linha_origem']), 'motivo': rev.get('motivo')}
                    if aprovado is not None:
                        causa = ((causa + '; ') if causa else '') + motivo_rev + f' ({len(tiradas)} linha(s))'
            if not rev.get('cancelado') and fora:
                if '_competencia' not in linhas: raise ValueError(f'{id}: revisão por competência exige as linhas da consulta')
                tiradas = linhas[linhas['_competencia'].isin(fora)]
                if len(tiradas):
                    if any(set(d.get('competencias') or []) & fora for d in deducoes):
                        raise ValueError(f'{id}: competência descartada no painel tem dedução declarada; ajuste o recorte')
                    linhas = linhas[~linhas['_competencia'].isin(fora)]
                    exclusoes = list(exclusoes) + [(motivo_rev + ' (competências ' + ', '.join(sorted(fora)) + ')', tiradas)]
                    revisado = dict(revisado or {}, competencias_descartadas=sorted(fora), linhas=len(tiradas), motivo=rev.get('motivo'))
                    if aprovado is not None:
                        causa = ((causa + '; ') if causa else '') + motivo_rev + ' (competências ' + ', '.join(sorted(fora)) + ')'
            if rev.get('cancelado') or len(linhas) == 0:
                decisao, causa = 'cancelado', motivo_rev
                revisado = {'cancelado': True, 'motivo': rev.get('motivo')}
        if revisado and not revisado.get('cancelado') and apresentacao:
            import copy
            apresentacao = copy.deepcopy(apresentacao)
            cfg = apresentacao.get('parcelas_por_linha') or {}
            coluna_linha = cfg.get('linha', '_linha_origem')
            selecionadas = set(int(x) for x in linhas[coluna_linha])
            apresentacao['documentos'] = [d for d in apresentacao.get('documentos') or []
                if not d.get('linhas_origem') or selecionadas.intersection(d['linhas_origem'])]
            if cfg.get('periodo') in linhas:
                apresentacao['periodo'] = ', '.join(dict.fromkeys(str(x) for x in linhas[cfg['periodo']]))
            if 'Memoria' in linhas:
                apresentacao['memoria_calculo'] = '; '.join(dict.fromkeys(str(x) for x in linhas['Memoria']))
            apresentacao.pop('faixa', None)
            apresentacao.pop('subtotais', None)
        apresentacao = validar_apresentacao(id, apresentacao, decisao, calculo, linhas)
        if any(a['id'] == id for a in self.achados): raise ValueError(f'ID repetido: {id}')
        if tipo not in ('Oportunidade', 'Risco'): raise ValueError('Tipo inválido')
        if decisao not in ('aprovado', 'pendente', 'cancelado'): raise ValueError('Decisão inválida')
        original = self.consulta(consulta)
        if '_linha_origem' not in linhas or linhas['_linha_origem'].duplicated().any():
            raise ValueError(f'{id}: identidade das linhas ausente ou duplicada')
        ids = set(linhas['_linha_origem'])
        if not ids <= set(original['_linha_origem']): raise ValueError(f'{id}: linhas fora do corte/fonte')
        # Impede fabricar/alterar linhas da consulta para fechar um número.
        colunas = [c for c in original.columns if c != '_linha_origem']
        origem_por_linha = original.set_index('_linha_origem')
        if not linhas.set_index('_linha_origem')[colunas].equals(origem_por_linha.loc[list(linhas['_linha_origem']), colunas]):
            raise ValueError(f'{id}: valores da consulta foram alterados')
        ex, usados = [], set()
        for motivo, df in exclusoes:
            if not motivo.strip(): raise ValueError('Exclusão sem motivo')
            fora = set(df['_linha_origem'])
            if not fora <= set(original['_linha_origem']) or fora & ids or fora & usados:
                raise ValueError('Exclusões sobrepostas, fora da fonte ou ainda presentes no valor')
            usados |= fora
            ex.append({'motivo': motivo, 'linhas': sorted(int(x) for x in fora)})
        if not filtros or not calculo.get('descricao'): raise ValueError('Faltam filtros ou descrição do cálculo')
        # Duas formas declaradas: soma de colunas PIS/COFINS, ou base × alíquotas.
        def soma(coluna):
            return sum((Decimal(str(v)) for v in pd.to_numeric(linhas[coluna], errors='raise').fillna(0)), Decimal(0))
        if apresentacao and apresentacao['classe'] == 'a_apurar':
            # Indício concreto sem estimativa defensável: valor desconhecido, nunca R$ 0,00.
            if deducoes: raise ValueError('a_apurar não aceita deduções')
            valor = pis = cofins = None
        elif 'valor_coluna' in calculo:
            if deducoes or any(k in calculo for k in ('base_coluna', 'pis_coluna', 'cofins_coluna')):
                raise ValueError('valor_coluna exige cálculo independente de PIS/COFINS')
            valor = dinheiro(soma(calculo['valor_coluna']))
            pis = cofins = None
        elif 'base_coluna' in calculo:
            base = soma(calculo['base_coluna'])
            pis, cofins = base * Decimal(str(calculo['aliquota_pis'])), base * Decimal(str(calculo['aliquota_cofins']))
        else:
            pis, cofins = soma(calculo['pis_coluna']), soma(calculo['cofins_coluna'])
        for d in deducoes:
            if not all(d.get(k) for k in ('motivo', 'fonte', 'competencias', 'condicao')):
                raise ValueError('Dedução exige fonte, competências e condição verificável')
            if not set(d['competencias']) <= set(linhas['_competencia']):
                raise ValueError('Dedução fora das competências do recorte')
            self.documentos[d['fonte']] = versao_arquivo(caminho(self.raiz, d['fonte']))
            pis -= Decimal(str(d['pis'])); cofins -= Decimal(str(d['cofins']))
        if pis is not None:
            valor = dinheiro(pis + cofins)
        # 2.3.14 (caso de referência, CLIENTE_910 119): memória de cálculo reproduzível. O valor do achado é o líquido do que já foi
        # escriturado, pago, pedido ou compensado (memoria.aproveitamento, com fonte); a memória confere que cada coluna
        # do valor vem da fonte ou de fórmula declarada e grava a pasta com fórmulas (bases/<id>_memoria.xlsx).
        import memoria as MEM
        mem = MEM.construir(id=id, tipo=tipo, calculo=calculo, linhas=linhas, original=original,
                            exclusoes=exclusoes, deducoes=deducoes, valor_bruto=valor, raiz=self.raiz,
                            fonte_arquivo=self.fontes[consulta]['arquivo'],
                            base_sped=self.raiz / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'sped' / 'efd_contrib',
                            apresentacao=apresentacao, data_analise=self.spec['data_analise'])
        if valor is not None and mem['aproveitado']:
            bruto_reg = Decimal(str(valor))
            valor = dinheiro(Decimal(str(mem['liquido'])))
            if pis is not None and bruto_reg > 0:      # PIS e COFINS líquidos na mesma proporção do aproveitamento
                fator = Decimal(str(valor)) / bruto_reg
                pis, cofins = pis * fator, cofins * fator
        if valor is not None and valor < 0: raise ValueError('Achados devem ter valor positivo')
        if apresentacao and apresentacao.get('faixa'):
            piso, teto = apresentacao['faixa']
            if valor is None or not (Decimal(str(piso)) <= Decimal(str(valor)) <= Decimal(str(teto))):
                raise ValueError(f'{id}: valor estimado fora da faixa declarada')
        dif = None if aprovado is None or valor is None else dinheiro(Decimal(str(valor)) - Decimal(str(aprovado)))
        motivos = list(pendencias)
        if apresentacao and apresentacao['classe'] in ('estimada', 'a_apurar'):
            motivos.append(rotulo_pendencia(tipo, apresentacao['classe'], apresentacao.get('destrava')))
        status = decisao
        if decisao != 'cancelado' and dif and not (causa or '').strip():
            motivos.append('Diferença sem causa documentada')
            status = 'pendente'
        if not bloco_m or bloco_m.get('status') not in ('conferido', 'nao_aplicavel') or not bloco_m.get('fonte'):
            if decisao != 'cancelado':
                motivos.append('Confronto do bloco M pendente')
                status = 'pendente'
        elif bloco_m['status'] == 'conferido':
            fonte = bloco_m['fonte']
            self.documentos[fonte] = versao_arquivo(caminho(self.raiz, fonte))
        if motivos and status != 'cancelado':
            status = 'pendente'
        if status == 'pendente' and not motivos:
            motivos.append(causa or 'Aguarda decisão técnica')
        if status == 'aprovado':
            for a in self.achados:
                mesma_base = (a['fonte']['arquivo'] == self.fontes[consulta]['arquivo']
                              and self.spec['consultas'][a['consulta']]['aba_base'] == self.spec['consultas'][consulta]['aba_base'])
                if mesma_base and a['status'] == 'aprovado' and a['tipo'] == tipo and ids.intersection(a['linhas_origem']):
                    raise ValueError(f'Sobreposição entre {a["id"]} e {id}; resolver antes de somar')
        base = self.saida / 'bases' / f'{id}.xlsx'
        gravar_base(base, linhas)
        if usados:
            # cada linha excluída leva o motivo (nenhuma linha some sem rastro)
            motivo_de = {n: e['motivo'] for e in ex for n in e['linhas']}
            fora_df = original[original['_linha_origem'].isin(usados)].copy()
            fora_df.insert(0, 'Motivo da exclusão', [motivo_de.get(int(n), '') for n in fora_df['_linha_origem']])
            fora_df.insert(1, 'Linha na fonte', [int(n) for n in fora_df['_linha_origem']])
            gravar_base(self.saida / 'bases' / f'{id}_excluidos.xlsx', fora_df)
        mem_out = MEM.sem_registros(mem)
        if valor is not None and decisao != 'cancelado':
            parcial = {'id': id, 'tipo': tipo, 'calculo': calculo, 'apresentacao': apresentacao, 'deducoes': list(deducoes),
                       'status': status}
            pasta = MEM.gravar_pasta(self.saida / 'bases' / f'{id}_memoria.xlsx', parcial, mem, linhas, exclusoes=ex,
                                     carteira=(self.spec.get('carteira') or {}).get(id), data_analise=self.spec['data_analise'])
            mem_out['pasta'] = {k: pasta[k] for k in ('arquivo', 'sha256', 'celula_valor', 'celula_liquido', 'valor_formula')}
            prob = MEM.conferir_avaliacao(dict(pasta['avaliacao'], valor=pasta['valor_formula']), valor)
            mem_out['problemas'] += [{'codigo': 'MEMORIA_NAO_RECONSTROI', 'mensagem': m} for m in prob]
            if pasta.get('resumo') and not prob:
                # P1-11: o Sumário leva o resumo; o pacote, a completa. Só com a completa íntegra (CLIENTE_910: a memória que não
                # reconstrói o valor repetia o mesmo erro pelo resumo)
                mem_out['pasta']['resumo'] = pasta['resumo']
                mem_out['problemas'] += [{'codigo': 'MEMORIA_NAO_RECONSTROI', 'mensagem': f'resumo: {m}'}
                                         for m in MEM.conferir_pasta(pasta['resumo']['arquivo'], valor)]
        achado = {'id': id, 'tipo': tipo, 'consulta': consulta, 'fonte': self.fontes[consulta], 'memoria': mem_out,
            'pendencias': motivos, 'origem': (evidencia or {}).get('aba_origem', self.spec['consultas'][consulta]['aba_base']), 'filtros': filtros, 'exclusoes': ex,
            'competencias': sorted(linhas['_competencia'].unique()), 'linhas_origem': sorted(int(x) for x in ids),
            'calculo': calculo, 'deducoes': list(deducoes), 'pis': dinheiro(pis) if pis is not None else None,
            'cofins': dinheiro(cofins) if cofins is not None else None,
            'valor': valor, 'aprovado': aprovado, 'diferenca': dif, 'causa': causa, 'status': status,
            'bloco_m': bloco_m, 'base': str(base), 'base_sha256': hash_base(base), 'colunas': [str(c) for c in linhas.columns if not str(c).startswith('_')],
            'evidencia': evidencia, 'apresentacao': apresentacao, 'revisao_painel': revisado}
        if valor is not None and decisao != 'cancelado' and not mem_out.get('problemas'):
            # A consulta já está recortada. Fixar a demonstração antes da assinatura,
            # sem passar pela apresentação nem interpretar o texto comercial.
            from qualidade_comercial import confronto_assinado
            confronto = confronto_assinado(self.saida, dict(achado, base=base.resolve()))
            if confronto:
                mem_out['confronto'] = confronto
        if (self.spec.get('demonstracao_conjunta') or investigacao is not None) and not revisado:
            quadro = demonstracao_conjunta(self, achado, investigacao)
            mem_out['demonstracao'] = quadro
            if self.spec.get('demonstracao_conjunta'):
                destino = self.saida / 'demonstracoes' / f'{id}.json'
                if not destino.exists() or destino.read_text(encoding='utf8') != json.dumps(quadro, ensure_ascii=False, indent=2):
                    salvar_json(destino, quadro)
        self.achados.append(achado)

    def finalizar(self, *, gravar=True):
        # Total confirmado: somente aprovados. Estimadas e "a apurar" ficam fora, inclusive do subtotal conjunto.
        # Hipótese juridicamente impedida (apresentacao.impedimento) nunca é crédito confirmado: o valor teórico vai em
        # `totais_impedido`, separado de qualquer total (25/11/2026).
        total = {t: dinheiro(sum(Decimal(str(a['valor'])) for a in self.achados if a['tipo'] == t and a['status'] == 'aprovado'
                                 and not achado_impedido(a)))
                 for t in ('Oportunidade', 'Risco')}
        total_impedido = {t: dinheiro(sum(Decimal(str(a['valor'])) for a in self.achados if a['tipo'] == t
                                          and a['status'] != 'cancelado' and achado_impedido(a) and a['valor'] is not None))
                          for t in ('Oportunidade', 'Risco')}
        ids = {a['id'] for a in self.achados}
        # 2.3.0: sobreposição tipada; id de outro ticket vale no teste por ticket (DIAG_V2_TESTE_PARCIAL) e é conferido
        # na junção (112: R24 contido no R1 não podia ser declarado e o total de riscos somou os dois)
        import os as _os
        import totalizacao as TZ
        todos = ids
        if _os.environ.get('DIAG_V2_TESTE_PARCIAL') == '1':
            todos = None                   # outro produtor ainda aberto: a existência fica para a junção
            ext = _os.environ.get('DIAG_V2_IDS_EXTERNOS')
            if ext and Path(ext).is_file():  # 2.3.6: todos os outros concluídos: o id de outro ticket já tem de existir
                todos = ids | set(json.loads(Path(ext).read_text(encoding='utf-8')))
        erros = TZ.validar(self.achados, todos)
        if erros:
            raise ValueError(' | '.join(erros[:5]))
        vivos = [a for a in self.achados if a['status'] != 'cancelado' and not achado_impedido(a)]
        totalizacao = {t: {'confirmado': TZ.totalizar([a for a in vivos if a['tipo'] == t and a['status'] == 'aprovado']),
                           'estimado': TZ.totalizar([a for a in vivos if a['tipo'] == t and a['status'] == 'pendente'
                                                     and (a.get('apresentacao') or {}).get('classe') == 'estimada'])}
                       for t in ('Oportunidade', 'Risco')}
        reg = {'versao': 1, 'especificacao': str(self.spec_path), 'data_analise': self.spec['data_analise'],
               'corte': self.corte.isoformat(), 'fontes': self.fontes, 'achados': self.achados, 'totais': total,
               'totais_impedido': total_impedido, 'totalizacao': totalizacao,
               'motor_sha256': hash_base(Path(__file__)),
               'consultas': self.spec['consultas'], 'parametros_analise': parametros_analise(self.spec),
               'documentos': self.documentos}
        recortes = caminho(self.raiz, self.spec['recortes'])
        reg['recortes_sha256'] = hashlib.sha256(recortes.read_bytes()).hexdigest() if recortes.exists() else None
        if gravar:
            salvar_json(self.saida / 'achados.json', reg)
        return reg


def executar_recortes(ctx):
    modulo = caminho(ctx.raiz, ctx.spec['recortes'])
    if modulo.suffix != '.py': raise ValueError('recortes deve indicar um módulo Python do cliente')
    obj = types.ModuleType('recortes_cliente')
    obj.__file__ = str(modulo)
    exec(compile(modulo.read_bytes(), str(modulo), 'exec'), obj.__dict__)
    obj.levantar(ctx)


def levantar(especificacao):
    import metricas as MET
    with MET.medir('motor', especificacao=Path(especificacao).name) as m:
        ctx = Contexto(especificacao)
        executar_recortes(ctx)
        reg = ctx.finalizar()
        m.update(achados=len(reg.get('achados') or []))
    return reg


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('especificacao')
    args = parser.parse_args()
    resultado = levantar(args.especificacao)
    print(json.dumps({'totais': resultado['totais'], 'achados': len(resultado['achados'])}, ensure_ascii=False))
