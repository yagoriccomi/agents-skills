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
from contrato import carregar_spec, caminho, dinheiro, hash_base, origens_consulta, parametros_analise, salvar_json, versao_arquivo


def corte_cinco_anos(data_analise):
    d = date.fromisoformat(data_analise)
    return date(d.year - 5, d.month, 1)


def gravar_base(arquivo, df):
    """Só cria bases novas; nunca abre/salva o .xlsm com openpyxl."""
    if arquivo.with_name('~$' + arquivo.name).exists(): raise ValueError(f'Base aberta no Excel: {arquivo}')
    if arquivo.exists():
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


GRAUS = ('Baixo', 'Médio', 'Alto')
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
        self.verificar_conteudo = False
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
            arquivos = origens_consulta(self.raiz, cfg['arquivo'], self.saida_cliente)
            if len(arquivos) != 1:
                raise ValueError(f'{codigo}: esperada uma origem, encontradas {len(arquivos)}')
            arquivo = arquivos[0].resolve()
            if not arquivo.is_relative_to(self.raiz): raise ValueError('Origem fora do cliente')
            st = arquivo.stat()
            identidade = [str(arquivo), cfg['aba_base'], st.st_size, st.st_mtime_ns]
            versao = hashlib.sha256(json.dumps(identidade).encode()).hexdigest()
            conteudo = hash_base(arquivo) if self.verificar_conteudo else None
            cache = self.cache / f'{codigo}_{versao}_{conteudo}.pkl' if conteudo else self.cache / f'{codigo}_{versao}.pkl'
            if cache.exists():
                # Cache local produzido por este motor; não importar caches de terceiros.
                with cache.open('rb') as f: payload = pickle.load(f)
            else:
                wb = openpyxl.load_workbook(arquivo, read_only=True, data_only=True)
                try:
                    it = wb[cfg['aba_base']].iter_rows(values_only=True)
                    cab = list(next(it))
                    if any(c is None for c in cab) or len(cab) != len(set(cab)):
                        raise ValueError(f'{codigo}: cabeçalho vazio ou duplicado')
                    payload = {'dados': pd.DataFrame(it, columns=cab), 'abas': wb.sheetnames}
                finally: wb.close()
                if (arquivo.stat().st_size, arquivo.stat().st_mtime_ns) != (st.st_size, st.st_mtime_ns):
                    raise ValueError('Origem mudou durante a leitura')
                cache.parent.mkdir(parents=True, exist_ok=True)
                temporario = cache.with_suffix('.' + uuid.uuid4().hex + '.tmp')
                with temporario.open('wb') as f: pickle.dump(payload, f)
                temporario.replace(cache)
                self.leituras += 1
            df = payload['dados'].copy()
            df['_linha_origem'] = range(2, len(df) + 2)
            p = pd.to_datetime(df[cfg['coluna_periodo']], errors='coerce')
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
                  deducoes=(), pendencias=(), apresentacao=None):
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
        if valor is not None and valor < 0: raise ValueError('Achados devem ter valor positivo')
        if apresentacao and apresentacao.get('faixa'):
            piso, teto = apresentacao['faixa']
            if valor is None or not (Decimal(str(piso)) <= Decimal(str(valor)) <= Decimal(str(teto))):
                raise ValueError(f'{id}: valor estimado fora da faixa declarada')
        dif = None if aprovado is None or valor is None else dinheiro(Decimal(str(valor)) - Decimal(str(aprovado)))
        motivos = list(pendencias)
        if apresentacao and apresentacao['classe'] in ('estimada', 'a_apurar'):
            motivos.append('Oportunidade estimada — pendente de validação' if apresentacao['classe'] == 'estimada'
                           else 'Oportunidade identificada — valor a apurar: ' + apresentacao['destrava'])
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
        if usados: gravar_base(self.saida / 'bases' / f'{id}_excluidos.xlsx', original[original['_linha_origem'].isin(usados)])
        self.achados.append({'id': id, 'tipo': tipo, 'consulta': consulta, 'fonte': self.fontes[consulta],
            'pendencias': motivos, 'origem': (evidencia or {}).get('aba_origem', self.spec['consultas'][consulta]['aba_base']), 'filtros': filtros, 'exclusoes': ex,
            'competencias': sorted(linhas['_competencia'].unique()), 'linhas_origem': sorted(int(x) for x in ids),
            'calculo': calculo, 'deducoes': list(deducoes), 'pis': dinheiro(pis) if pis is not None else None,
            'cofins': dinheiro(cofins) if cofins is not None else None,
            'valor': valor, 'aprovado': aprovado, 'diferenca': dif, 'causa': causa, 'status': status,
            'bloco_m': bloco_m, 'base': str(base), 'base_sha256': hash_base(base), 'colunas': [str(c) for c in linhas.columns if not str(c).startswith('_')],
            'evidencia': evidencia, 'apresentacao': apresentacao, 'revisao_painel': revisado})

    def finalizar(self, *, gravar=True):
        # Total confirmado: somente aprovados. Estimadas e "a apurar" ficam fora, inclusive do subtotal conjunto.
        total = {t: dinheiro(sum(Decimal(str(a['valor'])) for a in self.achados if a['tipo'] == t and a['status'] == 'aprovado'))
                 for t in ('Oportunidade', 'Risco')}
        ids = {a['id'] for a in self.achados}
        for a in self.achados:
            for outro in ((a.get('apresentacao') or {}).get('sobreposicao') or []):
                if outro not in ids: raise ValueError(f"{a['id']}: sobreposição com achado inexistente {outro}")
        reg = {'versao': 1, 'especificacao': str(self.spec_path), 'data_analise': self.spec['data_analise'],
               'corte': self.corte.isoformat(), 'fontes': self.fontes, 'achados': self.achados, 'totais': total,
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
    ctx = Contexto(especificacao)
    executar_recortes(ctx)
    return ctx.finalizar()


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('especificacao')
    args = parser.parse_args()
    resultado = levantar(args.especificacao)
    print(json.dumps({'totais': resultado['totais'], 'achados': len(resultado['achados'])}, ensure_ascii=False))
