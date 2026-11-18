---
name: instalar-certificados
description: Instalar, consolidar e classificar certificados digitais do Pool Tributário. Use quando quiser instalar certificados, copiar certs para pasta consolidada, classificar vencidos/inativos, organizar certificados digitais de clientes, instalar PFX, instalar P12, instalar CER.
---

Script PowerShell que varre `P:\1. Diagnostico Tributário - [pool]` em busca de certificados digitais (.pfx, .p12, .cer, .crt, .pem, .p7b), consolida tudo em `P:\7. Certifcados Digitais`, move os vencidos para `P:\7. Certifcados Digitais\Inativos` e instala os ativos no repositório de certificados do Windows (`Cert:\CurrentUser\My`).

Driver: `driver.ps1` na pasta desta skill (`~/.gemini/config/skills/instalar-certificados/scripts/driver.ps1` no Antigravity, `~/.claude/skills/instalar-certificados/scripts/driver.ps1` no Claude Code, ou `P:\.claude\skills\instalar-certificados\scripts\driver.ps1`)

---

## Run (agent path)

```powershell
# Resolve automaticamente o driver.ps1 instalado no Antigravity, Claude Code ou P:\
$drv = @("$env:USERPROFILE\.gemini\config\skills\instalar-certificados\scripts\driver.ps1", "$env:USERPROFILE\.claude\skills\instalar-certificados\scripts\driver.ps1", "P:\.claude\skills\instalar-certificados\scripts\driver.ps1") | Where-Object { Test-Path $_ } | Select-Object -First 1

# Listar certificados encontrados (sem copiar nem instalar)
powershell -ExecutionPolicy Bypass -File $drv -SoConsultar

# Instalar tudo (sem senha ou senhas pedidas interativamente)
powershell -ExecutionPolicy Bypass -File $drv

# Instalar com senha(s) conhecida(s) — sem prompt interativo
powershell -ExecutionPolicy Bypass -File $drv -Senhas "NOME-EMPRESA=senha123"

# Múltiplas senhas
powershell -ExecutionPolicy Bypass -File $drv -Senhas "EMPRESA-A=abc,EMPRESA-B=xyz"
```

## Parâmetros

| Parâmetro | Tipo | Default | Descrição |
|-----------|------|---------|-----------|
| `-SourceDir` | string | `P:\1. Diagnostico Tributário - [pool]` | Pasta raiz dos clientes |
| `-DestDir` | string | `P:\7. Certifcados Digitais` | Pasta de destino consolidada |
| `-Senhas` | string | `""` | Senhas no formato `"NomeArq=senha,NomeArq2=senha2"` |
| `-SoConsultar` | switch | false | Só lista, não copia nem instala |

## O que o script faz

1. **Varre** a pasta fonte recursivamente (todos os clientes e subpastas)
2. **Cria** `P:\7. Certifcados Digitais` e `P:\7. Certifcados Digitais\Inativos`
3. **Para cada certificado encontrado:**
   - Tenta abrir sem senha → se falhar, tenta `-Senhas` → se ainda falhar, pede interativamente (exceto em `-SoConsultar`)
   - Lê a data de vencimento via `X509Certificate2Collection`
   - **Ativo** → copia para `P:\7. Certifcados Digitais\CLIENTE__nome.pfx` e instala em `Cert:\CurrentUser\My`
   - **Vencido** → copia para `P:\7. Certifcados Digitais\Inativos\CLIENTE__nome.pfx` (não instala)
4. Exibe **resumo**: contagem de ativos, vencidos, erros e instalados

## Formato do nome no destino

`NOME_DO_CLIENTE__nome-original-do-arquivo.pfx`

Exemplo: `FG EQUIPAMENTOS__CERT-ECNPJ-2024.pfx`

## Saída esperada

```
=== INSTALAR CERTIFICADOS DIGITAIS ===
Fonte  : P:\1. Diagnostico Tributário - [pool]
Destino: P:\7. Certifcados Digitais

  Arquivo: CERT-ECNPJ.pfx
  Cliente: [253] - VITOR HUGO DE CARVALHO BORGES
  Vence  : 15/03/2027 | Status: ATIVO
  [OK]  Copiado -> P:\7. Certifcados Digitais\[253] ...
  [OK]  Instalado em: Cert:\CurrentUser\My

=== RESUMO ===
  Ativos    : 12
  Vencidos  : 3
  Erros     : 1
  Instalados: 12
```

## Gotchas

- **Parâmetro `-Senhas` é string**, não hashtable — use `"ARQUIVO=senha,ARQUIVO2=senha2"`. Hashtables não funcionam via `powershell.exe -File`.
- **Pasta fonte com acento**: o PS não resolve `Test-Path` corretamente para `P:\1. Diagnostico Tributário - [pool]` (retorna `$false`). O script usa `[System.IO.Directory]::Exists()` que funciona com acentos.
- **Certificados com senha incorreta** ficam com `Status: ERRO` no resumo. O arquivo **é copiado** mas **não instalado**.
- **Certificados CER/CRT** não precisam de senha — são instalados via `Import-Certificate`.
- **Certificados PFX com múltiplos certs na cadeia**: o script lê o `NotAfter` do cert com vencimento mais curto da coleção (o leaf cert).

## Troubleshooting

| Sintoma | Causa | Fix |
|---------|-------|-----|
| `Pasta fonte nao encontrada` | SourceDir incorreto | Verifique o nome exato da pasta em `P:\` |
| `Status: ERRO` | Senha errada ou PFX corrompido | Passe a senha via `-Senhas "ARQUIVO=senha"` |
| `Acesso negado` ao instalar | Sem permissão no store do sistema | O script usa `Cert:\CurrentUser\My` — não requer admin |
| `Parser error: missing '}'` | Script salvo sem UTF-8 BOM | O arquivo `.ps1` deve ter BOM; re-salve com `$utf8Bom = New-Object System.Text.UTF8Encoding($true); [IO.File]::WriteAllText(path, content, $utf8Bom)` |
