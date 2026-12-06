"""Operação 001. A preparação do YouTube só produz um manifesto local."""

from __future__ import annotations

import argparse
import base64
import json
import logging
import time
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from . import ffmpeg, topics, youtube
from .config import Settings
from .history import History
from .nexus_queue import Queue
from .pipeline import Studio
from .script import script_from_data
from .utils import redact

LANGUAGE = "pt-BR"
RESEARCH_FEEDS = ["https://www.jpl.nasa.gov/feeds/news/"]
LOG = logging.getLogger("nexus")


def settings(root: Path) -> Settings:
    return Settings(
        language=LANGUAGE, channel_name="Nexus Media", style="facts", upload=False, privacy="private",
        tts_engine="system", tts_fallback=False, align="none", tts_rate="-8%",
        offline=True, media_dir=str(root / "illustrations"), background_video="",
        resolution=(540, 960), fps=24, preset="ultrafast", transition="none", max_shot_seconds=0,
        caption_position="lower", caption_emoji=False, download_fonts=False, music_volume=0, sound_effects=False,
        end_cta="", seo_keywords=False, output_dir=str(root / "output"), data_dir=str(root / "data"),
    )


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def bundle_from(path: Path, media: Path | None) -> dict:
    bundle = read_json(path)
    if not isinstance(bundle, dict) or not isinstance(bundle.get("script"), dict):
        raise ValueError("O briefing precisa conter um objeto script.")
    script = bundle["script"]
    sources = bundle.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ValueError("Informe pelo menos uma fonte editorial.")
    for source in sources:
        url = urlsplit(source.get("url", "")) if isinstance(source, dict) else urlsplit("")
        if (url.scheme != "https" or not url.hostname or url.username or url.password
                or url.query or url.fragment or not str(source.get("finding", "")).strip()):
            raise ValueError("Use URLs HTTPS públicas sem parâmetros mais uma conclusão por fonte.")
    if script.get("language") != LANGUAGE:
        raise ValueError("O roteiro deve declarar pt-BR.")
    normalized = script_from_data(script, Settings(language=LANGUAGE))
    if not normalized.scenes or not normalized.narration.strip():
        raise ValueError("O roteiro precisa conter narração.")
    assets = {}
    if media is not None:
        if not bundle.get("visual_rights"):
            raise ValueError("Descreva os direitos dos arquivos visuais em visual_rights.")
        for file in sorted(media.iterdir()):
            if file.is_file() and file.suffix.lower() in {".png", ".jpg", ".jpeg"}:
                if len(assets) >= 12 or file.stat().st_size > 1_000_000:
                    raise ValueError("Limite de 12 imagens JPEG/PNG de até 1 MB cada.")
                assets[file.name] = base64.b64encode(file.read_bytes()).decode("ascii")
        if not assets:
            raise ValueError("O diretório de mídia precisa conter imagens JPEG ou PNG.")
    return {"script": normalized.to_dict(), "sources": sources, "assets": assets,
            "visual_rights": bundle.get("visual_rights") or "Fundos procedurais do Purffle Shorts."}


def due(value: str) -> float:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.utcoffset() is not None:
            return parsed.timestamp()
    except (ValueError, OverflowError):
        pass
    raise argparse.ArgumentTypeError("Informe data e hora ISO 8601 com fuso horário.")


