"""Ticket 07 (padrão WGM): monta no Excel, pelo montar.ps1, uma planilha pequena com um achado com dinâmica e confere.
Passa só com N de N; a mesma aba com mescla ou nome fora do padrão reprova.

Opt-in: WGM_EXCEL=1 (precisa do Excel). WGM_PYTHON: Python com openpyxl/pandas/pywin32 visíveis sob `-I`.
Sem pwsh no PATH, um shim chama o powershell.exe; os .ps1 vão para uma cópia com BOM (o 5.1 lê sem BOM como ANSI).
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts'))
import conferir_padrao_wgm as CP  # noqa: E402


def _montar(*extra):
    tmp = Path(tempfile.mkdtemp(prefix='wgm07_'))
    scripts = tmp / 'scripts'
    shutil.copytree(AQUI.parent / 'scripts', scripts)
    for ps in [*scripts.glob('*.ps1'), AQUI / 'fluxo_excel_padrao_wgm.ps1']:
        alvo = ps if ps.parent == scripts else tmp / ps.name
        txt = ps.read_text(encoding='utf-8-sig')
        alvo.write_text(txt, encoding='utf-8-sig')
    env = dict(os.environ)
    if not shutil.which('pwsh'):
        (tmp / 'pwsh.cmd').write_text('@powershell.exe %*\r\n')
        env['PATH'] = str(tmp) + os.pathsep + env['PATH']
    py = os.environ.get('WGM_PYTHON', sys.executable)
    try:
        r = subprocess.run(['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                            str(tmp / 'fluxo_excel_padrao_wgm.ps1'), '-Python', py, '-Scripts', str(scripts), *extra],
                           capture_output=True, text=True, env=env, timeout=900)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    m = re.search(r'RESULTADO=(.+\.xlsx)', r.stdout)
    if r.returncode or not m:
        raise AssertionError(f'montagem falhou ({r.returncode}):\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}')
    return Path(m.group(1).strip())


def _padrao_wgm(xlsx):
    import json
    arq = next(p for p in xlsx.parent.rglob('*.json') if 'padrao_wgm' in p.read_text(encoding='utf-8-sig'))
    return json.loads(arq.read_text(encoding='utf-8-sig'))['padrao_wgm']

def _reescrever(origem, destino, troca):
    """Copia o xlsx aplicando troca(nome_parte, texto) nas partes XML."""
    with zipfile.ZipFile(origem) as zi, zipfile.ZipFile(destino, 'w', zipfile.ZIP_DEFLATED) as zo:
        for i in zi.infolist():
            dados = zi.read(i)
            if i.filename.endswith('.xml'):
                dados = troca(i.filename, dados.decode('utf-8')).encode('utf-8')
            zo.writestr(i, dados)


@unittest.skipUnless(os.environ.get('WGM_EXCEL') == '1', 'opt-in: WGM_EXCEL=1 (Excel instalado)')
class TestPadraoWgmNoExcel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.xlsx = _montar()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.xlsx.parent, ignore_errors=True)

    def test_montagem_real_da_n_de_n(self):
        res = CP.conferir(str(self.xlsx))
        self.assertEqual([n for n, _ in res], ['01. Tema'])
        self.assertEqual([(n, m) for n, m in res if m], [])

    def test_json_da_conferencia_traz_padrao_wgm(self):
        self.assertTrue(_padrao_wgm(self.xlsx).startswith('PADRÃO WGM:'))

    def test_falha_de_marcacao_nao_interrompe_entrega(self):
        xlsx = _montar('-FalhaMarcacao')
        try:
            self.assertTrue(xlsx.is_file())
            self.assertIn('FALHA', _padrao_wgm(xlsx))
        finally:
            shutil.rmtree(xlsx.parent, ignore_errors=True)

    def test_mescla_reprova(self):
        ruim = self.xlsx.with_name('mescla.xlsx')
        parte = CP._abas(zipfile.ZipFile(self.xlsx))[0]
        alvo = next(p for n, _, p in parte if n == '01. Tema')
        _reescrever(self.xlsx, ruim, lambda f, x: re.sub(
            r'</sheetData>', '</sheetData><mergeCells count="1"><mergeCell ref="H1:I1"/></mergeCells>', x, count=1)
            if f == alvo and '<mergeCell ' not in x else x)
        motivos = dict(CP.conferir(str(ruim)))['01. Tema']
        self.assertTrue(any('mesclada' in m for m in motivos), motivos)

    def test_nome_fora_do_padrao_reprova(self):
        ruim = self.xlsx.with_name('nome.xlsx')
        _reescrever(self.xlsx, ruim, lambda f, x: x.replace('01. Tema', 'Ev Tema'))
        motivos = dict(CP.conferir(str(ruim)))['Ev Tema']
        self.assertTrue(any('nome fora do padrão' in m for m in motivos), motivos)


if __name__ == '__main__':
    unittest.main()
