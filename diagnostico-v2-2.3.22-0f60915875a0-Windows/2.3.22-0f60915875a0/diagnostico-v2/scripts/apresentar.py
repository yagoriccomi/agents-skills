"""Monta uma apresentação a partir de uma versão concluída e de um layout do cliente."""
import argparse
from contextlib import nullcontext
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrato import caminho, hash_base, salvar_json, versao_skill
from montagem_spec import preparar_layout
from validar_iss import validar as validar_iss
from frentes import estado_cobertura, faixa_cobertura
from conferir_termo import conferir_termo


def trava_excel_opcional(empresa, tarefa):
    """EXPERIMENTAL e OPT-IN. Com EXCELCTL_PATH (pasta que contém o pacote `excelctl`, o controlador de Excel), a montagem espera a vez do
    Excel da máquina (mutex COM compartilhado com o controlador e com os outros clientes da trava). Sem a variável, ou com
    EXCELCTL_DESLIGADO=1, não muda nada: comportamento de sempre. Dentro de uma tarefa do próprio controlador a trava é dispensada
    (já é do controlador). EXCELCTL_PATH inválido é erro visível, nunca ignorado."""
    caminho_ctl = os.environ.get('EXCELCTL_PATH')
    if not caminho_ctl or os.environ.get('EXCELCTL_DESLIGADO') == '1':
        return nullcontext()
    if not (Path(caminho_ctl) / 'excelctl' / 'cliente.py').is_file():
        raise ValueError(f'EXCELCTL_PATH não contém o pacote excelctl: {caminho_ctl}')
    sys.path.insert(0, caminho_ctl)
    from excelctl.cliente import trava_excel
    raiz = os.environ.get('EXCELCTL_RAIZ') or os.environ.get('EXCELCTL_RAIZ_PADRAO') or str(Path(os.environ.get('LOCALAPPDATA', '.')) / 'ExcelControlador')
    return trava_excel(raiz, empresa=empresa, tarefa=tarefa, espera_s=int(os.environ.get('EXCELCTL_ESPERA_S', '1800')))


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
    # Identifica o motor de evidências que monta esta tentativa e o compara com a skill que fez o diagnóstico.
    atual = versao_skill(Path(__file__).resolve().parent.parent)
    usada = meta.get('versao_skill') or {}
    status = {'versao_analise': versao, 'tentativa': tentativa.name, 'layout': str(layout),
              'versao_skill': {'manifesto_sha256': atual['manifesto_sha256'], 'commit': atual['commit'],
                               'release': atual['release'], 'motor_evidencias': atual['grupos']['motor_evidencias'],
                               'diagnostico_manifesto_sha256': usada.get('manifesto_sha256'),
                               'diagnostico_motor_evidencias': (usada.get('grupos') or {}).get('motor_evidencias')}}
    if usada and usada.get('manifesto_sha256') != atual['manifesto_sha256']:
        # Aviso, não bloqueio: a skill mudou entre o diagnóstico e a apresentação. Fica registrado em cada tentativa.
        status['aviso_versao_skill'] = ('A skill desta montagem difere da usada no diagnóstico'
                                        + ('' if usada.get('grupos', {}).get('motor_evidencias') != atual['grupos']['motor_evidencias']
                                           else ' (o motor de evidências é o mesmo)'))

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
        with log.open('w', encoding='utf-8') as f, trava_excel_opcional(str(meta.get('cliente') or ''), 'montar:' + versao):
            processo = subprocess.run(comando, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
        if processo.returncode:
            raise RuntimeError(f'Montagem retornou {processo.returncode}. Detalhes em {log}')
        resultado = Path(plano['candidato'])
        prova = ler(Path(plano['conferencia']))
        if not resultado.is_file() or prova['falhas'] != 0 or prova['totais'] != plano['totais']:
            raise ValueError('Resultado ou conferência incompatível com a apresentação')
        # Conferência OBRIGATÓRIA do Termo contra o registro (confirmadas, valores, total, estimadas fora, faixa). Falha reprova a apresentação.
        falhas_termo, avisos_termo = conferir_termo(resultado, plano, reg_json)
        if falhas_termo:
            raise ValueError('Termo inconsistente com o registro: ' + ' | '.join(falhas_termo[:4]))
        if avisos_termo:
            prova['termo_avisos'] = avisos_termo
            salvar_json(Path(plano['conferencia']), prova)
        # Gate de cobertura: sem cobertura completa o Sumário sai, mas PRELIMINAR e NÃO VALIDADO (valores confirmados e estimados
        # continuam separados). O rótulo vai ao estado, à conferência e a um aviso ao lado do arquivo.
        rotulo = estado_cobertura(reg_json)
        if rotulo != 'cobertura_completa':
            cob = reg_json.get('validacao_cobertura')
            pend = (cob or {}).get('pendencias') or [{'tipo': 'COBERTURA_NAO_VERIFICADA',
                                                      'mensagem': 'a versão não traz validacao_cobertura (anterior ao gate)'}]
            aviso = tentativa / 'PRELIMINAR - NAO VALIDADO.txt'
            aviso.write_text('Sumário PRELIMINAR, NÃO VALIDADO: a cobertura de consultas e frentes não está completa.\n'
                             'Não encaminhar como diagnóstico integralmente validado.\n\n'
                             + '\n'.join(f"- {p['tipo']}: {p['mensagem']}" for p in pend) + '\n', encoding='utf-8')
            prova['cobertura'] = rotulo
            salvar_json(Path(plano['conferencia']), prova)
            print(f'ATENÇÃO: apresentação PRELIMINAR, NÃO VALIDADA ({len(pend)} pendência(s) de cobertura). Ver {aviso}', file=sys.stderr)
        registrar('concluída', arquivo=str(resultado), conferencia=plano['conferencia'], log=str(log), cobertura=rotulo)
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
