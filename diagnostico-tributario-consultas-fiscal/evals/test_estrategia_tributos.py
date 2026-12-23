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
if __name__=='__main__':unittest.main()
