from pathlib import Path
import sys,copy,unittest,importlib.util
S=Path(__file__).resolve().parents[1]/'scripts';sys.path.insert(0,str(S))
import estrategia_tributos as E
import carteira_painel as C
import gerar_entrega as G
def wallet():
 p=lambda id,v,c='estimada':dict(id=id,valor=v,classe=c,efeito='uso_futuro',competencia='2026-05')
 items=[dict(id='A',tipo='Oportunidade',titulo='Fretes',tributo='PIS/COFINS',parcelas=[p('A1',60),p('A2',40)],falta='nota individual'),dict(id='B',tipo='Oportunidade',titulo='Manutencao',tributo='PIS/COFINS',parcelas=[p('B1',20)],falta='contrato')]
 return dict(cliente={'nome':'Teste'},itens=items,estrategia_tributos=[dict(tributo='PIS/COFINS',composicoes=[dict(rotulo='Despesas',itens=['A','B'])],rotas=[dict(id='pago',titulo='Restituicao',conclusao='DARF identificado',recursos=[dict(id='DARF1',liquido=100,provas=['documento.pdf'])],alocacoes=[])])])
class Test(unittest.TestCase):
 def test_canais_recalculam_parcelas(self):
  c=wallet();d={'decisoes':{'A1':{'canais':{'email':False}}}}
  self.assertEqual(E.calcular(c,C.para_canal(c,d,'email'))[0]['composicoes'][0]['valor'],60)
  self.assertEqual(E.calcular(c,C.para_canal(c,d,'sumario'))[0]['composicoes'][0]['valor'],120)
 def test_excluido_nao_vaza(self):
  c=wallet();d={'decisoes':{'A':{'canais':{'email':False}}}};ef=C.para_canal(c,d,'email')
  body=G.email_md(c,ef,C.totais(ef),None,None)
  self.assertNotIn('Fretes',body);self.assertNotIn('nota individual',body);self.assertIn('R$ 20,00',body)
 def test_capacidade_nao_vira_credito(self):
  c=wallet();out=E.calcular(c,c)[0];self.assertEqual(out['confirmado'],0);self.assertEqual(out['alocado'],0)
 def test_estimativa_nao_aloca(self):
  c=wallet();c['estrategia_tributos'][0]['rotas'][0]['alocacoes']=[dict(parcela='A1',recurso='DARF1',valor=50)]
  with self.assertRaisesRegex(ValueError,'confirmado'):E.calcular(c,c)
 def test_recurso_nao_duplica(self):
  c=wallet()
  for i in c['itens']:
   for p in i['parcelas']:p['classe']='confirmada'
  r=c['estrategia_tributos'][0]['rotas'][0];r['alocacoes']=[dict(parcela='A1',recurso='DARF1',valor=60),dict(parcela='A2',recurso='DARF1',valor=40),dict(parcela='B1',recurso='DARF1',valor=20)]
  with self.assertRaisesRegex(ValueError,'reutilizado'):E.calcular(c,c)
 def test_alocacao_respeita_canal(self):
  c=wallet();c['itens'][0]['parcelas'][0]['classe']='confirmada';c['estrategia_tributos'][0]['rotas'][0]['alocacoes']=[dict(parcela='A1',recurso='DARF1',valor=60)]
  d={'decisoes':{'A1':{'canais':{'email':False}}}}
  self.assertEqual(E.calcular(c,C.para_canal(c,d,'sumario'))[0]['alocado'],60)
  self.assertEqual(E.calcular(c,C.para_canal(c,d,'email'))[0]['alocado'],0)
 def test_documento_de_parcela_excluida(self):
  c=wallet();c['itens'][0]['pendencias']=[dict(documento='A1 somente',parcelas=['A1']),dict(documento='A2 somente',parcelas=['A2'])]
  d={'decisoes':{'A1':{'canais':{'email':False}}}};out=E.calcular(c,C.para_canal(c,d,'email'))[0]
  self.assertNotIn('A1 somente',out['grupos'][0]['documento']);self.assertIn('A2 somente',out['grupos'][0]['documento'])
 def test_desconhecido_nao_zero(self):
  c=wallet()
  for i in c['itens']:
   for p in i['parcelas']:p.update(valor=None,classe='a_apurar')
  self.assertIsNone(E.calcular(c,c)[0]['composicoes'][0]['valor'])
 def test_limite_global_unico(self):
  c=wallet();r=copy.deepcopy(c['estrategia_tributos'][0]['rotas'][0]);r['id']='segunda';r['recursos'][0]['liquido']=200;c['estrategia_tributos'][0]['rotas'].append(r)
  with self.assertRaisesRegex(ValueError,'conflitantes'):E.calcular(c,c)
 def test_topo_igual_estrategia(self):
  c=wallet();c['itens'][0]['parcelas'][0]['classe']='confirmada';c['estrategia_tributos'][0]['rotas'][0]['alocacoes']=[dict(parcela='A1',recurso='DARF1',valor=60)]
  self.assertEqual(C.totais(c)['demonstrado'],E.calcular(c,c)[0]['alocado'])
 def test_pendencia_recalcula_valor(self):
  c=wallet();c['itens'][0]['pendencias']=[dict(documento='Notas comuns',parcelas=['A1','A2'],destrava_valor=100)]
  ef=C.para_canal(c,{'decisoes':{'A1':{'canais':{'email':False}}}},'email')
  self.assertEqual(C.pendencias(ef)[0]['destrava_valor'],40)
  self.assertEqual(C.pendencias(ef)[0]['parcelas'],['A2'])
 def test_estimativa_qualificada_em_cada_linha_email(self):
  texto=E.email(wallet(),wallet())
  for linha in texto.splitlines():
   if '**R$ 120,00**' in linha or '| R$ 100,00 |' in linha or '| R$ 20,00 |' in linha:
    self.assertIn('Estimativa',linha)
 def test_composicao_confere_o_valor_e_a_relacao_dos_achados(self):
  c = wallet()
  a, b = c['itens']
  a['achados'] = ['A01']
  b['achados'] = ['B01']
  a['sobreposicao'] = ['B']
  a['sobreposicao_rel'] = [dict(id='B', tipo='periodos_distintos')]
  reg = {'achados': [dict(id='A01', status='pendente', valor=100),
                     dict(id='B01', status='pendente', valor=20)]}
  self.assertEqual([v for _, v in E.linhas_composicoes_conferidas(c, c, reg)], ['R$ 120,00'])
  reg['achados'][1]['valor'] = 21
  self.assertEqual(list(E.linhas_composicoes_conferidas(c, c, reg)), [])
  a['sobreposicao_rel'] = []
  self.assertIsNone(E.calcular(c, c)[0]['composicoes'][0]['valor'])

 def test_frente_repetida_omite_subtotais_e_mantem_condicionantes(self):
  c = wallet()
  c['estrategia_tributos'][0]['composicoes'].append(
      dict(rotulo='Outro período', itens=['A'], nota='Somente a parcela inicial.'))
  resultado = E.calcular(c, c)[0]
  self.assertTrue(all(comp['valor'] is None for comp in resultado['composicoes']))
  texto = E.email(c, c)
  self.assertIn('Somente a parcela inicial.', texto)
  self.assertIn('| R$ 100,00 |', texto)
  self.assertIn('| R$ 20,00 |', texto)
 def test_cenarios_liquidam_o_debito_uma_vez_e_projetam_saldo(self):
  c = wallet()
  c['data_analise'] = '2026-12-05'
  credito = c['itens'][0]
  credito['parcelas'] = [dict(id='A1', valor=1800000, classe='confirmada', efeito='uso_futuro',
                              via='PIS/COFINS', demonstrado=True)]
  c['itens'] = [credito, dict(id='R', titulo='Débito selecionado', tributo='PIS/COFINS', tipo='Risco',
      decisao={'regularizacao': True}, parcelas=[dict(id='R1', valor=800000, classe='confirmada', efeito='sem_efeito')])]
  c['capacidade'] = [dict(via='PIS/COFINS', base_debito='bruta', meses=[
    dict(competencia=f'{i // 12:04d}-{i % 12 + 1:02d}', debito=208333.33, retencoes=0,
         deducoes=0, dcomps=0, creditos_concorrentes=0) for i in range(2025 * 12 + 11, 2026 * 12 + 11)])]
  rota = c['estrategia_tributos'][0]['rotas'][0]
  rota['recursos'] = [dict(id='D1', liquido=800000, risco='R', debito_id='D', provas=['extrato.pdf'],
                            fundamento='compatibilidade verificada', compatibilidade_comprovada=True)]
  rota['alocacoes'] = [dict(recurso='D1', parcela='A1', valor=800000)]
  plano = E.plano_executivo(c, c)
  self.assertEqual((plano['consumido'], plano['saldo'], plano['prazo']), (800000, 1000000, [9, 5]))

  rota['recursos'].append(dict(rota['recursos'][0], id='D2'))
  rota['alocacoes'].append(dict(recurso='D2', parcela='A1', valor=1))
  novo = E.plano_executivo(c, c)
  self.assertEqual((novo['consumido'], novo['saldo']), (0, 1800000))

 def test_e_mail_classifica_risco_confirmado_e_csll(self):
  c = wallet()
  i = c['itens'][0]
  i.update(titulo='CSLL recolhida a maior', tributo='COFINS')
  risco = dict(id='R', tipo='Risco', titulo='Estorno devido', tributo='PIS/COFINS',
              parcelas=[dict(id='R1', valor=5741.58, classe='confirmada', efeito='sem_efeito')])
  c['itens'].append(risco)
  md = G.email_md(c,c,C.totais(c),None,None)
  self.assertIn('**CSLL**\n\n- **CSLL recolhida a maior', md)
  self.assertIn('Estorno devido — exposição confirmada de R$ 5.741,58', md)
  self.assertEqual(md.count('CSLL recolhida a maior'), 1)
  self.assertNotIn('[nome do parceiro]', md)
if __name__=='__main__':unittest.main()
