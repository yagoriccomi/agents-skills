"""Carrega o motor da mesma publicação que contém o e-mail."""
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / 'scripts'


def scripts_diagnostico(precisa: str) -> Path:
    if not (SCRIPTS / precisa).is_file():
        raise FileNotFoundError(f'{precisa} ausente da publicação: {SCRIPTS}')
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    return SCRIPTS
