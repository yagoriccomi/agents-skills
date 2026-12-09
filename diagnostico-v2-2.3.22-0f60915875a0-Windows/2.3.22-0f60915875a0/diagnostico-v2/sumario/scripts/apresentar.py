"""Gera uma apresentação isolada com uma linha e uma evidência por ID aprovado."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import uuid
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pool

principal = Path(__file__).resolve().parents[2] / 'scripts'
sys.path.insert(0, str(principal))
from contrato import carregar_spec, caminho, hash_base, parametros_analise, salvar_json, versao_arquivo
from montagem_spec import preparar_layout


def ler(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def validar_parcial(pacote, registro, id):
    spec_path = pacote / 'especificacao.json'
    spec, raiz, saida = carregar_spec(spec_path)
    if (saida != pacote or registro['especificacao'] != str(spec_path)
            or parametros_analise(spec) != registro['parametros_analise']
            or hash_base(caminho(raiz, spec['recortes'])) != registro['recortes_sha256']):
        raise ValueError('Especificação ou recortes divergentes do registro parcial')
    ativos = [a for a in registro['achados'] if a['status'] == 'aprovado']
    if [a['id'] for a in ativos] != [id]:
        raise ValueError('O teste parcial exige um único achado aprovado correspondente ao ID informado')
    for relativo, versao in registro['documentos'].items():
        if versao_arquivo(caminho(raiz, relativo)) != versao:
            raise ValueError(f'Documento alterado: {relativo}')
    a = ativos[0]
    cfg = spec['consultas'][a['consulta']]
    fonte = caminho(raiz, a['fonte']['arquivo'])
    identidade = [str(fonte), cfg['aba_base'], *versao_arquivo(fonte)]
    if hashlib.sha256(json.dumps(identidade).encode()).hexdigest() != a['fonte']['versao']:
        raise ValueError('Consulta diferente da versão parcial')
    return raiz


def vba(path):
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n) for n in z.namelist() if n.lower().endswith('/vbaproject.bin')}


def conferir_fontes(resultado, plano):
    """Segue os vínculos persistidos da aba até a definição do cache do Excel."""
    import posixpath
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(resultado) as z:
        def relacoes(parte):
            d, n = posixpath.split(parte)
            rel = ET.fromstring(z.read(posixpath.join(d, '_rels', n + '.rels')))
            return {r.get('Id'): posixpath.normpath(posixpath.join(d, r.get('Target'))).lstrip('/')
                    for r in rel if r.get('TargetMode') != 'External'}
        def rel_id(elem):
            return elem.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
        wb = ET.fromstring(z.read('xl/workbook.xml'))
        destinos = relacoes('xl/workbook.xml')
        abas = {s.get('name'): destinos[rel_id(s)] for s in wb.findall('.//{*}sheet')}
        caches = {s.get('cacheId'): destinos[rel_id(s)] for s in wb.findall('.//{*}pivotCache')}
        for linha in plano['linhas']:
            a = linha['componentes'][0]
            if a['evidencia']['tipo'] != 'consulta':
                continue
            tabelas = [p for p in relacoes(abas[a['base_aba']]).values() if p.startswith('xl/tables/')]
            tabela = next(t for p in tabelas if (t := ET.fromstring(z.read(p))).get('name') == a['tabela'])
            origens = [p for p in relacoes(abas[a['aba']]).values() if p.startswith('xl/pivotTables/')]
            if not origens:
                raise ValueError(f"{a['id']}: dinâmica ausente no arquivo salvo")
            for parte in origens:
                pivot = ET.fromstring(z.read(parte))
                cache = ET.fromstring(z.read(caches[pivot.get('cacheId')]))
                fonte = cache.find('.//{*}worksheetSource')
                if (fonte is None or fonte.get('sheet') != a['base_aba'] or
                        fonte.get('ref') != tabela.get('ref') or any(k.endswith('}id') for k in fonte.attrib)):
                    raise ValueError(f"{a['id']}: cache sem vínculo interno com a tabela recortada")
        if any(p.startswith('xl/externalLinks/') for p in z.namelist()):
            raise ValueError('Vínculo externo persistido no arquivo salvo')


def categorias_pool(registro, cfg):
    """Categorias do plano do Pool: as dos achados aprovados e as das estimadas listadas no layout (com zero confirmado
    o plano não ficava com categoria e a montagem reprovava com "uma tabela distinta por tipo ativo")."""
    listados = {c for l in cfg['linhas'] for c in l['componentes']}
    return sorted({a['tipo'] for a in registro['achados'] if a['status'] == 'aprovado' or a['id'] in listados})
def apresentar(pacote, layout, parcial=None):
    pacote = Path(pacote).resolve()
    arquivo = pacote / 'achados.json'
    assinatura = hash_base(arquivo)
    registro = ler(arquivo)
    if parcial:
        if (pacote / 'diagnostico.json').exists():
            raise ValueError('Use o modo versionado para pacotes de diagnóstico')
        raiz = validar_parcial(pacote, registro, parcial)
        pasta = pacote.parent / 'apresentacoes_parciais' / pacote.name
    else:
        meta = ler(pacote / 'diagnostico.json')
        if (meta['estado'] != 'concluído' or meta['versao_analise'] != pacote.name
                or pacote.parent.name != 'diagnosticos' or meta['registro_sha256'] != assinatura):
            raise ValueError('Versão incompleta ou registro divergente')
        raiz = Path(meta['raiz_cliente'])
        pasta = pacote.parent.parent / 'apresentacoes' / pacote.name
    tentativa = pasta / uuid.uuid4().hex
    tentativa.mkdir(parents=True)
    def estado(valor, **extras):
        dados = dict(estado=valor, tentativa=tentativa.name, origem=str(pacote),
                     teste_parcial=parcial, registro_sha256=assinatura, **extras)
        salvar_json(tentativa / 'estado.json', dados)
        salvar_json(pasta / 'estado.json', dados)
    estado('em montagem')
    try:
        layout = caminho(raiz, Path(layout).resolve())
        cfg = ler(layout)
        if cfg.get('cancelados') or any(len(l['componentes']) != 1 for l in cfg['linhas']):
            raise ValueError('O Sumário exige uma linha individual por achado aprovado')
        modelo = caminho(raiz, cfg['modelo'])
        eh_pool = pool.identificar(modelo)
        if eh_pool:
            # preparar_layout valida a cobertura por categoria. Aqui os grupos são
            # apenas metadados do plano; o Excel recebe uma única grade.
            categorias = categorias_pool(registro, cfg)
            cfg.update(sumario={'aba': pool.GRADE, 'tabelas': [
                {'tipo': tipo, 'nome': tipo} for tipo in categorias]},
                termo=None, abas_remover=[], abas_muito_ocultas=[], destino=cfg['modelo'])
        plano = preparar_layout(cfg, raiz, tentativa, registro, layout, None if parcial else pacote)
        plano['registro'] = str(arquivo)
        modelo = Path(plano['modelo'])
        nome = Path(cfg['destino']).name
        if modelo.suffix.lower() not in ('.xlsx','.xlsm') or Path(nome).suffix.lower() != modelo.suffix.lower():
            raise ValueError('Preserve a extensão do modelo Excel')
        resultado = tentativa / nome
        plano['candidato'] = str(resultado)
        if eh_pool:
            pool.preparar(modelo, plano)
            plano['sumario']['tabelas'] = []
            plano['frentes_fora'] = pool.completar_riscos_fora_da_grade(
                cfg.get('frentes_fora_da_grade') or [], plano['pendentes_validacao'])
            # 2.3.14 (caso de referência): frente fora da grade com valor leva a memória de cálculo do motor, conferida
            import montagem_spec as MS
            conferida = getattr(MS, '_memoria_conferida', None)   # só a diagnostico-v2 tem a memória; a V1 segue como era
            plano['exige_memoria'] = bool(conferida)
            por_id = {a['id']: a for a in registro['achados']}
            for f in plano['frentes_fora']:
                a = por_id.get(f.get('id')) or {}
                # 2.3.16 (caso de referência): nome próprio; "pasta" é a pasta das apresentações, usada por estado() se a montagem
                # falhar depois daqui (TypeError dict / str)
                pmem = (a.get('memoria') or {}).get('pasta') or {}
                pmem = pmem.get('resumo') or pmem                      # 2.3.16 (P1-11): memória grande vai pelo resumo
                f['memoria'] = conferida(f.get('id'), pmem.get('arquivo'), pmem.get('sha256'), f.get('valor'),
                                         pacote) if conferida and f.get('valor') is not None else None
                f['memoria_aba'] = ('Mem ' + str(f.get('id')))[:31]
            cob = registro.get('validacao_cobertura') or {}
            if cob.get('cobertura') != 'cobertura_completa':
                plano['faixa_preliminar'] = (f"PRELIMINAR — NÃO VALIDADO · cobertura incompleta ({len(cob.get('pendencias') or [])} pendências) · "
                                             f"total confirmado R$ {plano['totais']['Oportunidade'] + plano['totais']['Risco']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                                             + ' · as linhas marcadas como estimadas ficam fora do total confirmado e do Termo'
                                             + (' · teses não pacificadas aprovadas (via judicial, fora do total confirmado) R$ '
                                                + f"{sum((plano.get('totais_nao_pacificado') or {}).values()):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                                                if any((plano.get('totais_nao_pacificado') or {}).values()) else ''))
            plano['nome_frentes_fora'] = pool.FORA
            plano['nota_frentes_fora'] = cfg.get('nota_frentes_fora_da_grade', '')
            plano['fundamentacao'] = cfg.get('fundamentacao_tecnica') or []    # P1-28: aba "Fundamentação técnica"
        salvar_json(tentativa / 'montagem.json', plano)
        comando = ['pwsh','-NoProfile','-File',str(Path(__file__).with_name('montar.ps1')),
                   '-Plano',str(tentativa / 'montagem.json')]
        with (tentativa / 'montagem.log').open('w',encoding='utf-8') as log:
            if eh_pool:
                rc = pool.executar_excel(plano, comando, log)
            else:
                rc = subprocess.run(comando, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT).returncode
        if rc:
            raise RuntimeError(f'Falha do Excel. Consulte {tentativa / "montagem.log"}')
        prova = ler(tentativa / 'conferencia.json')
        if prova['falhas'] or prova['totais'] != plano['totais'] or hash_base(arquivo) != assinatura:
            raise ValueError('Conferência da apresentação divergente')
        if eh_pool:
            pool.conferir(modelo, resultado, plano)
        conferir_fontes(resultado, plano)
        if modelo.suffix.lower()=='.xlsm' and vba(modelo) and not vba(resultado):
            raise ValueError('Projeto VBA do modelo ausente no resultado')
        estado('concluída', arquivo=str(resultado))
        return resultado
    except Exception as erro:
        estado('falhou', erro=str(erro))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pacote')
    parser.add_argument('layout')
    parser.add_argument('--teste-parcial', metavar='ID')
    args = parser.parse_args()
    print(apresentar(args.pacote, args.layout, args.teste_parcial))
