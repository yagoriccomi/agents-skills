<!-- source: https://docs.uazapi.com/reference/tags/CRM.md -->

# CRM

Sistema completo de gestão de relacionamento com clientes integrado à API.

**💾 Armazenamento interno**: Todos os dados dos leads ficam salvos diretamente na API,
eliminando a necessidade de bancos de dados externos. Sua aplicação pode focar apenas
na interface e lógica de negócio.

### Recursos disponíveis:
- **📋 20+ campos personalizáveis**: Nome, telefone, email, empresa, observações, etc.
- **🏷️ Sistema de etiquetas**: Organize e categorize seus contatos
- **🔍 Busca avançada**: Filtre por qualquer campo ou etiqueta
- **📊 Histórico completo**: Todas as interações ficam registradas automaticamente

### 🎯 Placeholders em mensagens:
Use variáveis dinâmicas nas mensagens para personalização automática:

```
Olá {{first_name}}! Empresa: {{lead_field01}}.
Seu email {{lead_email}} está correto?
Observações: {{lead_notes}}
```

### Fluxo típico:
1. **Captura**: Leads chegam via WhatsApp ou formulários
2. **Enriquecimento**: Adicione dados usando `/chat/editLead`
3. **Segmentação**: Organize com etiquetas
4. **Comunicação**: Envie mensagens personalizadas com placeholders
5. **Acompanhamento**: Histórico fica salvo automaticamente

**Ideal para**: Vendas, marketing, atendimento, qualificação de leads

