"""Worker falso para os testes do supervisor: simula o `claude -p` de um ticket.

Argumentos: <cliente> <tickets,separados> <papel> <ident> <sessao> <nova|retomar>. O roteiro vem de
`<cliente>/roteiro_falso.json`: {"<tickets>:<papel>": ["ok", "crash", "ruim", ...]}; cada chamada consome uma ação.
Registra cada chamada em `<cliente>/chamadas_falsas.jsonl` (com o status do ticket no início, para provar o claim).
"""
import json
import re
import sys
import time
from pathlib import Path

cli, nns, papel, ident, sessao, modo = sys.argv[1:7]
prompt = sys.stdin.buffer.read().decode('utf-8')
cli = Path(cli)
roteiro_p = cli / 'roteiro_falso.json'
roteiro = json.loads(roteiro_p.read_text(encoding='utf-8')) if roteiro_p.is_file() else {}
chave = f'{nns}:{papel}'
acoes = roteiro.get(chave) or ['ok']
acao = acoes.pop(0) if len(acoes) > 1 else acoes[0]
roteiro[chave] = acoes
roteiro_p.write_text(json.dumps(roteiro), encoding='utf-8')
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from arquivos_producao import tracker
raiz = tracker(cli / '2. Diagnóstico')
issues = raiz / 'issues'
status = {}
for n in nns.split(','):
    for p in issues.glob(f'{n}-*.md'):
        m = re.search(r'^\*\*Status:\*\*\s*(\S+)', p.read_text(encoding='utf-8'), re.M)
        status[n] = m[1] if m else '?'
with open(cli / 'chamadas_falsas.jsonl', 'a', encoding='utf-8') as f:
    f.write(json.dumps({'tickets': nns, 'papel': papel, 'acao': acao, 'sessao': sessao, 'modo': modo,
                        'status_no_inicio': status, 'tem_orientacao': 'Orientação do coordenador' in prompt,
                        'tem_instrucoes': 'Instruções vigentes' in prompt,
                        'pontos': re.findall(r'^- (\S+) · assinatura (\w+)', prompt, re.M)}) + '\n')
print(json.dumps({'type': 'assistant', 'message': {'id': 'm1', 'usage': {
    'input_tokens': 2, 'cache_creation_input_tokens': 5000, 'cache_read_input_tokens': 4000, 'output_tokens': 10},
    'content': [{'type': 'tool_use', 'name': 'Bash'}]}}))
if acao == 'crash':
    sys.exit(1)
if acao == 'lento':
    time.sleep(30)
saidas = raiz / 'saidas'
for n in nns.split(','):
    s = saidas / n
    s.mkdir(parents=True, exist_ok=True)
    if acao == 'indicar_15':
        # 2.2.4: agente de ticket de máquina indica o dono da pendência (na 444, o DCTFWeb sem ponto era do 15)
        (s / 'devolver.json').write_text(json.dumps({'15': ['DCTFWeb sem ponto do checklist | saidas/15/checklist.json | '
                                                            'cite a planilha como fonte']}), encoding='utf-8')
    j_arq = s / 'julgamento.json'
    if acao in ('corrigir_motivo', 'corrigir_e_mudar_outra') and j_arq.is_file():
        # 2.2.1: o responsável corrige o motivo em texto para o contrato do motor (e, no segundo caso, também muda
        # uma família fora do alvo, para a guarda desfazer)
        j = json.loads(j_arq.read_text(encoding='utf-8'))
        for fid, f in (j.get('familias') or {}).items():
            if isinstance(f.get('motivo'), str):
                f['motivo'] = {'codigo': f['motivo'].split(':')[0], 'atividade': 'transporte de carga (CT-e)',
                               'norma': 'CTN art. 51'}
                f['elegibilidade_juridica'] = {'status': 'inelegivel'}
            elif acao == 'corrigir_e_mudar_outra':
                f['estado'] = 'sem_achado'
        j_arq.write_text(json.dumps(j, ensure_ascii=False), encoding='utf-8')
    if ':' in acao and acao.split(':')[0] in ('criar', 'criar_ruim', 'ciclo', 'dup'):
        # 2.2.8 (D10, 440): o ticket cria tickets novos durante a execução (o 80 criou as frentes 24 e 25)
        tipo, ids = acao.split(':')
        for novo in ids.split(','):
            bloq = n if tipo == 'ciclo' else '07'
            esc = 'consultas 010; famílias FAM_10' if tipo == 'dup' else f'hipóteses H{novo}'
            (issues / f'{novo}-nova.md').write_text(
                f'# {novo}: Frente nova\n\n**O que entrega:** destino da hipótese.\n**Blocked by:** {bloq}\n'
                f'**Status:** ready-for-agent\n**Tipo:** investigação\n**Frente:** nova\n**Escopo:** {esc}\n\n'
                f'## Critérios de aceite\n- [ ] aceite\n', encoding='utf-8')
        if tipo != 'criar_ruim':
            (s / f'ok_{papel}').write_text('ok', encoding='utf-8')
    if acao in ('tratar', 'tratar_generico'):
        # P0 (2.3.16): responde a cada ponto das instruções vigentes do pedido, com a assinatura recebida e evidência
        pts = re.findall(r'^- (\S+) · assinatura (\w+)(?: \((\w+)\))?', prompt, re.M)
        (s / 'memoria_tratamento.md').write_text('\n'.join(f'{p} {a or ""}: base refeita na fonte C170, R$ 1.234,56 '
                                                           f'(Lei 10.833/2003, art. 3º)' for p, _, a in pts), encoding='utf-8')
        trat = {p: {'assinatura': ass, 'estado': 'acatado',
                    'resposta': ('ok, tratado conforme pedido' if acao == 'tratar_generico' else
                                 f'{p}: recalculado na fonte (C170 de 2024, R$ 1.234,56), conforme a instrução'),
                    'evidencia': ['memoria_tratamento.md']} for p, ass, _ in pts}
        (s / 'tratamento.json').write_text(json.dumps(trat, ensure_ascii=False), encoding='utf-8')
        (s / f'ok_{papel}').write_text('ok', encoding='utf-8')
    if acao == 'adotar_familia' and j_arq.is_file():
        # P1-15 (2.3.16): o dono da família reaberto pela pendência de outra frente passa o estado a investigada
        j = json.loads(j_arq.read_text(encoding='utf-8'))
        for fid, f in (j.get('familias') or {}).items():
            if f.get('estado') == 'sem_achado':
                f['estado'] = 'investigada'
        j_arq.write_text(json.dumps(j, ensure_ascii=False), encoding='utf-8')
        (s / f'ok_{papel}').write_text('ok', encoding='utf-8')
    if acao in ('ok', 'corrigir_motivo', 'corrigir_e_mudar_outra'):
        if papel.startswith('revisor:'):
            (s / f'{papel.split(":")[1]}.md').write_text(f'- RV-{papel[8]}1 [Baixo] texto\n', encoding='utf-8')
        else:
            (s / f'ok_{papel}').write_text('ok', encoding='utf-8')
print(json.dumps({'type': 'result', 'subtype': 'success', 'is_error': False, 'total_cost_usd': 0.01, 'num_turns': 1}))
