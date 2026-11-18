param([string]$Entrada, [string]$Saida, [string]$Aba='Sumário Executivo')
$ErrorActionPreference='Stop'

function Formatar-SumarioExecutivo($planilha) {
    $larguras = @{
        '#' = 5; 'Item' = 34; 'Escopo' = 15; 'Situação Identificada' = 68
        'Valor (R$)' = 18; '% Total' = 11; 'Risco' = 10; 'Base Legal' = 72
    }
    $tabelas = @($planilha.ListObjects | Where-Object { $_.Name -in 'TabOportunidades','TabRiscos' })
    if (-not $tabelas.Count) { return }
    # Todas as larguras primeiro: a segunda tabela pode compartilhar colunas com a primeira.
    foreach ($t in $tabelas) {
        foreach ($col in $t.ListColumns) {
            if ($larguras.ContainsKey($col.Name)) { $col.Range.ColumnWidth = $larguras[$col.Name] }
        }
    }
    foreach ($t in $tabelas) {
        if ($t.ListRows.Count) {
            $dados = $t.DataBodyRange
            $dados.VerticalAlignment = -4160 # xlTop
            $dados.WrapText = $true
            foreach ($col in $t.ListColumns) {
                $alinhamento = switch ($col.Name) {
                    { $_ -in '#','Risco' } { -4108; break }
                    { $_ -in 'Valor (R$)','% Total' } { -4152; break }
                    default { -4131 }
                }
                $col.DataBodyRange.HorizontalAlignment = $alinhamento
            }
            $null = $dados.Rows.AutoFit()
            foreach ($linha in $dados.Rows) {
                $linha.RowHeight = [Math]::Min(409.5, [Math]::Max(23, $linha.RowHeight + 3))
            }
            # Arestas e divisórias contínuas, incluindo células vazias da tabela.
            foreach ($indice in 7,8,9,10,11,12) {
                if (($indice -eq 12 -and $dados.Rows.Count -lt 2) -or ($indice -eq 11 -and $dados.Columns.Count -lt 2)) { continue }
                $borda = $dados.Borders.Item($indice)
                $borda.LineStyle = 1
                $borda.Weight = 2
                $borda.Color = 13882323 # RGB(211,211,211)
            }
        }
        if ($t.ShowTotals) {
            $borda = $t.TotalsRowRange.Borders.Item(8)
            $borda.LineStyle = 1
            $borda.Weight = -4138 # xlMedium
            $borda.Color = 8421504
        }
    }
    if ($tabelas.Count -gt 1) {
        $null = $planilha.Activate()
        $janela = $planilha.Application.ActiveWindow
        $primeira = ($tabelas | Sort-Object { $_.HeaderRowRange.Row } | Select-Object -First 1)
        if ($janela.FreezePanes -and $janela.SplitRow -gt 0) {
            $corte = $janela.SplitRow
            $prendeSecao = $corte -ge $primeira.HeaderRowRange.Row
            if (-not $prendeSecao) {
                $inicio = $primeira.Range.Column
                $fim = $inicio + $primeira.ListColumns.Count - 1
                $titulos = $planilha.Range($planilha.Cells.Item(1,$inicio), $planilha.Cells.Item($corte,$fim)).Value2
                foreach ($texto in $titulos) {
                    if ([string]$texto -match '^\s*(OPORTUNIDADES?|RISCOS?)\b') { $prendeSecao=$true; break }
                }
            }
            if ($prendeSecao) {
                $colunas = $janela.SplitColumn
                $janela.FreezePanes = $false
                $janela.SplitRow = 0
                $janela.SplitColumn = $colunas
                if ($colunas) { $janela.FreezePanes = $true }
                $janela.ScrollRow = 1
            }
        }
    }
}

if ($MyInvocation.InvocationName -ne '.') {
    if (-not $Entrada -or -not $Saida) { throw 'Informe -Entrada e -Saida para criar uma cópia.' }
    $origem = (Resolve-Path -LiteralPath $Entrada).Path
    $destino = [IO.Path]::GetFullPath($Saida)
    if ([IO.Path]::GetExtension($origem) -ne [IO.Path]::GetExtension($destino) -or
        [IO.Path]::GetExtension($origem) -notin '.xlsx','.xlsm') { throw 'Preserve o formato Excel da origem.' }
    foreach ($f in $origem,$destino) {
        if (Test-Path -LiteralPath (Join-Path (Split-Path $f) ('~$'+(Split-Path $f -Leaf)))) { throw "Arquivo aberto: $f" }
    }
    if (Test-Path -LiteralPath $destino) { throw 'Informe um nome novo para a revisão.' }
    $copia = Join-Path (Split-Path $destino) ([guid]::NewGuid().ToString('N')+[IO.Path]::GetExtension($origem))
    [IO.File]::Copy($origem,$copia,$false)
    $xl=$null; $wb=$null
    try {
        $xl=New-Object -ComObject Excel.Application
        $xl.Visible=$false; $xl.DisplayAlerts=$false; $xl.EnableEvents=$false; $xl.AutomationSecurity=3
        for ($k=0; $k -lt 120; $k++) {
            try { $null=$xl.Workbooks.Open($copia,0); break }
            catch { if ("$_" -notmatch '80010001|8001010A|ocupad|rejeitada' -or $k -eq 119) { throw }; Start-Sleep -Milliseconds 300 }
        }
        for ($k=0; $k -lt 120; $k++) {
            try { $wb=$xl.Workbooks.Item((Split-Path $copia -Leaf)); if ($wb.Worksheets.Count) { break } } catch {}
            Start-Sleep -Milliseconds 300
        }
        $ws=$wb.Worksheets.Item($Aba)
        if (-not @($ws.ListObjects | Where-Object { $_.Name -in 'TabRiscos','TabOportunidades' }).Count) { throw 'O Sumário não contém as tabelas esperadas.' }
        Formatar-SumarioExecutivo $ws
        $wb.Save()
        $wb.Close($false); $wb=$null
        [IO.File]::Move($copia,$destino)
    } finally {
        if ($wb) { $wb.Close($false) }
        if ($xl) { $xl.Quit() }
        if (Test-Path -LiteralPath $copia) { Remove-Item -LiteralPath $copia }
    }
}
