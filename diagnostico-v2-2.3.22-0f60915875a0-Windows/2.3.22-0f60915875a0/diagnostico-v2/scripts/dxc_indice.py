"""Leitor do índice do BAT para a etapa de inventário da skill de diagnóstico."""

import json
from pathlib import Path


def inventariar_096(pasta_cliente, linhas):
    diagnostico = Path(pasta_cliente) / "2. Diagnóstico"
    indice = diagnostico / "_Análise das consultas" / "BAT 096" / "evidencias_096.json"
    if not indice.is_file():
        return
    linhas.append("### Investigação da consulta 096 pelo BAT")
    try:
        dados = json.loads(indice.read_text(encoding="utf-8"))
        if dados["versao"] != 1 or dados["consulta"] != "096":
            raise ValueError("índice de versão desconhecida")
        for chave in ("arquivo", "origem_096"):
            if chave not in dados:
                continue
            path = (indice.parent / dados[chave]).resolve()
            if not path.is_relative_to(diagnostico.resolve()):
                raise ValueError("caminho fora da pasta de diagnóstico")
            st = path.stat()
            if (st.st_size, st.st_mtime_ns) != (dados[chave + "_bytes"], dados[chave + "_mtime_ns"]):
                raise ValueError(f"{path.name} foi alterado depois da conferência")
        linhas.append(
            f"- {dados['empresa']} · {dados['periodo']} · arquivo {dados['arquivo']} (relativo a {indice.parent})."
        )
        linhas.append("- " + dados["instrucao"])
        for area, resultado in dados["cobertura"]:
            if area == "A conferir":
                linhas.append("- Pendência da 096: " + resultado)
    except (ValueError, OSError, KeyError, TypeError) as erro:
        linhas.append(
            f"- Conferência do BAT precisa de atualização ({erro}). Validar a 096 antes de usar os valores."
        )
