# -*- coding: utf-8 -*-
"""Fechamento do diagnóstico num comando só, em ordem fixa (AO03, D-06).

Uso:  python -I -X utf8 fechar.py "<especificacao.json>" [--sem-central | --central] [--validar-so]
                                   [--sem-preparar] [--forcar-motor]

Ordem: preparar (só se faltar a base, a preparação ou um papel 098/100/101/104/105, ou com --central; a Central
nunca roda depois dos recibos) → validar_especificacao (contrato; antes dos recibos desde 25/11/2026: a validação não
lê nada que recibos e trilhas produzem, e o erro de contrato aparece em segundos, não depois deles) → recibos_checklist
→ trilhas_auto → diagnosticar.py UMA vez → resumo → `abrir_pf.cmd` na pasta da análise.

Verificação única (25/11/2026, `verificacao.py`): cada fechamento abre um registro novo em `_base/verificacao/`; cada
arquivo é lido por inteiro e tem o SHA-256 calculado uma vez e compartilhado entre as etapas (antes: até três releituras
pelo NAS). Reconciliações de trilha com insumos idênticos são reaproveitadas (`_base/reconciliacoes/`). O resumo do
registro (arquivos verificados, bytes lidos, reaproveitamentos) vai para o `fechamento.json`.

Cada etapa roda em processo próprio (`python -I -X utf8`); tempo, código de saída e o fim de stdout/stderr ficam em
`_Análise das consultas/_base/fechamento.json`. Etapa com erro para tudo antes do motor: `[ERRO]` e código 1.
Idempotente: recibos e trilhas só regravam o que mudou; se nada mudou desde o último fechamento concluído
(especificação, recortes, base, recibos, trilhas e código da skill), o motor não roda de novo (`--forcar-motor` roda).
A monetização da Central lê a carteira: se o motor mudou a carteira, o resumo pede a nova monetização DEPOIS do motor
(ela não invalida recibos nem trilhas, que nunca usam 104/105 como evidência).

Códigos de saída: 0 versão concluída (ou validação sem erro com --validar-so); 2 versão gerada com pendências reais
(trabalho local pendente, carteira preservada); 1 erro de execução ou de insumo.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
if str(AQUI) not in sys.path:
    sys.path.insert(0, str(AQUI))

from linhas_consultas import gravar  # noqa: E402
from recibos_checklist import pastas  # noqa: E402
import verificacao  # noqa: E402

PAPEIS_CENTRAL = ('098', '100', '101', '104', '105')
CAUDA = 1500


def py():
    return [sys.executable, '-I', '-X', 'utf8']


def rodar(nome, cmd, registro, timeout=3600):
    t0 = time.time()
    try:
        # stdin=DEVNULL: sem console (agente, BAT em segundo plano) herdar o STD_INPUT_HANDLE dá WinError 6/50.
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf-8',
                           errors='replace', timeout=timeout)
        codigo, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as erro:
        codigo, out, err = 124, str(erro.stdout or ''), f'[ERRO] tempo esgotado ({timeout} s)'
    except OSError as erro:
        codigo, out, err = 127, '', f'[ERRO] não executou: {erro}'
    etapa = {'etapa': nome, 'cmd': [str(c) for c in cmd[len(py()):]], 'codigo': codigo,
             'segundos': round(time.time() - t0, 1), 'stdout': out[-CAUDA:], 'stderr': err[-CAUDA:]}
    registro['etapas'].append(etapa)
    # o registro guarda a cauda; quem chamou recebe a saída inteira (24/11/2026: os [ERRO] da validação ficavam
    # cortados pelos avisos e o fechamento parava sem dizer por quê)
    return {**etapa, 'stdout': out, 'stderr': err}


SUFIXOS_ANALISE = ('.json', '.py', '.md', '.txt')


def impressao(spec_path, raiz, base, spec):
    """Impressão digital dos insumos do motor: igual → o pacote anterior continua válido.

    Conteúdo integral de: especificação, recortes, recibos, trilhas, memória do checklist, todo arquivo de texto da pasta
    da análise (julgamento, conclusões, aprendizado, ISS…), papéis das rotinas, manifesto da base, SPEDs de
    `1. Documentos/ReceitaBX` (SHA-256 desta execução, verificacao.py) e código e referências da skill. As fontes de
    `2. Diagnóstico` entram pelo SHA-256 de cada uma gravado nas trilhas e nos recibos."""
    h = hashlib.sha256()
    an = base.parent
    from arquivos_producao import fonte
    arquivos = [Path(spec_path), fonte(raiz, spec['recortes']), base / 'recibos_checklist.json',
                base / 'trilhas' / 'trilhas_auto.json', base / 'checklist_memoria.json']
    arquivos += sorted(p for p in an.glob('*') if p.is_file() and p.suffix.lower() in SUFIXOS_ANALISE
                       and p.name not in ('carteira.json', 'carteira_automatica.json'))
    arquivos += sorted((base / 'papeis').glob('*.json'))
    arquivos += sorted(AQUI.glob('*.py')) + sorted((AQUI.parent / 'references').glob('*'))
    vistos = set()
    for p in arquivos:
        if p in vistos:
            continue
        vistos.add(p)
        h.update(str(p.name).encode() + b'\0' + (p.read_bytes() if p.is_file() else b'-') + b'\0')
    m = base / 'manifesto.json'
    if m.is_file():
        fontes = json.loads(m.read_text(encoding='utf-8')).get('fontes', {})
        h.update(json.dumps(sorted((k, v.get('sha256')) for k, v in fontes.items())).encode())
    sped = raiz / '1. Documentos' / 'ReceitaBX'
    if sped.is_dir():
        for p in sorted(x for x in sped.rglob('*') if x.is_file()):
            h.update(p.relative_to(sped).as_posix().encode() + b'\0' + verificacao.sha256(p).encode() + b'\0')
    return h.hexdigest()


VOLATEIS_CARTEIRA = {'versao_diagnostico', 'em', 'gerado_em', 'gerada_em', 'atualizado_em', 'executada_em'}
ID_PACOTE = re.compile(r'\d{8}T\d{6}Z-[0-9a-f]{12}')


def assinatura_carteira(p: Path):
    """Conteúdo da carteira sem id do pacote e horários: a Central só refaz a monetização se o conteúdo mudou
    (antes: o hash do arquivo mudava a cada motor por causa da hora e do id, e a Central regravava 104/105 à toa)."""
    if not p.is_file():
        return None

    def limpar(o):
        if isinstance(o, dict):
            return {k: limpar(v) for k, v in o.items() if k not in VOLATEIS_CARTEIRA}
        if isinstance(o, list):
            return [limpar(x) for x in o]
        if isinstance(o, str):
            return ID_PACOTE.sub('<pacote>', o)      # caminho de evidência dentro do pacote: muda a cada versão
        return o
    try:
        dados = json.loads(p.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return sha(p)
    return hashlib.sha256(json.dumps(limpar(dados), sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()


def papeis_faltando(d: Path):
    presentes = {m[1] for p in d.glob('*.xlsx') if (m := re.match(r'^(\d{3})\b', p.name))}
    return [c for c in PAPEIS_CENTRAL if c not in presentes]


def ultimo_pacote(saida: Path):
    pasta = saida / 'diagnosticos'
    if not pasta.is_dir():
        return None
    pacotes = sorted(p for p in pasta.iterdir() if (p / 'diagnostico.json').is_file())
    return pacotes[-1] if pacotes else None


def sha(p: Path):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


NOME_PF = 'ABRIR PAINEL FINAL.cmd'


def conteudo_pf(interno=False):
    """A pasta vem do próprio atalho e a publicação das junções locais, inclusive em UNC."""
    py = Path(sys.executable).resolve().with_name('python.exe')
    pasta = '%~dp0..' if interno else '%~dp0.'
    linhas = ['@echo off', 'chcp 65001 >nul', 'setlocal DisableDelayedExpansion',
              'set "PY=' + str(py).replace('%', '%%') + '"',
              r'set "SKILL=%USERPROFILE%\.agents\skills\diagnostico-v2"',
              r'set "PAINEL=%SKILL%\painel\painel-carteira.py"',
              f'set "PASTA={pasta}"',
              'if not exist "%PY%" goto indisponivel',
              'if not exist "%PAINEL%" goto indisponivel',
              'echo Abrindo o Painel Final pela publicacao local vigente...',
              '"%PY%" -I -B -X utf8 "%PAINEL%" --pasta "%PASTA%" --skill "%SKILL%"' + ('' if interno else ' --autonomo'),
              'if not errorlevel 1 exit /b 0', 'goto falha', ':indisponivel',
              'echo Python ou publicacao local indisponivel. Nenhum painel antigo foi iniciado.',
              ':falha', 'pause', 'exit /b 1']
    return ('\r\n'.join(linhas) + '\r\n').encode('utf-8')


def instalar_atalho_pf(d):
    d = Path(d).resolve(strict=True)
    if d.name != '2. Diagnóstico':
        raise ValueError('Selecione a pasta 2. Diagnóstico.')
    alvo = d / NOME_PF
    conteudo = conteudo_pf()
    if alvo.exists():
        if alvo.resolve() != alvo or alvo.read_bytes() != conteudo:
            raise ValueError('Atalho externo preservado: ' + str(alvo))
    else:
        with alvo.open('xb') as f:
            f.write(conteudo)
    return alvo


def gravar_cmd(an: Path, raiz: Path, d: Path):
    """Compatibilidade dos aceites históricos e atalho público da mesma entrada canônica."""
    if d.name == '2. Diagnóstico':
        instalar_atalho_pf(d)
    arq = an / 'abrir_pf.cmd'
    conteudo = conteudo_pf(interno=True)
    if not arq.is_file() or arq.read_bytes() != conteudo:
        arq.write_bytes(conteudo)
    return arq, None


def atualizar_atalho_pf(d: Path):
    """Preserva atalhos personalizados e arquiva a versão anterior do atalho oficial."""
    instalada = Path.home() / '.agents' / 'skills' / 'diagnostico-v2'
    if instalada.resolve() != AQUI.parent:
        return 'Ambiente isolado. Atalho original preservado.'
    instalar_atalho_pf(d)
    an = d / '_Análise das consultas'
    arq = an / 'abrir_pf.cmd'
    if not arq.is_file():
        return 'Atalho público vinculado à publicação ativa.'
    anterior = arq.read_bytes()
    if anterior == conteudo_pf(interno=True):
        return 'Atalho já vinculado à publicação ativa.'
    texto = anterior.decode('utf-8-sig')
    if (len(texto.splitlines()) != 10 or not texto.startswith('@echo off')
            or '"%PY%" -I -X utf8 "%PAINEL%" --pasta "%PASTA%" --skill "%SKILL%"' not in texto
            or not re.search(r'(?im)^set "PAINEL=[^"]+[\\/]painel-carteira\.py"\r?$', texto)
            or f'set "PASTA={str(d.resolve()).replace("%", "%%")}"' not in texto):
        return 'Atalho personalizado preservado. Use o atalho público.'
    copia = arq.with_name('abrir_pf.' + hashlib.sha256(anterior).hexdigest()[:16] + '.bak')
    if not copia.exists():
        copia.write_bytes(anterior)
    if copia.read_bytes() != anterior or arq.read_bytes() != anterior:
        raise ValueError('Atalho alterado durante a migração.')
    gravar_cmd(an, d.parent, d)
    return 'Atalho vinculado à publicação ativa.'


def resumo_pacote(pac: Path):
    est = json.loads((pac / 'diagnostico.json').read_text(encoding='utf-8'))
    out = {'pacote': str(pac), 'estado': est.get('estado'), 'cobertura': est.get('cobertura'), 'erro': est.get('erro')}
    arq = pac / 'achados.json'
    if arq.is_file():
        reg = json.loads(arq.read_text(encoding='utf-8'))
        vc = reg.get('validacao_cobertura') or {}
        out['pendencias'] = [f"{p.get('tipo')} · {p.get('chave')}: {str(p.get('mensagem'))[:160]}" for p in vc.get('pendencias', [])]
        out['checklist'] = (vc.get('checklist_execucao') or {}).get('contagem')
        cl = vc.get('cobertura_de_linhas') or {}
        out['linhas'] = {k: cl.get(k) for k in ('linhas_com_conteudo', 'linhas_com_destino_comprovado', 'abas_sem_trilha')}
        out['achados'] = len(reg.get('achados', []))
    return out


def resumo_verificacao(arq_v: Path):
    dados = verificacao.ler(arq_v)
    soma = {}
    for proc in dados.get('processos') or []:
        for k, v in proc.items():
            if isinstance(v, int):
                soma[k] = soma.get(k, 0) + v
    soma['arquivos_verificados'] = len(dados.get('arquivos') or {})
    soma['mb_lidos'] = round(soma.pop('bytes_lidos', 0) / 1e6, 1)
    return soma


def tickets_abertos(spec_path):
    """diagnostico-v2: com tracker de tickets na pasta do cliente, nada fecha enquanto um ticket abaixo de 90 (até a
    estratégia por tributo) não estiver done. Sem tracker (diagnóstico antigo), não bloqueia."""
    import tickets
    try:
        spec = json.loads(Path(spec_path).read_text(encoding='utf-8-sig'))   # mesma leitura do contrato.carregar_spec
    except (OSError, ValueError):
        return None                       # a especificação ilegível é recusada logo adiante pelo próprio contrato
    raiz = (Path(spec_path).resolve().parent / spec.get('raiz_cliente', '.')).resolve()
    try:
        return tickets.pendentes_para_fechar(raiz)
    except tickets.ErroTicket as erro:
        return [f'tracker ilegível ({erro})']


def fechar(spec_path, a):
    abertos = tickets_abertos(spec_path)
    if abertos:
        print(f'[ERRO] tickets abertos no tracker: {", ".join(abertos)}. Termine (status done com aceite) antes de fechar.')
        return 1
    spec, raiz, saida, an, d, base = pastas(spec_path)
    base.mkdir(parents=True, exist_ok=True)
    registro = {'versao': 1, 'inicio': datetime.now(timezone.utc).isoformat(timespec='seconds'),
                'especificacao': str(Path(spec_path).resolve()), 'etapas': []}
    # Registro de verificação desta execução (nunca reaproveitado entre fechamentos); as etapas herdam pela variável
    # de ambiente. Guarda os três últimos para conferência.
    pasta_v = base / 'verificacao'
    arq_v = pasta_v / (datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.json')
    verificacao.iniciar(arq_v)
    # memória por conteúdo (resultados intermediários com chave = SHA-256 dos insumos + código): _base/memo
    os.environ[verificacao.MEMO] = str(base / 'memo')
    for velho in sorted(pasta_v.glob('*.json'))[:-3]:
        try:
            velho.unlink()
        except OSError:
            pass
    registro['verificacao'] = {'registro': arq_v.name}
    arq_reg = base / 'fechamento.json'
    anterior = {}
    if arq_reg.is_file():
        try:
            anterior = json.loads(arq_reg.read_text(encoding='utf-8'))
        except (OSError, ValueError) as erro:
            print(f'[AVISO] fechamento.json anterior ilegível ({erro})')
    def parar(msg, codigo=1):
        registro['resultado'] = {'codigo': codigo, 'mensagem': msg}
        verificacao.salvar()
        registro['verificacao'].update(resumo_verificacao(arq_v))
        gravar(arq_reg, registro)
        print(f'[ERRO] {msg} (detalhe em {arq_reg})')
        return codigo

    # 1. preparação (Central, base, rotinas): antes de qualquer recibo
    faltam = papeis_faltando(d)
    precisa = (a.central or not (base / 'preparacao.json').is_file() or not (base / 'manifesto.json').is_file()
               or (faltam and not a.sem_central))
    if a.sem_preparar or not precisa:
        registro['etapas'].append({'etapa': 'preparar', 'codigo': 0, 'segundos': 0,
                                   'estado': 'pulada' if a.sem_preparar else 'em cache'})
        if faltam:
            print(f"[AVISO] papéis da Central ausentes: {', '.join(faltam)}")
    else:
        prep = AQUI / 'preparar.py'
        if not prep.is_file():
            return parar('preparar.py ausente e a base/papéis da Central faltam')
        cmd = py() + [str(prep), str(raiz)] + (['--central'] if a.central else []) + (['--sem-central'] if a.sem_central else [])
        e = rodar('preparar', cmd, registro)
        if e['codigo'] != 0:
            return parar(f"preparar terminou com código {e['codigo']}: {e['stderr'][-300:] or e['stdout'][-300:]}")
    # 2. validação prévia do contrato, antes de recibos e trilhas (não depende deles; falha em segundos)
    validador = AQUI / 'validar_especificacao.py'
    if validador.is_file():
        # --json: erros e pendências com tipo e chave, para o supervisor devolver ao ticket que produziu o dado
        e = rodar('validar', py() + [str(validador), str(spec_path), '--json', str(base / 'validacao_previa.json')], registro)
        if e['codigo'] != 0:
            # linhas inteiras de erro e pendência (antes: os últimos 1.200 caracteres, cortados no meio da mensagem)
            linhas = [l for l in e['stdout'].splitlines() if l.startswith(('Validação prévia', '[ERRO]', '[PENDENCIA]', '…'))]
            return parar('especificação reprovada na validação prévia (lista completa: python -I -X utf8 '
                         'scripts/validar_especificacao.py "<especificacao.json>" --json <arquivo>):\n'
                         + '\n'.join(linhas[:40]) + ('\n' + e['stderr'][-400:] if e['stderr'].strip() else ''))
        # avisos de assertividade (estimada sem dado faltante, SIEF sem risco, tese judicial, CFOP de transferência)
        for l in [l for l in e['stdout'].splitlines() if l.startswith('[AVISO]')][:12]:
            print(l[:300])
    else:
        registro['etapas'].append({'etapa': 'validar', 'codigo': 0, 'segundos': 0, 'estado': 'validador ausente'})
        print('[AVISO] validar_especificacao.py ausente: contrato conferido só pelo motor')
    # 3-4. recibos e trilhas
    for nome, script in (('recibos', 'recibos_checklist.py'), ('trilhas', 'trilhas_auto.py')):
        e = rodar(nome, py() + [str(AQUI / script), str(spec_path), '--gravar-spec'], registro)
        if e['codigo'] != 0:
            return parar(f"{nome} terminou com código {e['codigo']}: {e['stderr'][-300:]}")
    if a.validar_so:
        registro['resultado'] = {'codigo': 0, 'mensagem': 'validação concluída; motor não executado (--validar-so)'}
        verificacao.salvar()
        registro['verificacao'].update(resumo_verificacao(arq_v))
        gravar(arq_reg, registro)
        return 0
    # 5. motor uma vez (ou reaproveita o pacote se nada mudou)
    impr = impressao(spec_path, raiz, base, spec)
    registro['impressao'] = impr
    pac_ant = ultimo_pacote(saida)
    import arquivos_producao as AP
    carteira = AP.carteira(d)
    sha_carteira = assinatura_carteira(carteira)
    reaproveitar = (not a.forcar_motor and anterior.get('impressao') == impr and pac_ant
                    and anterior.get('pacote') == str(pac_ant)
                    and json.loads((pac_ant / 'diagnostico.json').read_text(encoding='utf-8')).get('estado')
                    in ('concluído', 'trabalho_local_pendente'))
    if reaproveitar:
        registro['etapas'].append({'etapa': 'motor', 'codigo': 0, 'segundos': 0, 'estado': 'reaproveitado (insumos iguais)'})
        pac = pac_ant
    else:
        e = rodar('motor', py() + [str(AQUI / 'diagnosticar.py'), str(spec_path), '--json'], registro)
        pac = ultimo_pacote(saida)
        if pac is None or pac == pac_ant:
            return parar(f"motor não gerou pacote (código {e['codigo']}): {e['stderr'][-400:]}")
    registro['pacote'] = str(pac)
    r = resumo_pacote(pac)
    if r['estado'] not in ('concluído', 'trabalho_local_pendente', 'reconciliar_carteira'):
        return parar(f"motor: {r['estado']}: {str(r.get('erro'))[:400]}")
    # 6. monetização da Central depende da carteira: depois do motor
    r['monetizacao_central'] = 'refazer (carteira mudou)' if assinatura_carteira(carteira) != sha_carteira else 'em dia'
    if r['monetizacao_central'] != 'em dia':
        # Fechamento integral (24/11/2026): roda a rotina existente da Central só para a monetização, DEPOIS do motor.
        # Ela regrava o JSON e os papéis 104/105, que não são evidência de recibo nem de trilha: sem cascata de hashes.
        if a.sem_central:
            r['monetizacao_central'] = 'não executada (--sem-central)'
        else:
            cnpj = ''
            try:
                cnpj = json.loads((base / 'preparacao.json').read_text(encoding='utf-8')).get('cnpj') or ''
            except (OSError, ValueError) as erro:
                print(f'[AVISO] preparacao.json sem CNPJ ({erro}): monetização da Central não executada')
            if cnpj:
                e = rodar('central_monetizacao', py() + [str(AQUI / 'central_analises.py'), str(raiz), cnpj, '--so-monetizacao'],
                          registro)
                r['monetizacao_central'] = ('atualizada após o motor' if e['codigo'] == 0 else
                                            f"falhou (código {e['codigo']}; detalhe em fechamento.json)")
                if e['codigo'] == 0:
                    # A monetização regrava os papéis 104/105 em "2. Diagnóstico": as trilhas por linha dessas abas
                    # passam a apontar para a versão nova (trilhas_auto só refaz o que mudou). Sem isso, a próxima
                    # execução do motor (botão do [PF]) acusaria "trilha produzida para outra versão da fonte".
                    et = rodar('trilhas_pos_central', py() + [str(AQUI / 'trilhas_auto.py'), str(spec_path), '--gravar-spec'],
                               registro)
                    if et['codigo'] != 0:
                        r['monetizacao_central'] += f"; trilhas dos papéis 104/105 não atualizadas (código {et['codigo']})"
            else:
                r['monetizacao_central'] = 'não executada (CNPJ desconhecido)'
    # Impressão do estado ENTREGUE (depois do motor, da Central e das trilhas pós-Central). Antes ficava a de antes da
    # Central: 104/105 regravados mudavam as trilhas e o fechamento seguinte rodava motor e Central de novo sem
    # mudança nenhuma nos insumos (medido na cópia da CLIENTE_914, 25/11/2026).
    registro['impressao'] = impressao(spec_path, raiz, base, spec)
    if carteira.is_file():
        import estrategia_tributos as estrategia
        try:
            estrategia.consolidar_financeiro(d, json.loads(carteira.read_text(encoding='utf-8-sig')))
            registro['conciliacao_financeira'] = 'persistida'
        except (ValueError, KeyError, OSError) as exc:
            return parar(f'Conciliação financeira pendente antes do painel: {exc}')
    # O pacote técnico é anterior à seleção. Aceitar legado sem índice, nunca ignorar índice desatualizado.
    indice = AP.controle(d) / 'evidencias_wgm.json'
    if carteira.is_file() and (indice.is_file() or (pac / 'evidencias_wgm.json').is_file()
                               or spec.get('evidencias_wgm')):
        import qualidade_comercial
        try:
            registro['evidencias_wgm'] = qualidade_comercial.congelar(pac, carteira, indice)
        except (OSError, KeyError, ValueError) as exc:
            return parar(f'Evidências WGM pendentes antes do painel: {exc}')
    elif carteira.is_file() and r.get('estado') == 'concluído':
        import atualizacao_pf as atualizacao
        situacao = atualizacao.processar(carteira, indice.parent / 'decisoes_carteira.json', aplicar=True)
        registro['evidencias_wgm'] = situacao.get('evidencias_tecnicas') or {
            'indice': indice.is_file(), 'bloqueios': situacao['bloqueios']}
    arq_cmd, bat = gravar_cmd(an, raiz, d)
    r['abrir_pf'] = str((d / NOME_PF).resolve())
    codigo = 0 if r['estado'] == 'concluído' else 2
    registro['resultado'] = dict(r, codigo=codigo)
    verificacao.salvar()
    registro['verificacao'].update(resumo_verificacao(arq_v))
    gravar(arq_reg, registro)
    imprimir(registro, r, bat)
    return codigo


def imprimir(registro, r, bat):
    tempos = ' · '.join(f"{e['etapa']} {e.get('estado') or str(e['segundos']) + ' s'}" for e in registro['etapas'])
    print(f'Etapas: {tempos}')
    v = registro.get('verificacao') or {}
    print(f"Verificação: {v.get('arquivos_verificados', 0)} arquivo(s) com SHA-256 nesta execução ({v.get('mb_lidos', 0)} MB lidos); "
          f"{v.get('hash_reaproveitados', 0)} reaproveitamento(s) entre etapas; reconciliações {v.get('reconciliacoes_calculadas', 0)} "
          f"calculadas e {v.get('reconciliacoes_reaproveitadas', 0)} reaproveitadas; resolve {v.get('resolve', 0)} "
          f"(+{v.get('resolve_memo', 0)} em memória)")
    for e in registro['etapas']:
        if e['etapa'] in ('recibos', 'trilhas') and e.get('stdout'):
            print('\n'.join(e['stdout'].strip().splitlines()[:6])[:900])
    print(f"Pacote: {Path(r['pacote']).name} · estado {r['estado']} · cobertura {r.get('cobertura')} · achados {r.get('achados')}")
    if r.get('checklist'):
        print('Checklist: ' + ' · '.join(f'{k} {v}' for k, v in r['checklist'].items()))
    if r.get('linhas'):
        li = r['linhas']
        print(f"Linhas: {li['linhas_com_destino_comprovado']}/{li['linhas_com_conteudo']} com destino; abas sem trilha {li['abas_sem_trilha']}")
    for p in (r.get('pendencias') or [])[:10]:
        print('PENDÊNCIA · ' + p)
    print(f"Monetização da Central: {r['monetizacao_central']}")
    if str(r['monetizacao_central']).startswith(('falhou', 'não executada (CNPJ')):
        print('[AVISO] monetização da Central não atualizada com a carteira final; o painel mostra a anterior.')
    print('=' * 60)
    print('ABRIR O PAINEL [PF]:')
    print(f'"{r["abrir_pf"]}"')
    print('=' * 60)


def main(argv=None):
    for nome in ('stdout', 'stderr'):
        try:
            getattr(sys, nome).reconfigure(encoding='utf-8', errors='backslashreplace')
        except AttributeError as erro:
            print(f'[AVISO] saída sem UTF-8 ({erro})', file=sys.stderr)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('especificacao')
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--sem-central', action='store_true')
    g.add_argument('--central', action='store_true')
    ap.add_argument('--validar-so', action='store_true')
    ap.add_argument('--sem-preparar', action='store_true')
    ap.add_argument('--forcar-motor', action='store_true')
    a = ap.parse_args(argv)
    try:
        return fechar(a.especificacao, a)
    except Exception as erro:
        print(f'[ERRO] fechamento: {type(erro).__name__}: {erro}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
