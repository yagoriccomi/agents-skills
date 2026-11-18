# Mapa do Monitor Contábil — rotas, colunas e ações

Tudo neste arquivo foi lido do sistema em 24/08/2026, na conta **SK COMPANY LTDA**
(45 empresas ativas). Colunas e nomes de ação são os que o DOM devolve, não os do manual.

## Como as telas funcionam

Todas as telas de listagem seguem o mesmo molde:

```
[barra de botões]  Exportar excel | Baixar ... | Atualizar em lote | Limpar filtros
[busca livre]      Buscar por: CNPJ/CPF, Razão social, ...
[select Filtro]    filtros rápidos da tela
[tabela]           <th> do checkbox + colunas + coluna Ação (ícones com title)
[rodapé]           "Total de N itens" + paginação
```

A URL aceita `?busca=<texto>` e `?filtroRapido=<Valor>` — dá para pular direto para o recorte
desejado, sem clicar (mas o cabeçalho "Empresa:" não é preenchido nessa via (armadilha 15)).

## Rotas

| Menu | Rota | Observação |
|---|---|---|
| Dashboards › Analítico | `/` | cartões + gráficos, sem tabela padrão |
| Federal › Situação Fiscal | `/situacao-fiscal/visualizar` | tem `Atualizar em lote` |
| Federal › DCTFWeb | `/declaracao-dctf-web/visualizar` | tem `Atualizar em lote` |
| Federal › Comprovante Arrecadação | `/comprovante-pagamento/visualizar` | DARF/DAS/DAE/DJE por mês |
| Certidões › RFB/PGFN | `/cnd-federal/visualizar` | a mais usada |
| Certidões › FGTS | `/cnd-fgts/visualizar` | |
| Certidões › Trabalhista | `/cnd-trabalhista/visualizar` | |
| Certidões › Estadual | `/cnd-estadual/visualizar` | |
| Caixa Postal › Mensagens e-CAC | `/caixa-postal/visualizar` | lista de empresas |
| Caixa Postal (uma empresa) | `/caixa-postal/{id}/mensagens` | **id sequencial (1, 5, ...)** |
| Parcelamentos › Simples Nacional | `/parcelamento/das/visualizar?filtroRapido=EmParcelamento` | |
| Parcelamentos › PERT-SN | `/parcelamento/pertsn/visualizar?filtroRapido=EmParcelamento` | |
| Parcelamentos › RELP-SN | `/parcelamento/relpsn/visualizar?filtroRapido=EmParcelamento` | |
| Parcelamentos › RFB | `/parcelamento/rfb/visualizar?filtroRapido=EmParcelamento` | |
| Parcelamentos › Não Previdenciário | `/parcelamento/nao-previdenciario/visualizar?filtroRapido=EmParcelamentoAguardando` | |
| Parcelamentos › Simplificado Previdenciário | `/parcelamento/simplificado-previdenciario/visualizar?filtroRapido=Ativos` | |
| MEI › Parc MEI / PERT / RELP | `/parcelamento-mei/das/visualizar`, `/parcelamento-mei/pert/visualizar`, `/parcelamento-mei/relp/visualizar` | `?filtroRapido=EmParcelamento` |
| Simples Nacional › Sublimite | `/sublimite/visualizar` | |
| Simples Nacional › DAS | `/das/visualizar` | tem `Atualizar DAS por PA` |
| PGFN › Parcelamento | `/parcelamento/pgfn/visualizar?filtroRapido=ComParcelamento` | |
| Portal Documentos › Downloads | `/portal-documento/visualizar` | 45 empresas |
| Portal Documentos › CNDs | `/cnd-portal-documento/visualizar` | |
| Portal Documentos › Monitoramento 360 | `/monitoramento-360/visualizar` | |
| Cadastros › Empresas | `/empresas/visualizar` | **restrita: derruba a sessão de usuário sem permissão (armadilha 9)** |
| Cadastros › Usuários | `/usuario/visualizar` | restrita |
| Cadastros › Certificados | `/certificado/visualizar` | restrita |
| Configurações › SMTP | `/email/configucaracao` | (o typo é do sistema) |
| Configurações › Perfil da empresa | `/perfil-empresa` | |
| Configurações › Parâmetros do sistema | `/parametros-sistema` | |
| Configurações › Monitor Autônomo | `/envio-automatico` | envio automático ao cliente |
| Loja virtual › Plano | `/plano/visualizar` | |
| Loja virtual › Aquisição de créditos | `/aquisicao-credito` | |
| Loja virtual › Relatório de consumo | `/relatorio-consumo` | consumo de créditos |

## Colunas por tela (lidas do DOM)

| Tela | Colunas |
|---|---|
| `/cnd-federal/visualizar` | Razão social · CNPJ/CPF · Situação · Consultado em · Próxima consulta · Data da validade · Ação |
| `/situacao-fiscal/visualizar` | Razão social · CNPJ/CPF · Situação · Consultado em · Ação |
| `/caixa-postal/visualizar` | Razão social · CNPJ/CPF · Lidos/Não lidos · Consultado em · Ação |
| `/caixa-postal/{id}/mensagens` | Relevante · Novas no Monitor · Lida · Remetente · Assunto · Data de envio · Data de Leitura · Consultado em · Ação |
| `/declaracao-dctf-web/visualizar` | Razão social · CNPJ/CPF · Período apuração · Transmissão · Categoria · Origem · Tipo · Situação · Débito apurado · Saldo a pagar · Consultado em · Ação |
| `/comprovante-pagamento/visualizar` | Razão social · CNPJ/CPF · Mês Base · DARF · DAS · DAE · DJE · Consultado em · Próxima consulta |
| `/das/visualizar` | Razão social · CNPJ/CPF · PA · Valor informado faturamento · Valor principal DAS · DAS em atraso no PA · Débitos · Consultado em · Ação |
| `/portal-documento/visualizar` | Razão social · CNPJ/CPF · Ação |
| `/empresas/visualizar` | Razão social · CNPJ/CPF · Inscrição estadual · Município/UF · Regime · Certificado digital · Ação |

