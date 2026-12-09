"""Os testes rodam a skill da pasta em que estão (sem fixar versão publicada): o supervisor só se relança da cópia
fixada fora dos testes (2.3.0)."""
import os

os.environ.setdefault('DIAG_V2_FIXADA', '1')
