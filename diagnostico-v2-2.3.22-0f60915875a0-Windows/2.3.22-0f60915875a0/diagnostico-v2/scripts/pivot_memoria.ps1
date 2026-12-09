function Ordenar-Evidencia($pt) {
    $medida = $null
    for ($j=1; $j -le $pt.DataFields().Count; $j++) {
        $dados = $pt.DataFields($j)
        if ($dados.Name -match 'diferen|adicional|exposi|oportunidade|recuper|excesso|complementar|liquid|líquid') {
            $medida = $dados.Name
        }
    }
    if (!$medida) {
        for ($j=$pt.DataFields().Count; $j -ge 1; $j--) {
            $dados = $pt.DataFields($j)
            if ($dados.Name -notmatch 'quantidade|contagem|linhas|registros|al.quota|percentual') {
                $medida = $dados.Name
                break
            }
        }
    }
    if (!$medida) { return }
    for ($j=1; $j -le $pt.RowFields().Count; $j++) {
        $campo = $pt.RowFields($j)
        if ($campo.Name -match 'compet|per.odo|m.s|data|ano|trimestre') { continue }
        if ($campo.Name -match 'prestador|fornec|particip|emitente|produto|item|ncm|bem|ativo|doc|nota|descri|chave|mercadoria') {
            $null = $campo.AutoSort(2, $medida)
        }
    }
}

function Adicionar-PivotMemoria($wb, $ws) {
    if ($ws.PivotTables().Count -gt 0) { return }

    # A cadeia de C6 aponta para o líquido, que parte do bruto da base tabular.
    $liquido = [regex]::Match([string]$ws.Range('C6').Formula, '^=C\d+$')
    if (!$liquido.Success) { return }
    $bruto = [regex]::Match([string]$ws.Range($liquido.Value.Substring(1)).Formula, '^=ROUND\((C\d+)(?:-C\d+)*,2\)$')
    if (!$bruto.Success) { return }
    $soma = [regex]::Match([string]$ws.Range($bruto.Groups[1].Value).Formula, '^=ROUND\(SUM\(([A-Z]+)(\d+):\1(\d+)\),2\)$')
    if (!$soma.Success) { return }
    $cab = [int]$soma.Groups[2].Value - 1
    $fim = [int]$soma.Groups[3].Value
    $col = $ws.Range($soma.Groups[1].Value + $cab).Column
    $campoValor = [string]$ws.Cells.Item($cab, $col).Value2
    if ($campoValor -ne 'Total da linha (fórmula)' -or $fim -le $cab) { return }

    $dados = $ws.Range($ws.Cells.Item($cab, 1), $ws.Cells.Item($fim, $col + 1))
    $cabecalhos = $ws.Range($ws.Cells.Item($cab, 1), $ws.Cells.Item($cab, $col + 1)).Value2
    $campos = @{}
    for ($i = 1; $i -le $col + 1; $i++) {
        $nome = [string]$cabecalhos[1, $i]
        if (!$nome -or $campos.ContainsKey($nome)) { return }
        $campos[$nome] = ($nome.ToLowerInvariant().Normalize([Text.NormalizationForm]::FormD) -replace '\p{Mn}', '')
    }

    $dimensoes = @()
    foreach ($padrao in @('^competencia$|^periodo$',
                          '(^|\W)(estabelecimento|filial|cnpj_estab|cnpj_filial)(\W|$)',
                          '^tributo$|^imposto$|^cod_receita$',
                          'fornec|emitente|destinatario|participante',
                          '(^|[^a-z])(ncm|cfop|cst)([^a-z]|$)',
                          'produto|descr_item|cod_item|mercadoria')) {
        $campo = $campos.Keys | Where-Object { $campos[$_] -match $padrao -and $_ -notin $dimensoes } | Sort-Object | Select-Object -First 1
        if ($campo) { $dimensoes += $campo }
    }
    if (!$dimensoes.Count) { return }
    $destCol = [Math]::Max($ws.UsedRange.Columns.Count + 3, $col + 4)
    $aba = "'" + $ws.Name.Replace("'", "''") + "'"
    $fonte = $aba + '!' + $dados.Address($true, $true, -4150)
    $cache = $wb.PivotCaches().Create(1, $fonte)
    $pivot = $cache.CreatePivotTable($ws.Cells.Item(14, $destCol))
    $pivot.EnableDrilldown = $true
    $pivot.ManualUpdate = $true
    $pivot.PivotFields($dimensoes[0]).Orientation = 1
    foreach ($dimensao in ($dimensoes | Select-Object -Skip 1)) {
        $pivot.PivotFields($dimensao).Orientation = 3
    }
    $rotulo = 'Valor bruto das linhas'
    $null = $pivot.AddDataField($pivot.PivotFields($campoValor), $rotulo, -4157)
    $pivot.ManualUpdate = $false
    $null = $pivot.RefreshTable()
    Ordenar-Evidencia $pivot
    $pivot.DataBodyRange.NumberFormat = '#,##0.00'
    $total = $pivot.GetPivotData($rotulo).Value2
    if ($null -eq $total -or [Math]::Abs($total - $ws.Range($bruto.Groups[1].Value).Value2) -gt 0.010001) {
        throw "Dinâmica $($ws.Name): total bruto divergente da memória."
    }
    # Fonte local na própria memória. O Excel a atualiza ao abrir, sem armazenar uma segunda cópia da base.
    $pivot.SaveData = $false
    $cache.RefreshOnFileOpen = $true
    $ws.Cells.Item(4, $destCol).Value2 = 'Composição do valor bruto'
    $ws.Cells.Item(4, $destCol).Font.Bold = $true
    $ws.Cells.Item(5, $destCol).Value2 = 'O valor líquido e os ajustes estão na memória original desta aba.'
    $null = $ws.Hyperlinks.Add($ws.Cells.Item(6, $destCol), '', "$aba!A$cab", 'Base analítica', 'Ir para a base analítica')
    $atalho = $ws.Range('A7')
    if (!$atalho.MergeCells -and !$atalho.Value2) {
        $inicio = $ws.Cells.Item(4, $destCol).Address()
        $null = $ws.Hyperlinks.Add($atalho, '', "$aba!$inicio", 'Tabela dinâmica', 'Ver composição do valor bruto')
    }
}