> A razão social vem **truncada com reticências** em `/empresas/visualizar`. Para o nome completo
> use qualquer tela de Certidões ou Situação Fiscal (armadilha 18).

## Ações por linha (atributo `title`)

| Tela | Ações, na ordem dos ícones |
|---|---|
| Certidões (todas) | Visualizar · Observação · Enviar por e-mail · Enviar por WhatsApp · Histórico de CNDs · Situação fiscal (ícone muda de cor) · **Atualizar a CND** (consome crédito — exige autorização prévia, ver SKILL.md → Créditos) |
| Situação Fiscal | Visualizar · Observação · Enviar por e-mail · Enviar por WhatsApp · Visualizar pendências · Histórico · **Atualizar a Situação Fiscal** (consome crédito — exige autorização prévia) |
| Mensagens e-CAC | Visualizar mensagens · Observação · Enviar por e-mail · Enviar por WhatsApp |
| Portal Documentos | Download · Enviar por e-mail · Enviar por WhatsApp · Observação |
| Empresas | Favoritar · Configuração rotinas e-Cac · Visualizar empresas vinculadas · Editar · Inativar/Remover |

O ícone de "Situação fiscal" na linha das certidões carrega o diagnóstico no próprio `title`:
`Sem situação fiscal.` ou `Situação fiscal irregular. C...`. `MC.acts(i)` lê isso de graça, sem
abrir nada.

## Botões de barra por tela

| Tela | Botões |
|---|---|
| `/cnd-federal/visualizar` | Exportar excel · Baixar todas as CNDs RFB/PGFN · Limpar filtros |
| `/situacao-fiscal/visualizar` | **Atualizar em lote** (crédito) · Enviar por e-mail · Exportar excel · Baixar situações · Limpar filtros |
| `/declaracao-dctf-web/visualizar` | **Atualizar em lote** (crédito) · Exportar excel · Baixar Declarações DctfWeb · Limpar filtros |
| `/das/visualizar` | **Atualizar DAS por PA** (crédito) · Exportar excel · Baixar todos DAS |
| `/comprovante-pagamento/visualizar` | Baixar todos os Comprovantes |
| `/portal-documento/visualizar` | Enviar por e-mail · Baixar documentos |
| `/empresas/visualizar` | Limpar filtros · Exportar · Importar empresas · Novo · Favoritar · Inativar/Remover |
| `/caixa-postal/{id}/mensagens` | Exportar excel |

`Baixar todas as ...` abre um modal **"Exportar itens"** com o campo *Nome do arquivo*
(pré-preenchido, ex.: `Cnd RFB-SK COMPANY LTDA-24-8-2026`) e os botões *Cancelar* / *Baixar*.
O job roda no servidor (toast "A baixa em lote foi iniciada" e depois "concluída e está disponível
para download") e o resultado fica na **central de Downloads do app**, no ícone de nuvem do
header — que na aba automatizada não entrega o arquivo ao disco (armadilha 7).

## Filtros rápidos

`MC.filtros()` lista os da tela atual. Os valores de URL confirmados:

**Mensagens e-CAC** (`/caixa-postal/{id}/mensagens?filtroRapido=`):

| Rótulo | Valor |
|---|---|
| Pronampe | `Pronampe` |
| Malha fiscal | `MalhaFiscal` |
| Termo de intimação | `TermoIntimacao` |
| Termo(s) de Intimação não lidas | `TermoIntimacaoNaoLida` |
| Termo(s) de Intimação lidas | `TermoIntimacaoLida` |
| Termo de exclusão | `TermoExclusao` |
| Termo de indeferimento | `TermoIndeferimento` |
| Lidas | `Lidas` |
| Não lidas | `NaoLidas` |
| Relevantes | `Relevante` |
| Relevantes Não Lidas | `RelevanteNaoLido` |
| e-Processos | `EProcesso` |
| e-Processos não lidas | `EProcessoNaoLida` |
| Possui observação | `PossuiObservacao` |
| Novas no Monitor | `NovasNoMonitor` |

**Certidões RFB/PGFN**: Regulares · Irregulares · Motivo não geração · Possui observação.

**Parcelamentos**: `EmParcelamento`, `EmParcelamentoAguardando`, `Ativos`, `ComParcelamento`
(vêm prontos nos links do menu lateral).

## Documentos abrem em modal, não em PDF

`Visualizar` numa certidão abre um modal **"Resultado da Consulta - <EMPRESA>"** com o teor em
HTML — por exemplo:

> Certidão de Débitos Relativos a Créditos Tributários Federais e à Dívida Ativa da União —
> Resultado da Consulta. As informações disponíveis na Receita Federal sobre o contribuinte
> 24.451.264/0001-20 são insuficientes para emitir a certidão pela Internet.

É daí que sai o **motivo real** de cada irregularidade — o que a coluna `Situação` não conta.
`MC.ver(i)` e `MC.verVarias([...])` fazem isso em série. Leia (armadilha 1), (armadilha 2) e (armadilha 3) antes.

## Escopo depende do usuário logado

O mesmo portal, no mesmo momento, com usuários diferentes: **Beatriz Teixeira** enxerga as 45
empresas; **Yago Riccomi Silveira** enxergava 0 registros em `/cnd-federal/visualizar` e foi
desconectado ao tentar `/empresas/visualizar`. Antes de reportar "não há nada", confirme **quem
está logado** (canto superior direito, ou `document.body.innerText`) (armadilha 9).
