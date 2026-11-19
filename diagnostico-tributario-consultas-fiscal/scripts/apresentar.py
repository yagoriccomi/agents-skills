"""Monta uma apresentação a partir de uma versão concluída e de um layout do cliente."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrato import caminho, hash_base, salvar_json
from montagem_spec import preparar_layout
from validar_iss import validar as validar_iss


def ler(arquivo):
    return json.loads(arquivo.read_text(encoding='utf-8-sig'))


def apresentar(pacote, layout):
    pacote = Path(pacote).resolve()
    meta = ler(pacote / 'diagnostico.json')
    versao = meta['versao_analise']
    if meta['estado'] != 'concluído' or versao != pacote.name or pacote.parent.name != 'diagnosticos':
        raise ValueError('Selecione uma versão concluída do diagnóstico')
    pasta = pacote.parent.parent / 'apresentacoes' / versao
    tentativa = pasta / uuid.uuid4().hex
    tentativa.mkdir(parents=True, exist_ok=False)
    status = {'versao_analise': versao, 'tentativa': tentativa.name, 'layout': str(layout)}

    def registrar(estado, **dados):
        situacao = dict(status, estado=estado, **dados)
        salvar_json(tentativa / 'estado.json', situacao)
        salvar_json(pasta / 'estado.json', situacao)

    registrar('em montagem')
    try:
        registro = pacote / 'achados.json'
        if hash_base(registro) != meta['registro_sha256']:
            raise ValueError('Integridade do registro da versão não confere')
        raiz = Path(meta['raiz_cliente'])
        reg_json = ler(registro)
        if 'iss' not in reg_json or not any(k.endswith('iss_avaliacao.json') for k in reg_json.get('documentos_arquivados', {})):
            raise ValueError('ISS-OMITIDA: a versão do diagnóstico não traz a avaliação do ISS (versão anterior à regra). '
                             'Rode iss_base.py e diagnosticar.py de novo antes de apresentar.')
        falhas_iss = validar_iss(raiz)
        if falhas_iss:
            raise ValueError('Conferência ISS reprovada: ' + ' | '.join(falhas_iss[:3]))
        layout = caminho(raiz, Path(layout).resolve())
        spec = ler(layout)
        # A especificação pode ser compartilhada; apenas os campos de apresentação são consumidos.
        plano = preparar_layout(spec, raiz, tentativa, ler(registro), layout, pacote)
        log = tentativa / 'montagem.log'
        comando = ['pwsh', '-NoProfile', '-File', str(Path(__file__).with_name('montar.ps1')),
                   '-Plano', str(tentativa / 'montagem.json')]
        with log.open('w', encoding='utf-8') as f:
            processo = subprocess.run(comando, stdout=f, stderr=subprocess.STDOUT)
        if processo.returncode:
            raise RuntimeError(f'Montagem retornou {processo.returncode}. Detalhes em {log}')
        resultado = Path(plano['candidato'])
        prova = ler(Path(plano['conferencia']))
        if not resultado.is_file() or prova['falhas'] != 0 or prova['totais'] != plano['totais']:
            raise ValueError('Resultado ou conferência incompatível com a apresentação')
        registrar('concluída', arquivo=str(resultado), conferencia=plano['conferencia'], log=str(log))
        return resultado
    except Exception as erro:
        registrar('falhou', erro=str(erro), arquivos=[p.name for p in tentativa.iterdir() if p.is_file() and p.name != 'estado.json'])
        raise


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('pacote', help='Diretório da versão concluída')
    p.add_argument('layout', help='Arquivo JSON com o layout do cliente')
    args = p.parse_args()
    print(apresentar(args.pacote, args.layout))
