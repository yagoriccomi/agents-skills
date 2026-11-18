"""
transcrever.py — Script genérico de transcrição de aulas
Suporta: AssemblyAI e Groq Whisper
Aceita: qualquer formato de vídeo/áudio via ffmpeg
Idempotente: pula aulas já transcritas (--force para reprocessar)

Uso:
  python transcrever.py --pasta "/caminho/curso" --provider groq
  python transcrever.py --pasta "/caminho/curso" --provider assemblyai --force
  python transcrever.py --pasta "/caminho/curso" --dry-run
"""

import argparse
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# ---------------------------------------------------------------------------
# .env loader (override — variáveis de ambiente do sistema têm prioridade)
# ---------------------------------------------------------------------------
def carregar_env(pasta_curso: Path):
    for env_path in [pasta_curso / ".env", Path(__file__).parent / ".env", Path(__file__).parent.parent / ".env"]:
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip())

# ---------------------------------------------------------------------------
# Detecção automática de estrutura de pastas
# ---------------------------------------------------------------------------
NUMBERED_PREFIX = re.compile(
    r"^(?:M[OÓ]DULO|MODULO|Modulo|Module|Aula|AULA|Lesson|Parte|PARTE|"
    r"Cap[ií]tulo|CAP[IÍ]TULO|Unidade|UNIDADE|Semana|SEMANA|Unit)\s*"
    r"([IVXLCDM]+|\d+)",
    re.IGNORECASE,
)

ROMAN = {"I":1,"II":2,"III":3,"IV":4,"V":5,"VI":6,"VII":7,"VIII":8,
         "IX":9,"X":10,"XI":11,"XII":12,"XIII":13,"XIV":14,"XV":15,
         "XVI":16,"XVII":17,"XVIII":18,"XIX":19,"XX":20}

VIDEO_EXTS = {".ts", ".mp4", ".mkv", ".webm", ".avi", ".mov"}
AUDIO_EXTS = {".mp3", ".m4a", ".wav", ".flac", ".ogg", ".aac"}
MATERIAL_EXTS = {".pdf", ".pptx", ".xlsx", ".docx", ".ppt", ".xls", ".doc"}
BLACKLIST_DIRS = {"audio_chunks", "base_conhecimento", "relatorios", "TRANSCRICOES"}
MEDIA_EXTS = VIDEO_EXTS | AUDIO_EXTS


def _normalizar_nome(nome: str) -> str:
    """Remove caracteres especiais, espaços viram underscore."""
    nome = re.sub(r"[^\w\s\-]", "", nome, flags=re.UNICODE)
    nome = re.sub(r"\s+", "_", nome.strip())
    return nome


def _sort_key(d: Path) -> tuple:
    """Ordena: pastas numeradas primeiro (por número), resto alfabético depois."""
    m = NUMBERED_PREFIX.search(d.name)
    if m:
        num_str = m.group(1).upper()
        num = ROMAN.get(num_str, None)
        if num is None:
            try:
                num = int(num_str)
            except ValueError:
                num = 9999
        return (0, num, d.name.lower())
    return (1, 0, d.name.lower())


def detectar_estrutura(pasta: Path, formatos: set) -> list[dict]:
    """Detecta aulas/módulos permissivamente: qualquer subpasta com vídeo/áudio é válida."""
    all_media = MEDIA_EXTS | formatos
    aulas = []

    subdirs = sorted(
        [d for d in pasta.iterdir() if d.is_dir() and d.name not in BLACKLIST_DIRS],
        key=_sort_key,
    )

    matched_dirs = [
        d for d in subdirs
        if any(f.suffix.lower() in all_media for f in d.rglob("*") if f.is_file())
    ]

    if not matched_dirs:
        videos_raiz = sorted(
            f for f in pasta.iterdir()
            if f.is_file() and f.suffix.lower() in all_media
        )
        if videos_raiz:
            matched_dirs = [pasta]

    for d in matched_dirs:
        if d == pasta:
            videos = sorted(f for f in d.iterdir() if f.is_file() and f.suffix.lower() in all_media)
            materiais = sorted(f for f in d.iterdir() if f.is_file() and f.suffix.lower() in MATERIAL_EXTS)
        else:
            videos = sorted(f for f in d.rglob("*") if f.is_file() and f.suffix.lower() in all_media)
            materiais = sorted(f for f in d.rglob("*") if f.is_file() and f.suffix.lower() in MATERIAL_EXTS)

        if videos:
            aulas.append({
                "nome": _normalizar_nome(d.name) if d != pasta else _normalizar_nome(videos[0].stem),
                "dir": d,
                "videos": videos,
                "materiais": materiais,
            })

    return aulas