function Adicionar-ConfrontoCredito($ws, $esperado) {
    # Somente crédito escritural conciliado. Nunca equipara valor de operação a tributo.
    $celula = [regex]::Match([string]$ws.Range('C6').Formula, '^=(C\d+)$')
    if (!$celula.Success) { throw 'Memória sem referência ao líquido.' }
    $formula = [string]$ws.Range($celula.Groups[1].Value).Formula
    $partes = [regex]::Match($formula, '^=ROUND\((C\d+)((?:-C\d+)+),2\)$')
    if (!$partes.Success) { throw 'Conferir os abatimentos da memória.' }
    $referencias = $partes.Groups[2].Value.Substring(1).Split('-')
    foreach ($ref in $referencias) {
        if ([string]$ws.Range('B' + $ref.Substring(1)).Value2 -notmatch '^escriturado:') {
            throw 'Abatimento sem vínculo com a escrituração.'
        }
    }
    $col = $ws.UsedRange.Column + $ws.UsedRange.Columns.Count + 2
    if ($ws.PivotTables().Count -gt 0) {
        $pt = $ws.PivotTables(1)
        $col = $pt.TableRange2.Column
        if ($pt.TableRange2.Row -le 11) { $col = $ws.UsedRange.Column + $ws.UsedRange.Columns.Count + 2 }
    }
    $destino = $ws.Range($ws.Cells.Item(8,$col),$ws.Cells.Item(11,($col+1)))
    if ($ws.Application.WorksheetFunction.CountA($destino) -ne 0) { throw 'Área para confronto ocupada.' }
    $ws.Cells.Item(8,$col).Value2 = 'Crédito escritural'
    $ws.Cells.Item(9,$col).Value2 = 'Já escriturado'
    $ws.Cells.Item(10,$col).Value2 = 'Crédito calculado'
    $ws.Cells.Item(11,$col).Value2 = 'Diferença na memória'
    $num = $col + 1
    $ws.Cells.Item(9,$num).Formula = '=ROUND(SUM(' + ($referencias -join ',') + '),2)'
    $ws.Cells.Item(10,$num).Formula = '=' + $partes.Groups[1].Value
    $ws.Cells.Item(11,$num).FormulaR1C1 = '=ROUND(R[-1]C-R[-2]C,2)'
    $destino.Calculate()
    $valores = @($esperado.escriturado, $esperado.calculado, $esperado.diferenca)
    for ($i = 0; $i -lt 3; $i++) {
        $valor = $ws.Cells.Item((9+$i),$num).Value2
        if ($null -eq $valor -or [Math]::Abs($valor - $valores[$i]) -gt 0.005) {
            throw 'Confronto diferente do cartão. Confira o recorte antes de entregar.'
        }
    }
    $destino.NumberFormat = '#,##0.00'
    $destino.Columns.Item(1).ColumnWidth = 32
    $destino.Columns.Item(2).ColumnWidth = 19
    $destino.Rows.Item(1).Interior.Color = 6237214
    $destino.Rows.Item(1).Font.Color = 16777215
    $destino.Rows.Item(4).Font.Bold = $true
    $destino.Rows.Item(4).Interior.Color = 14744025
    if (!$ws.Range('A7').MergeCells -and !$ws.Range('A7').Value2) {
        $aba = "'" + $ws.Name.Replace("'", "''") + "'!"
        $null = $ws.Hyperlinks.Add($ws.Range('A7'), '', ($aba + $ws.Cells.Item(8,$col).Address()), 'Confronto', 'Ver crédito escritural')
    }
}
