# Confere o multiconjunto de linhas do total, inclusive duplicatas e colunas monetárias.
function Contar-LinhasDetalhe($tabela, [string[]]$campos) {
    $indices = foreach ($campo in $campos) { $tabela.ListColumns.Item($campo).Index }
    $dados = $tabela.DataBodyRange.Value2
    $contagens = [Collections.Generic.Dictionary[string,int]]::new([StringComparer]::Ordinal)
    $cultura = [Globalization.CultureInfo]::InvariantCulture
    $linha = [string[]]::new($campos.Count)
    $quantidade = $tabela.ListRows.Count
    for ($r = 1; $r -le $quantidade; $r++) {
        for ($c = 0; $c -lt $campos.Count; $c++) {
            $v = $dados[$r, $indices[$c]]
            if ($null -eq $v) {
                $linha[$c] = 'vazio'
            } elseif ($v -is [string]) {
                # O cache da dinâmica unifica todo texto que difere apenas em maiúsculas (não só "Descrição"): na 460,
                # "consumidor final" × "CONSUMIDOR FINAL" em Nome Participante (2.2.13). Valores e multiplicidade seguem
                # conferidos.
                $v = $v.ToUpperInvariant()
                $linha[$c] = 'texto:' + $v
            } elseif ($v -is [double]) {
                $linha[$c] = 'numero:' + $v.ToString('R', $cultura)
            } else {
                $linha[$c] = $v.GetType().Name + ':' + [Convert]::ToString($v, $cultura)
            }
        }
        $chave = [Text.Json.JsonSerializer]::Serialize($linha, [string[]])
        $contagens[$chave]++
    }
    return ,$contagens
}

function Conferir-DetalheRecortado($base, $detalhe) {
    if ($detalhe.ListRows.Count -ne $base.ListRows.Count) {
        throw "Recorte divergente: detalhe com $($detalhe.ListRows.Count) linhas, base com $($base.ListRows.Count)"
    }
    $campos = @($base.ListColumns | ForEach-Object { $_.Name })
    $esperadas = Contar-LinhasDetalhe $base $campos
    $obtidas = Contar-LinhasDetalhe $detalhe $campos
    foreach ($chave in $esperadas.Keys) {
        if (-not $obtidas.ContainsKey($chave) -or $esperadas[$chave] -ne $obtidas[$chave]) {
            throw 'Recorte divergente: chaves, valores ou multiplicidade diferentes no detalhe'
        }
    }
}