# ---------------------------------------------------------------------------
# ffmpeg: extração e fatiamento de áudio
# ---------------------------------------------------------------------------
def extrair_audio(video: Path, audio: Path, bitrate: str = "64k"):
    if audio.exists() and audio.stat().st_size > 0:
        print(f"  [OK] Áudio já existe: {audio.name}")
        return
    print(f"  Extraindo áudio: {video.name} → {audio.name}")
    cmd = ["ffmpeg", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-b:a", bitrate, str(audio)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg erro: {result.stderr[-500:]}")


def calcular_duracao(audio: Path) -> float:
    cmd = ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", str(audio)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return float(json.loads(result.stdout)["format"]["duration"])


def fatiar_audio(audio: Path, chunk_dir: Path, prefixo: str, chunk_mb: int = 20) -> list[Path]:
    tamanho = audio.stat().st_size
    limite = chunk_mb * 1024 * 1024
    if tamanho <= limite:
        return [audio]

    duracao = calcular_duracao(audio)
    n = math.ceil(tamanho / limite)
    dur_chunk = duracao / n
    chunks = []
    for i in range(n):
        saida = chunk_dir / f"{prefixo}_chunk{i:03d}.mp3"
        if not saida.exists():
            subprocess.run([
                "ffmpeg", "-y", "-i", str(audio),
                "-ss", str(i * dur_chunk), "-t", str(dur_chunk),
                "-c", "copy", str(saida)
            ], capture_output=True)
        chunks.append(saida)
        print(f"    Chunk {i+1}/{n}: {saida.name} ({saida.stat().st_size/1e6:.1f} MB)")
    return chunks

# ---------------------------------------------------------------------------
# Groq Whisper
# ---------------------------------------------------------------------------
def transcrever_groq(chunk: Path, api_key: str, modelo: str, idioma: str) -> str:
    from groq import Groq, RateLimitError
    client = Groq(api_key=api_key)
    while True:
        try:
            with open(chunk, "rb") as f:
                resp = client.audio.transcriptions.create(
                    file=(chunk.name, f), model=modelo, language=idioma, response_format="text"
                )
            return resp if isinstance(resp, str) else resp.text
        except RateLimitError as e:
            m = re.search(r"try again in (\d+)m(\d+(?:\.\d+)?)s", str(e))
            espera = (int(m.group(1)) * 60 + float(m.group(2)) + 10) if m else 1260
            print(f"  [RATE LIMIT] Aguardando {int(espera//60)}min {int(espera%60)}s...")
            time.sleep(espera)

# ---------------------------------------------------------------------------
# AssemblyAI
# ---------------------------------------------------------------------------
def _request_with_retry(fn, descricao: str, max_retries: int = 3):
    delays = [30, 60, 120]
    for attempt in range(max_retries + 1):
        r = fn()
        if r.status_code not in (401, 429):
            return r
        if attempt == max_retries:
            r.raise_for_status()
        wait = delays[min(attempt, len(delays) - 1)]
        print(f"  [RETRY {attempt+1}/{max_retries}] {descricao} — HTTP {r.status_code}, aguardando {wait}s...")
        time.sleep(wait)
    return r


def transcrever_assemblyai(audio: Path, api_key: str, idioma: str) -> str:
    import requests
    base = "https://api.assemblyai.com/v2"
    headers = {"authorization": api_key, "content-type": "application/json"}

    print(f"  Upload: {audio.name} ({audio.stat().st_size/1e6:.0f} MB)...")
    r = _request_with_retry(
        lambda: requests.post(f"{base}/upload", headers={"authorization": api_key},
                              data=open(audio, "rb")),
        f"upload {audio.name}")
    r.raise_for_status()
    upload_url = r.json()["upload_url"]

    print(f"  Transcrevendo...")
    r = _request_with_retry(
        lambda: requests.post(f"{base}/transcript", headers=headers,
                              json={"audio_url": upload_url, "language_code": idioma,
                                    "speech_models": ["universal-2"]}),
        "criar transcript")
    if not r.ok:
        raise RuntimeError(f"AssemblyAI erro: {r.status_code} — {r.text}")
    job_id = r.json()["id"]

    while True:
        time.sleep(10)
        r = requests.get(f"{base}/transcript/{job_id}", headers=headers)
        status = r.json()["status"]
        if status == "completed":
            return r.json().get("text", "")
        elif status == "error":
            raise RuntimeError(f"AssemblyAI erro: {r.json().get('error')}")
        print(f"    Status: {status}")

