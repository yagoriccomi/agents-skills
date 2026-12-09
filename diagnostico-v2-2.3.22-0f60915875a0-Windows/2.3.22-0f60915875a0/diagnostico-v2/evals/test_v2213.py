"""2.2.13: problemas funcionais conhecidos da 440 e da 460, antes de outra empresa nova.

- Responsabilidade: frente nova não repete item que já tem responsável (consulta: lê no recorte, sem pô-la no escopo).
- Dependência por conteúdo: item de carteira que surge depois que o 81 (ou o 92) começou e não foi considerado reprova o
  aceite dele; a reconferência reabre só esse ticket.
- Linguagem ao cliente checada em todo produtor (o O6I do 06 levava "iss_avaliacao.json").
- E-mail: a skill de e-mail acha a skill de diagnóstico irmã sem caminho fixo.
- Encerramento: entregável comprovado (não basta ticket done); parceiro ausente é pendência externa.
- Evidência automática das linhas do achado também para a estimada elegível (entra na grade fora do total).
"""
import inspect
import json
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import tickets as T  # noqa: E402
from test_contratos_229 import Base  # noqa: E402


class TestFrenteNovaResponsavel(Base):
    def test_consulta_com_dono_nao_entra_no_escopo(self):
        with self.assertRaises(T.ErroTicket) as cm:
            T.frente_nova(self.cli, 'ICMS-ST efetivo', 'icms_st', 'hipóteses H20; consultas 019')
        self.assertIn('leia a consulta no recorte', str(cm.exception))
        arq = T.frente_nova(self.cli, 'ICMS-ST efetivo', 'icms_st', 'hipóteses H20')
        self.assertEqual(T.ler_ticket(arq).escopo['consultas'], [])

    def test_hipotese_ja_atribuida_nao_duplica(self):
        T.frente_nova(self.cli, 'a', 'a', 'hipóteses H30')
        with self.assertRaises(T.ErroTicket) as cm:
            T.frente_nova(self.cli, 'b', 'b', 'hipóteses H30')
        self.assertIn('não duplique', str(cm.exception))


class TestDependenciaPorConteudo(Base):
    def test_item_novo_depois_do_81_reprova_e_considerado_passa(self):
        self.gravar('12', julg={'carteira': {'O12A': {'familia': 'X'}}})
        T.gravar_insumo(self.tr, '81')                              # o 81 começa com O12A
        self.gravar('15', julg={'carteira': {'R15_NOVO': {'familia': 'Y'}}})   # frente nova depois
        t81 = self.tr.ticket('81')
        f = T._checar_insumo_atual(self.tr, t81, '{"tributo": "PIS/COFINS", "composicoes": [{"itens": ["O12A"]}]}')
        self.assertTrue(f and 'R15_NOVO (ticket 15)' in f[0], f)
        self.assertEqual(T._checar_insumo_atual(self.tr, t81, 'O12A; R15_NOVO fica fora: risco sem rota'), [])

    def test_claim_do_consumidor_grava_o_insumo(self):
        self.assertIn('gravar_insumo(tr, t.id)', inspect.getsource(T.mudar_status))

    def test_revalidacao_sem_execucao_nao_renova_a_base(self):
        """440 (rc1): o claim da revalidação regravava a foto e o 81 passava com a estratégia desatualizada."""
        self.gravar('12', julg={'carteira': {'O12A': {'familia': 'X'}}})
        self.gravar('15', julg={'carteira': {'R15_NOVO': {'familia': 'Y'}}})
        ev = [{'ts': '2026-11-26T10:00:00', 'ticket': '81', 'de': 'ready-for-agent', 'para': 'claimed'},
              {'ts': '2026-11-26T10:05:00', 'ticket': '81', 'de': 'claimed', 'para': 'done'},
              {'ts': '2026-11-26T11:00:00', 'ticket': '15', 'de': 'claimed', 'para': 'done'},
              {'ts': '2026-11-26T12:00:00', 'ticket': '81', 'de': 'ready-for-agent', 'para': 'claimed'},
              {'ts': '2026-11-26T12:00:01', 'ticket': '81', 'de': 'claimed', 'para': 'done'},     # ordem real
              {'ts': '2026-11-26T12:00:01', 'ticket': '81', 'de': 'done', 'para': 'revalidado', 'tipo': 'revalidado'}]
        (self.tr.raiz / 'eventos.jsonl').write_text('\n'.join(json.dumps(e) for e in ev) + '\n', encoding='utf-8')
        self.assertEqual(T._inicio_executado(self.tr, '81'), '2026-11-26T10:00:00')
        # foto gravada pelo claim da revalidação (rc1) não vale como base
        T._gravar(self.tr.saida('81') / '_insumo.json', json.dumps(
            {'ts': '2026-11-26T12:00:00', 'carteira': {'O12A': '12', 'R15_NOVO': '15'}}))
        self.assertNotIn('R15_NOVO', T.insumo_base(self.tr, '81'))
        f = T._checar_insumo_atual(self.tr, self.tr.ticket('81'), 'O12A')
        self.assertTrue(f and 'R15_NOVO' in f[0], f)
        import supervisor
        src = inspect.getsource(supervisor.Supervisor.revalidar)
        self.assertIn('insumo_base', src)