def render(root: Path, job: dict) -> Path:
    bundle = json.loads(job["bundle"])
    cfg = settings(root)
    media = Path(cfg.media_dir)
    media.mkdir(parents=True)
    for name, encoded in bundle["assets"].items():
        (media / name).write_bytes(base64.b64decode(encoded))
    script = script_from_data(bundle["script"], cfg)
    script.description += "\n\nFontes:\n" + "\n".join(s["url"] for s in bundle["sources"])
    studio = Studio(cfg, progress=lambda stage, percent, message: LOG.debug("%s %s%%", stage, percent))
    result = studio.make(script=script, upload=False)
    if not result.ok:
        raise RuntimeError(result.error)
    meta = read_json(result.folder / "metadata.json")
    probe = ffmpeg.probe(result.video)
    audio_lufs = ffmpeg.loudness(result.video)
    subtitles = (result.folder / "captions.srt").read_text(encoding="utf-8")
    if not (
        probe["has_audio"] and probe["has_video"] and 5 <= probe["duration"] <= 60
        and audio_lufs is not None and -40 < audio_lufs < 0 and "-->" in subtitles
        and meta["voice"].startswith("system:") and meta["language"] == LANGUAGE
        and probe["width"] * 16 == probe["height"] * 9
    ):
        raise RuntimeError("O MP4 não passou na verificação de áudio, vídeo, duração ou legendas.")
    write_json(result.folder / "nexus.json", {
        "job_id": job["id"], "mode": "simulation", "state": "simulated",
        "sources": bundle["sources"], "visual_rights": bundle["visual_rights"],
        "youtube": {"transport": "disabled", "video_id": None, "metrics": None,
                    "request_body": youtube.build_body(cfg, meta["title"], meta["description"], meta["tags"],
                                                       meta["category_id"], LANGUAGE)},
        "technical_analysis": {**probe, "integrated_lufs": audio_lufs, "render_seconds": result.seconds,
                               "bytes": result.video.stat().st_size, "timing": meta["timing"]},
    })
    return result.folder


def work(queue: Queue, root: Path) -> int:
    job = queue.claim(time.time())
    if not job:
        LOG.info("Nenhum trabalho disponível.")
        return 0
    LOG.info("Trabalho %s, tentativa %d", job["id"], job["attempt"])
    try:
        output = render(root / "runs" / job["id"] / job["token"], job)
    except Exception as exc:
        message = redact(exc)[:500]
        queue.finish(job, time.time(), error=message)
        LOG.error("%s", message)
        return 1
    if not queue.finish(job, time.time(), output=str(output)):
        LOG.error("A reserva expirou antes do término. Saída sem confirmação em %s", output)
        return 1
    print(output)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/nexus"))
    actions = parser.add_subparsers(dest="action", required=True)
    enqueue = actions.add_parser("enqueue", help="Incluir briefing revisado e imagens licenciadas na fila")
    enqueue.add_argument("briefing", type=Path)
    enqueue.add_argument("--media", type=Path)
    enqueue.add_argument("--at", type=due, help="Data ISO 8601 com fuso para liberar a renderização")
    research = actions.add_parser("research", help="Coletar uma pauta de ciência da NASA para revisão")
    research.add_argument("output", type=Path)
    retry = actions.add_parser("retry", help="Recolocar um trabalho que esgotou as tentativas")
    retry.add_argument("job_id")
    draft = actions.add_parser("draft", help="Criar roteiro preliminar a partir de notas para revisão")
    draft.add_argument("notes", type=Path)
    draft.add_argument("output", type=Path)
    draft.add_argument("--model", required=True)
    actions.add_parser("work", help="Renderizar em simulação até um trabalho disponível")
    actions.add_parser("status", help="Listar trabalhos e eventos em JSON")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    root = args.root.resolve()
    try:
        if args.action == "research":
            cfg = settings(root)
            history = History(cfg.data_path / "research.sqlite3")
            pick = topics.from_rss(replace(cfg, rss_feeds=RESEARCH_FEEDS), history)
            if not pick or not pick.key.startswith("rss:https://"):
                raise RuntimeError("O feed não forneceu uma nova pauta HTTPS.")
            args.output.write_text(
                f"# {pick.subject}\n\nFonte: {pick.key[4:]}\n\n{pick.context}\n",
                encoding="utf-8",
            )
            history.mark_topic(pick.key)
            return 0
        if args.action == "draft":
            cfg = replace(settings(root), offline=False, llm_provider="ollama",
                          llm_model=args.model, llm_base_url="http://127.0.0.1:11434/v1")
            script, _, _ = Studio(cfg).draft(document=args.notes, style="facts")
            write_json(args.output, {"script": script.to_dict(), "sources": []})
            return 0
        queue = Queue(root / "queue.sqlite3")
        if args.action == "enqueue":
            print(queue.enqueue(bundle_from(args.briefing, args.media), args.at if args.at is not None else time.time()))
        elif args.action == "retry":
            queue.retry(args.job_id, time.time())
        elif args.action == "work":
            return work(queue, root)
        else:
            print(json.dumps(queue.status(), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        LOG.error("%s", redact(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