# ---------------------------------------------------------------------------
# Processamento de uma aula
# ---------------------------------------------------------------------------
def processar_aula(aula: dict, saida: Path, chunks_dir: Path,
                   provider: str, api_key: str, modelo_groq: str,
                   idioma: str, chunk_mb: int, force: bool) -> Path | None:
    nome = aula["nome"]
    saida_txt = saida / f"{nome}.txt"

    if saida_txt.exists() and saida_txt.stat().st_size > 0 and not force:
        print(f"  [SKIP] Já transcrito: {saida_txt.name} ({saida_txt.stat().st_size} bytes)")
        return saida_txt

    partes_texto = []
    for idx, video in enumerate(aula["videos"], 1):
        sufixo = f"_parte{idx}" if len(aula["videos"]) > 1 else ""
        audio = chunks_dir / f"{nome}{sufixo}.mp3"
        extrair_audio(video, audio)

        if provider == "groq":
            chunks = fatiar_audio(audio, chunks_dir, f"{nome}{sufixo}", chunk_mb)
            textos = []
            for i, chunk in enumerate(chunks):
                print(f"  Transcrevendo chunk {i+1}/{len(chunks)}: {chunk.name}")
                textos.append(transcrever_groq(chunk, api_key, modelo_groq, idioma))
            partes_texto.append(" ".join(textos))
        else:
            partes_texto.append(transcrever_assemblyai(audio, api_key, idioma))

    separador = "\n\n"
    for i in range(1, len(partes_texto)):
        separador_label = f"\n\n--- PARTE {i+1} ---\n\n"
        partes_texto[i] = separador_label + partes_texto[i]

    texto_final = partes_texto[0] + "".join(partes_texto[1:])
    saida_txt.write_text(texto_final, encoding="utf-8")
    print(f"  [SALVO] {saida_txt.name} ({len(texto_final)} chars)")
    return saida_txt

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Transcrição genérica de aulas de curso")
    parser.add_argument("--pasta", required=True, help="Pasta raiz do curso")
    parser.add_argument("--saida", help="Pasta de saída (default: PASTA/TRANSCRICOES)")
    parser.add_argument("--provider", choices=["assemblyai", "groq"], default="groq")
    parser.add_argument("--formatos", default="ts,mp4,mkv,webm,mp3,m4a,wav")
    parser.add_argument("--chunk-mb", type=int, default=20)
    parser.add_argument("--idioma", default="pt")
    parser.add_argument("--modelo-groq", default="whisper-large-v3-turbo")
    parser.add_argument("--dry-run", action="store_true", help="Apenas mostra o que seria feito")
    parser.add_argument("--force", action="store_true", help="Reprocessa mesmo se .txt já existe")
    args = parser.parse_args()

    pasta = Path(args.pasta)
    if not pasta.exists():
        print(f"ERRO: Pasta não encontrada: {pasta}")
        sys.exit(1)

    saida = Path(args.saida) if args.saida else pasta / "TRANSCRICOES"
    saida.mkdir(parents=True, exist_ok=True)
    chunks_dir = saida / "audio_chunks"
    chunks_dir.mkdir(parents=True, exist_ok=True)

    carregar_env(pasta)

    formatos = set(f".{f.strip().lstrip('.')}" for f in args.formatos.split(","))

    aulas = detectar_estrutura(pasta, formatos | AUDIO_EXTS)
    if not aulas:
        print(f"ERRO: Nenhuma aula encontrada em {pasta}")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"TRANSCRIÇÃO — {len(aulas)} aulas encontradas")
    print(f"Provider: {args.provider} | Idioma: {args.idioma}")
    print(f"Saída: {saida}")
    print(f"Idempotente: {'--force ativo' if args.force else 'pula existentes'}")
    print(f"{'='*60}\n")

    for i, aula in enumerate(aulas, 1):
        print(f"\n[{i}/{len(aulas)}] {aula['nome']}")
        print(f"  Vídeos: {len(aula['videos'])} | Materiais: {len(aula['materiais'])}")
        for v in aula["videos"]:
            print(f"    📹 {v.name}")
        for m in aula["materiais"]:
            print(f"    📄 {m.name}")

    if args.dry_run:
        print(f"\n[DRY RUN] Nenhuma transcrição executada.")
        return

    key_env = "ASSEMBLYAI_API_KEY" if args.provider == "assemblyai" else "GROQ_API_KEY"
    api_key = os.environ.get(key_env, "")
    if not api_key:
        print(f"\nERRO: {key_env} não encontrada.")
        print(f"Configure com: setx {key_env} \"sua_chave_aqui\"")
        print(f"Ou crie um .env na pasta do curso com: {key_env}=sua_chave")
        sys.exit(1)

    manifest = []
    for idx_aula, aula in enumerate(aulas):
        if idx_aula > 0:
            time.sleep(3)
        txt = processar_aula(aula, saida, chunks_dir, args.provider, api_key,
                             args.modelo_groq, args.idioma, args.chunk_mb, args.force)
        if txt and txt.exists():
            manifest.append({
                "aula": aula["nome"],
                "arquivo": txt.name,
                "caracteres": txt.stat().st_size,
                "videos": [v.name for v in aula["videos"]],
                "materiais": [m.name for m in aula["materiais"]],
                "provider": args.provider,
                "data": time.strftime("%Y-%m-%d %H:%M"),
            })

    manifest_path = saida / "transcricao_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n{'='*60}")
    print(f"CONCLUÍDO! {len(manifest)} aulas transcritas.")
    print(f"Manifest: {manifest_path}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