class TestLinguagemTodoProdutor(Base):
    def test_texto_interno_na_carteira_do_plano_reprova(self):
        self.gravar('06', julg={'carteira': {'O6I': {'familia': 'TESE_ISS_BASE',
                                                     'fundamento': 'ver iss_avaliacao.json'}}})
        f = '\n'.join(T._checar_produtor_comum(self.tr, self.tr.ticket('06')))
        self.assertIn('iss_avaliacao', f)


class TestEmailIrma(unittest.TestCase):
    def test_resolve_a_skill_irma_sem_caminho_fixo(self):
        e = Path(r'C:\Users\Diego\.claude\skills\email-diagnostico-tributario-fiscal\scripts')
        if not e.is_dir():
            self.skipTest('skill de e-mail ausente')
        sys.path.insert(0, str(e))
        from _irma import scripts_diagnostico
        self.assertTrue((scripts_diagnostico('monetizacao.py') / 'monetizacao.py').is_file())
        for arq in ('estimadas_email.py', 'conferir_comunicacao.py'):
            self.assertNotIn("'diagnostico-tributario-consultas' / 'scripts'", (e / arq).read_text(encoding='utf-8'))


class TestEncerramento(Base):
    def test_sem_pacote_nao_esta_entregue(self):
        import encerramento
        r = encerramento.verificar(self.cli)
        self.assertFalse(r['entregue'])
        self.assertFalse(r['tecnico']['ok'])

    def test_supervisor_so_devolve_zero_com_entrega_comprovada(self):
        import supervisor
        # 2.3.16: o corpo do laço foi para _rodar (rodar só aponta e restaura o destino das métricas)
        src = inspect.getsource(getattr(supervisor.Supervisor, '_rodar', supervisor.Supervisor.rodar))
        self.assertIn("rel['entregue']", src)
        self.assertIn('encerramento.verificar', src)

    def test_parceiro_ausente_e_pendencia_externa_nao_falha(self):
        import encerramento
        self.assertTrue(encerramento.MARCADOR_PARCEIRO.search('A/C [nome do parceiro]'))
        self.assertIn("externas.append('nome e contato do parceiro", inspect.getsource(encerramento.verificar))


class TestEvidenciaEstimada(unittest.TestCase):
    def test_evidencia_automatica_vale_para_a_estimada_elegivel(self):
        import layout_auto
        src = inspect.getsource(layout_auto.montar)
        self.assertIn("if not ev and not _fonte_tem_dinamica(a):", src)


def _cnpj(base12):
    def dv(n):
        pesos = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2] if len(n) == 12 else [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        r = sum(int(a) * b for a, b in zip(n, pesos)) % 11
        return '0' if r < 2 else str(11 - r)
    n = base12 + dv(base12)
    return n + dv(n)


class _Cliente(unittest.TestCase):
    def cliente(self, nome='EMPRESA TESTE - 901', contrato=None, sped=True):
        import tempfile
        raiz = Path(tempfile.mkdtemp()) / nome
        (raiz / '1. Documentos').mkdir(parents=True)
        (raiz / '2. Diagnóstico').mkdir()
        if contrato:
            (raiz / '1. Documentos' / contrato).write_bytes(b'%PDF')
        if sped:
            c = _cnpj('123456780001')
            (raiz / '1. Documentos' / 'efd.txt').write_text(f'|0000|006|0|||01012024|31012024|EMPRESA TESTE LTDA|{c}|SP|\n',
                                                            encoding='latin-1')
        return raiz


class TestModelosCentrais(_Cliente):
    def test_fonte_central_integra_e_nos_dois_formatos(self):
        import modelos
        self.assertEqual(modelos.conferir_central(), [])
        fmts = {e: modelos.formato_do_arquivo(modelos.CENTRAL / m['arquivo'])
                for e, m in modelos.manifesto()['modelos'].items()}
        self.assertEqual(fmts, {'pool': 'Pool', 'sk': 'SK', 'jp': 'SK'})

    def test_central_sem_dado_do_cliente_de_origem(self):
        import modelos
        for m in modelos.manifesto()['modelos'].values():
            texto = modelos._textos(modelos.CENTRAL / m['arquivo'])
            for nome in ('LATICINIOS', 'AGRO ROBUSTA', 'PINOTTI', '20.278.886', '32.258.005'):
                self.assertNotIn(nome, texto, m['arquivo'])

    def test_escritorio_so_por_evidencia(self):
        import modelos
        self.assertEqual(modelos.escritorio(self.cliente(contrato='Projeto 901 - X - Pool Tributário x Y - Contrato.pdf'))
                         ['escritorio'], 'pool')
        sem = modelos.escritorio(self.cliente(nome='Projeto 77 - X - pool'))        # nome da pasta não é evidência
        self.assertIsNone(sem['escritorio'])
        raiz = self.cliente(contrato='Projeto 901 - X - Pool Tributário x Y - Contrato.pdf')
        (raiz / '1. Documentos' / 'Contrato ESCRITORIO_01 x X.pdf').write_bytes(b'%PDF')
        conf = modelos.escritorio(raiz)
        self.assertIsNone(conf['escritorio'])
        self.assertEqual(conf['conflito'], ['pool', 'sk'])

    def test_ausente_usa_o_oficial_central_com_identidade_das_fontes(self):
        import modelos
        from openpyxl import load_workbook
        raiz = self.cliente(contrato='Projeto 901 - X - Pool Tributário x Y - Contrato.pdf')
        r = modelos.resolver(raiz)
        self.assertEqual((r['origem'], r['formato'], r['escritorio']), ('oficial_central', 'Pool', 'Pool Tributário'))
        wb = load_workbook(r['arquivo'], read_only=True)
        ident = {x[0]: x[1] for x in wb['Identificação'].values}     # aberto de propósito: rematerializar não pode falhar
        self.assertEqual(ident['razao_social'], 'EMPRESA TESTE LTDA')
        self.assertEqual(ident['numero_projeto'], '901')
        self.assertTrue(ident['trabalho_id'].startswith('PENDENTE'))              # não inventa o id do sistema do Pool
        self.assertTrue(any('trabalho_id' in p for p in r['pendencias']))
        self.assertTrue((raiz / '2. Diagnóstico' / '_Análise das consultas' / '_base' / 'modelo_sumario.json').is_file())
        import layout_auto
        self.assertEqual(layout_auto.detectar_modelo(raiz)[0], 'Pool')

    def test_razao_social_do_sped_da_ecf(self):
        """454: no 0000 da ECF o campo antes do CNPJ é a versão do leiaute ("0012"), o nome vem depois."""
        import modelos
        raiz = self.cliente(sped=False)
        c = _cnpj('123456780001')
        (raiz / '1. Documentos' / 'ecf.txt').write_text(f'|0000|LECF|0012|{c}|EMPRESA ECF LTDA|0|\n', encoding='latin-1')
        self.assertEqual(modelos.identidade(raiz)[0]['razao'], 'EMPRESA ECF LTDA')

    def test_sem_evidencia_nao_escolhe_modelo(self):
        import layout_auto
        self.assertEqual(layout_auto.detectar_modelo(self.cliente(nome='SEM ESCRITORIO')), (None, None))


class TestEstimadaContrato(_Cliente):
    def achado(self, **ap):
        return {'id': 'O9', 'tipo': 'Oportunidade', 'status': 'pendente', 'valor': 100.0, 'evidencia': None,
                'fonte': {'arquivo': 'inexistente.xlsx', 'abas': []},
                'apresentacao': dict({'classe': 'estimada', 'grau': 'Médio', 'titulo': 'Crédito X', 'periodo': '2024',
                                      'premissa': 'base x alíquota', 'pendencia': 'NF', 'catalogo': 'texto livre'}, **ap)}

    def test_estimada_sem_rotulo_reprova_e_fora_da_grade_declarada_passa(self):
        import validar_especificacao as V
        raiz = self.cliente(contrato='Projeto 901 - X - Pool Tributário x Y - Contrato.pdf')
        erros, _ = V.controles_entrega([self.achado()], raiz)
        self.assertTrue(any(e.startswith('ESTIMADA_SEM_CATALOGO') for e in erros), erros)
        self.assertTrue(any(e.startswith('ESTIMADA_SEM_EVIDENCIA') for e in erros), erros)
        erros, _ = V.controles_entrega([self.achado(fora_da_grade='depende do livro de inventário')], raiz)
        self.assertEqual(erros, [])

    def test_evidencia_sem_celula_valor_reprova_na_frente(self):
        """440 (rc1): evidencia={"tipo","aba_origem"} passou no aceite e o Excel falhou no 98 (montar.ps1:164)."""
        import validar_especificacao as V
        a = self.achado(catalogo='x')
        a['fonte'] = {'arquivo': 'inexistente.xlsx', 'abas': ['063']}
        a['evidencia'] = {'tipo': 'consulta', 'aba_origem': '063'}
        self.assertEqual(V._evidencia_incompleta(a), 'sem celula_valor')
        a['evidencia'].update(celula_valor='E3', formulas={'E3': '=GETPIVOTDATA("Valor",$A$3)'})
        self.assertIsNone(V._evidencia_incompleta(a))
        self.assertIsNone(V._evidencia_incompleta(dict(a, evidencia={'tipo': 'consulta', 'origem': 'base_do_achado'})))
        self.assertIn('celula_valor', V.FORMATO_EVIDENCIA)

    def test_evidencia_automatica_inviavel_fica_fora_e_reprova_na_frente(self):
        """460 (rc3): base_coluna derivada (_liq_t14) ausente da base gravada derrubava a montagem do 98."""
        import tempfile
        import layout_auto
        import validar_especificacao as V
        from openpyxl import Workbook
        raiz = self.cliente(contrato='Projeto 901 - X - Pool Tributário x Y - Contrato.pdf')
        pasta = Path(tempfile.mkdtemp())
        wb = Workbook()
        ws = wb.active
        ws.title = 'Base'
        ws.append(['Valor'])
        ws.append([100.0])
        wb.save(pasta / 'O9.xlsx')
        a = self.achado(catalogo='x')
        a.update(base=str(pasta / 'O9.xlsx'), calculo={'base_coluna': '_liq', 'aliquota_pis': 0.0165, 'aliquota_cofins': 0.076},
                 evidencia={'tipo': 'documental', 'origem': 'base_do_achado', 'automatica': True})
        self.assertIn('_liq', layout_auto._evidencia_automatica_inviavel(a, pasta))
        erros, _ = V.controles_entrega([a], raiz)
        self.assertTrue(any(e.startswith('EVIDENCIA_AUTOMATICA_INVIAVEL') for e in erros), erros)
        import modelos
        lay = layout_auto.montar({'achados': [a]}, raiz, 'Pool', Path(modelos.resolver(raiz)['arquivo']),
                                 raiz / '2. Diagnóstico' / 's.xlsx', pacote=pasta)
        self.assertEqual(lay['linhas'], [])
        self.assertIn('não se monta', lay['frentes_fora_da_grade'][0]['motivo'])

    def test_estimada_cuja_evidencia_nao_confere_no_excel_fica_fora(self):
        """454: "Evidência O16_XML : 22215.01 != 9202.64" derrubava o Sumário inteiro por uma estimada."""
        import sumario_pacote
        import layout_auto
        import modelos
        m = sumario_pacote.RX_EVIDENCIA.search('\x1b[31mEvidência O16_XML : 22215.01 != 9202.64\x1b[0m')
        self.assertEqual((m[1], m[2], m[3]), ('O16_XML', '22215.01', '9202.64'))
        m = sumario_pacote.RX_EVIDENCIA.search('Evid�ncia O16_XML : 22215.01 != 9202.64')   # log do pwsh (2.2.15)
        self.assertEqual(m[1], 'O16_XML')
        raiz = self.cliente(contrato='Projeto 901 - X - Pool Tributário x Y - Contrato.pdf')
        a = self.achado(catalogo='x')
        lay = layout_auto.montar({'achados': [a]}, raiz, 'Pool', Path(modelos.resolver(raiz)['arquivo']),
                                 raiz / '2. Diagnóstico' / 's.xlsx', excluir={'O9': 'não confere'})
        self.assertEqual(lay['frentes_fora_da_grade'][0]['motivo'], 'não confere')
        src = inspect.getsource(sumario_pacote.montar)
        self.assertIn("not in (None, 'aprovado')", src)            # aprovado nunca é rebaixado

    def test_base_com_texto_interno_nao_vai_ao_cliente(self):
        """454: a coluna de localização trazia "_Análise das consultas/_base/sped/ecd/I250.parquet"."""
        import tempfile
        import layout_auto
        import validar_especificacao as V
        from openpyxl import Workbook
        raiz = self.cliente(contrato='Projeto 901 - X - Pool Tributário x Y - Contrato.pdf')
        pasta = Path(tempfile.mkdtemp())
        wb = Workbook()
        ws = wb.active
        ws.title = 'Base'
        ws.append(['Valor', 'Origem'])
        ws.append([100.0, '2. Diagnóstico/_Análise das consultas/_base/sped/ecd/I250.parquet linha 1'])
        wb.save(pasta / 'O9.xlsx')
        a = self.achado(catalogo='x')
        a.update(base=str(pasta / 'O9.xlsx'), calculo={'valor_coluna': 'Valor'},
                 evidencia={'tipo': 'documental', 'origem': 'base_do_achado'})
        self.assertIn('_Análise das consultas', layout_auto._texto_interno_na_base(a, pasta))
        erros, _ = V.controles_entrega([a], raiz)
        self.assertTrue(any(e.startswith('EVIDENCIA_COM_TEXTO_INTERNO') for e in erros), erros)

    def test_evidencia_registrada_como_base_do_achado_e_automatica_no_layout(self):
        """453: {'tipo': 'consulta', 'origem': 'base_do_achado'} tirava três aprovados da grade."""
        import layout_auto
        src = inspect.getsource(layout_auto.montar)
        self.assertIn("if ev.get('origem') == 'base_do_achado':", src)

    def test_planilha_auxiliar_do_bat_tem_destino_pelo_ponto_fechado(self):
        """449: "Exceções por Item" e "DCTFWeb - Débitos Mensais" sem dono esgotavam o 91."""
        import trilhas_auto
        rec = {'NCM_EXCECOES': {'estado': 'com_achado'}, 'CAPACIDADE': {'estado': 'sem_achado'}}
        self.assertIn('NCM_EXCECOES', trilhas_auto.destino_por_ponto('Exceções por Item.xlsx', 'Exceções', [], rec))
        self.assertIn('CAPACIDADE', trilhas_auto.destino_por_ponto('DCTFWeb - Débitos Mensais 2026 - X.xlsx', 'Detalhe',
                                                                   [], rec))
        self.assertIsNone(trilhas_auto.destino_por_ponto('DCTFWeb - Débitos Mensais 2026 - X.xlsx', 'Detalhe', [], {}))
        self.assertIsNone(trilhas_auto.destino_por_ponto('Outra.xlsx', 'A', [], rec))

    def test_filtro_com_registrado_nos_dois_montadores(self):
        for p in (AQUI.parent / 'scripts' / 'montar.ps1',
                  Path(r'C:\Users\Diego\.claude\skills\montar-sumario-evidencias-fiscal\scripts\montar.ps1')):
            if p.is_file():
                self.assertIn('Registrar-FiltroCOM', p.read_text(encoding='utf-8'))

    def test_fora_da_grade_preserva_valor_metodologia_e_motivo(self):
        import layout_auto
        import modelos
        raiz = self.cliente(contrato='Projeto 901 - X - Pool Tributário x Y - Contrato.pdf')
        r = modelos.resolver(raiz)
        reg = {'achados': [self.achado(fora_da_grade='depende do livro de inventário')]}
        lay = layout_auto.montar(reg, raiz, 'Pool', Path(r['arquivo']), raiz / '2. Diagnóstico' / 'saida.xlsx')
        self.assertEqual(lay['linhas'], [])
        f = lay['frentes_fora_da_grade'][0]
        self.assertEqual((f['id'], f['valor'], f['motivo']), ('O9', 100.0, 'depende do livro de inventário'))
        self.assertIn('Base da estimativa: base x alíquota', f['situacao'])


if __name__ == '__main__':
    unittest.main()
