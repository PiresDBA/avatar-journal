"""Live Daily Creator Radar for trusted AI creators & format benchmarks."""

from __future__ import annotations

import html as html_lib
import json
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

import requests

from .memory_store import EditorialMemoryStore, slugify
from .semantic_dedup import SemanticDeduplicator

HTTP_TIMEOUT = 15
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)
DEFAULT_RADAR_CONFIG = Path(__file__).resolve().parents[2] / "data" / "creator_radar_sources.json"

_AI_CLUSTER_TOPICS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("claude", ("claude", "anthropic", "claude code", "sonnet", "opus")),
    ("agents", ("agent", "agents", "agentes", "agentic", "agénticos", "workflow", "workflows")),
    ("mcp", ("mcp", "model context protocol")),
    ("open-source", ("open-source", "open source", "codigo aberto", "código aberto", "local llm", "github")),
    ("video-avatar", ("video", "vídeo", "avatar", "avatares", "faceless", "shorts", "animar", "comfy")),
    ("automation", ("automacao", "automação", "automatizar", "n8n", "make.com", "browser-use")),
    ("gemini", ("gemini", "google ai", "notebooklm", "veo")),
    ("openai-codex", ("openai", "gpt-", "codex", "chatgpt", "sora")),
    ("website-design", ("website", "websites", "frontend", "ai-slop", "design")),
    ("security", ("security", "segurança", "cybersecurity", "vulnerability", "prompt injection")),
    ("free-tools", ("gratis", "grátis", "free", "gratuito", "gratuitas", "sem custo", "r$ 0")),
)


def load_radar_config(config_path: Path | None = None) -> dict[str, Any]:
    path = Path(config_path) if config_path else DEFAULT_RADAR_CONFIG
    if not path.is_file():
        return {"sources": []}
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_iso_or_rfc_date(raw: str) -> datetime | None:
    txt = (raw or "").strip()
    if not txt:
        return None
    try:
        dt = datetime.fromisoformat(txt.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        pass
    try:
        dt = parsedate_to_datetime(txt)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def _extract_ai_tags(text: str, base_focus: list[str] | None = None) -> tuple[list[str], list[str]]:
    lowered = (text or "").lower()
    topics: list[str] = []
    for topic, patterns in _AI_CLUSTER_TOPICS:
        if any(pat in lowered for pat in patterns):
            topics.append(topic)
    entities: list[str] = []
    for cand in ("Anthropic", "Claude", "Claude Code", "OpenAI", "GPT", "Codex", "Gemini", "Google", "GitHub", "MCP", "n8n", "ComfyUI", "Ollama", "Higgsfield"):
        if cand.lower() in lowered:
            entities.append(cand)
    keywords = list(dict.fromkeys(topics + [str(f).lower() for f in (base_focus or [])[:4]]))
    return entities[:6], keywords[:8]


def _clean_text(raw: str, max_len: int = 280) -> str:
    txt = html_lib.unescape(raw or "")
    txt = re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", txt, flags=re.S)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt[:max_len]


def _parse_youtube_rss(src: dict[str, Any], cutoff_dt: datetime, max_per_source: int) -> list[dict[str, Any]]:
    resp = requests.get(src["url"], headers={"User-Agent": USER_AGENT}, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    root = ET.fromstring(resp.text)
    ns = {
        "a": "http://www.w3.org/2005/Atom",
        "yt": "http://www.youtube.com/xml/schemas/2015",
        "m": "http://search.yahoo.com/mrss/",
    }
    items: list[dict[str, Any]] = []
    for entry in root.findall("a:entry", ns):
        vid = (entry.findtext("yt:videoId", "", ns) or "").strip()
        title = _clean_text(entry.findtext("a:title", "", ns) or "", max_len=160)
        pub_raw = (entry.findtext("a:published", "", ns) or "").strip()
        pub_dt = _parse_iso_or_rfc_date(pub_raw)
        if pub_dt and pub_dt < cutoff_dt:
            continue
        link_el = entry.find("a:link", ns)
        href = (link_el.attrib.get("href", "") if link_el is not None else "").strip() or (
            f"https://www.youtube.com/watch?v={vid}" if vid else src["url"]
        )
        desc = _clean_text(entry.findtext("m:group/m:description", "", ns) or "", max_len=240)
        is_short = "/shorts/" in href.lower()
        combined = f"{title} {desc}"
        entities, keywords = _extract_ai_tags(combined, src.get("focus"))
        pub_day = pub_dt.strftime("%Y-%m-%d") if pub_dt else ""
        recency_bonus = 10.0 if (pub_dt and (datetime.now(timezone.utc) - pub_dt).days <= 5) else 4.0
        items.append(
            {
                "slug": slugify(f"radar-{src['id']}-{vid or title[:48]}"),
                "title": f"[{src['name']}] {title}",
                "summary": desc or f"Publicado por {src['name']} em {pub_day or 'recente'}.",
                "program": "quinta",
                "category": "Radar de Criadores",
                "primary_source": "creator_radar",
                "source_url": href,
                "entities": entities,
                "keywords": keywords,
                "metrics": {
                    "creator_id": src["id"],
                    "creator_name": src["name"],
                    "creator_lang": src.get("lang", "en"),
                    "source_type": "youtube_rss",
                    "video_id": vid,
                    "published": pub_day,
                    "is_short": is_short,
                    "role": src.get("role", "creator_radar"),
                    "requires_primary_source_verification": True,
                },
                "raw_score": 56.0 + recency_bonus + (4.0 if is_short else 0.0),
            }
        )
        if len(items) >= max_per_source:
            break
    return items


def _parse_generic_rss(src: dict[str, Any], cutoff_dt: datetime, max_per_source: int) -> list[dict[str, Any]]:
    resp = requests.get(src["url"], headers={"User-Agent": USER_AGENT}, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    root = ET.fromstring(resp.text)
    items: list[dict[str, Any]] = []

    rss_items = root.findall(".//item")
    if rss_items:
        for node in rss_items:
            title = _clean_text(node.findtext("title") or "", max_len=160)
            link = (node.findtext("link") or src["url"]).strip()
            pub_raw = (node.findtext("pubDate") or node.findtext("{http://purl.org/dc/elements/1.1/}date") or "").strip()
            pub_dt = _parse_iso_or_rfc_date(pub_raw)
            if pub_dt and pub_dt < cutoff_dt:
                continue
            desc = _clean_text(node.findtext("description") or "", max_len=240)
            if not title:
                continue
            entities, keywords = _extract_ai_tags(f"{title} {desc}", src.get("focus"))
            pub_day = pub_dt.strftime("%Y-%m-%d") if pub_dt else ""
            items.append(
                {
                    "slug": slugify(f"radar-{src['id']}-{title[:48]}"),
                    "title": f"[{src['name']}] {title}",
                    "summary": desc or f"Artigo de {src['name']} ({pub_day}).",
                    "program": "quinta",
                    "category": "Radar de Criadores",
                    "primary_source": "creator_radar",
                    "source_url": link,
                    "entities": entities,
                    "keywords": keywords,
                    "metrics": {
                        "creator_id": src["id"],
                        "creator_name": src["name"],
                        "creator_lang": src.get("lang", "en"),
                        "source_type": "rss",
                        "published": pub_day,
                        "is_short": False,
                        "role": src.get("role", "creator_radar"),
                        "requires_primary_source_verification": True,
                    },
                    "raw_score": 52.0 if src.get("role") == "creator_radar" else 42.0,
                }
            )
            if len(items) >= max_per_source:
                break
        return items

    ns = {"a": "http://www.w3.org/2005/Atom"}
    for entry in root.findall("a:entry", ns):
        title = _clean_text(entry.findtext("a:title", "", ns) or "", max_len=160)
        pub_raw = (entry.findtext("a:published", "", ns) or entry.findtext("a:updated", "", ns) or "").strip()
        pub_dt = _parse_iso_or_rfc_date(pub_raw)
        if pub_dt and pub_dt < cutoff_dt:
            continue
        link_el = entry.find("a:link", ns)
        link = (link_el.attrib.get("href", "") if link_el is not None else "").strip() or src["url"]
        desc = _clean_text(entry.findtext("a:summary", "", ns) or "", max_len=240)
        if not title:
            continue
        entities, keywords = _extract_ai_tags(f"{title} {desc}", src.get("focus"))
        pub_day = pub_dt.strftime("%Y-%m-%d") if pub_dt else ""
        items.append(
            {
                "slug": slugify(f"radar-{src['id']}-{title[:48]}"),
                "title": f"[{src['name']}] {title}",
                "summary": desc or f"Artigo de {src['name']} ({pub_day}).",
                "program": "quinta",
                "category": "Radar de Criadores",
                "primary_source": "creator_radar",
                "source_url": link,
                "entities": entities,
                "keywords": keywords,
                "metrics": {
                    "creator_id": src["id"],
                    "creator_name": src["name"],
                    "creator_lang": src.get("lang", "en"),
                    "source_type": "atom",
                    "published": pub_day,
                    "is_short": False,
                    "role": src.get("role", "creator_radar"),
                    "requires_primary_source_verification": True,
                },
                "raw_score": 52.0 if src.get("role") == "creator_radar" else 42.0,
            }
        )
        if len(items) >= max_per_source:
            break
    return items


def _parse_html_guides(src: dict[str, Any], max_per_source: int) -> list[dict[str, Any]]:
    resp = requests.get(src["url"], headers={"User-Agent": USER_AGENT}, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    base = src["url"].rstrip("/")
    matches = re.findall(r'<a[^>]*href="(/[a-z0-9\-]+)"[^>]*>(.*?)</a>', resp.text, re.I | re.S)
    by_href: dict[str, str] = {}
    for href, body in matches:
        slug_part = href.strip("/").lower()
        if not slug_part or slug_part in {"edicao-com-ia", "curso", "sobre", "privacidade", "termos"}:
            continue
        label = _clean_text(body, max_len=140)
        label = re.sub(r"^(?:Novo|Em destaque)\s+", "", label, flags=re.I).strip()
        if len(label) < 6:
            continue
        prev = by_href.get(href, "")
        if len(label) > len(prev):
            by_href[href] = label

    items: list[dict[str, Any]] = []
    for href, label in list(by_href.items())[:max_per_source]:
        entities, keywords = _extract_ai_tags(f"{label} {href}", src.get("focus"))
        items.append(
            {
                "slug": slugify(f"radar-{src['id']}-{href.strip('/')}"),
                "title": f"[{src['name']}] {label}",
                "summary": f"Guia pratico gratuito publicado em {base}{href}.",
                "program": "quinta",
                "category": "Radar de Criadores",
                "primary_source": "creator_radar",
                "source_url": f"{base}{href}",
                "entities": entities,
                "keywords": keywords,
                "metrics": {
                    "creator_id": src["id"],
                    "creator_name": src["name"],
                    "creator_lang": src.get("lang", "pt"),
                    "source_type": "html_guides",
                    "published": "live-guide",
                    "is_short": False,
                    "role": src.get("role", "creator_radar"),
                    "requires_primary_source_verification": True,
                },
                "raw_score": 58.0,
            }
        )
    return items


def detect_topic_clusters(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Detect AI themes echoed by 2+ independent creators/sources and boost their score."""
    topic_hits: dict[str, list[dict[str, Any]]] = defaultdict(list)
    known_topics = {t for t, _ in _AI_CLUSTER_TOPICS}
    for item in items:
        for kw in item.get("keywords", []):
            if kw in known_topics:
                topic_hits[kw].append(item)

    clusters: list[dict[str, Any]] = []
    boosted_slugs: set[str] = set()
    for topic, bucket in topic_hits.items():
        creators = sorted({it["metrics"]["creator_id"] for it in bucket})
        if len(creators) >= 2:
            clusters.append(
                {
                    "topic": topic,
                    "creator_count": len(creators),
                    "creators": creators,
                    "titles": [it["title"] for it in bucket[:5]],
                }
            )
            for it in bucket:
                if it["slug"] not in boosted_slugs:
                    it["raw_score"] = min(98.0, float(it.get("raw_score", 55.0)) + 12.0)
                    boosted_slugs.add(it["slug"])
    clusters.sort(key=lambda c: (-c["creator_count"], c["topic"]))
    return clusters


def fetch_creator_radar_items(
    *,
    days: int = 14,
    max_per_source: int = 6,
    include_format_benchmarks: bool = False,
    config_path: Path | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Fetch recent items from curated AI creator RSS feeds and guide portals."""
    cfg = load_radar_config(config_path)
    cutoff_dt = datetime.now(timezone.utc) - timedelta(days=max(1, days))
    items: list[dict[str, Any]] = []
    source_status: dict[str, Any] = {}
    errors: list[str] = []

    for src in cfg.get("sources", []):
        if not src.get("enabled", True):
            continue
        if src.get("role") == "format_benchmark" and not include_format_benchmarks:
            continue
        sid = src["id"]
        stype = src.get("type", "rss")
        try:
            if stype == "youtube_rss":
                fetched = _parse_youtube_rss(src, cutoff_dt=cutoff_dt, max_per_source=max_per_source)
            elif stype == "html_guides":
                fetched = _parse_html_guides(src, max_per_source=max_per_source)
            else:
                fetched = _parse_generic_rss(src, cutoff_dt=cutoff_dt, max_per_source=max_per_source)
            items.extend(fetched)
            source_status[sid] = {"ok": True, "count": len(fetched), "name": src["name"]}
        except Exception as exc:
            err = f"{sid}: {exc}"
            errors.append(err)
            source_status[sid] = {"ok": False, "count": 0, "error": str(exc)[:140]}

    clusters = detect_topic_clusters(items)
    meta = {
        "ok": any(v.get("ok") for v in source_status.values()) if source_status else False,
        "sources": source_status,
        "clusters": clusters,
        "errors": errors,
    }
    return items, meta


def run_creator_radar_report(
    *,
    days: int = 14,
    limit: int = 15,
    include_benchmarks: bool = False,
    save: bool = False,
    store: EditorialMemoryStore | None = None,
) -> dict[str, Any]:
    """Run creator radar, score against editorial memory (3-layer dedup), and optionally save."""
    db = store or EditorialMemoryStore()
    dedup = SemanticDeduplicator(db)
    raw_items, meta = fetch_creator_radar_items(
        days=days,
        max_per_source=max(4, min(limit, 8)),
        include_format_benchmarks=include_benchmarks,
    )

    evaluated: list[dict[str, Any]] = []
    saved_ids: list[int] = []
    for item in raw_items:
        dup = dedup.check_candidate(
            title=item["title"],
            summary=item["summary"],
            entities=item.get("entities", []),
            keywords=item.get("keywords", []),
        )
        novelty_score = float(dup["novelty_score"])
        editorial_score = round((0.55 * float(item.get("raw_score", 55.0))) + (45.0 * novelty_score), 2)
        enriched = {
            **item,
            "dedup": dup,
            "novelty_score": novelty_score,
            "editorial_score": editorial_score,
        }
        evaluated.append(enriched)

    evaluated.sort(key=lambda x: (0 if not x["dedup"]["blocked"] else 1, -x["editorial_score"]))
    selected = evaluated[:limit]

    if save:
        for cand in selected:
            if cand["dedup"]["blocked"]:
                continue
            facts = [
                {
                    "claim": cand["title"],
                    "metrics": cand.get("metrics", {}),
                    "source_name": cand["metrics"].get("creator_name", "creator_radar"),
                    "source_url": cand["source_url"],
                }
            ]
            stored = db.upsert_item(
                slug=cand["slug"],
                title=cand["title"],
                summary=cand["summary"],
                program=cand["program"],
                category=cand["category"],
                primary_source="creator_radar",
                source_url=cand["source_url"],
                entities=cand.get("entities", []),
                keywords=cand.get("keywords", []),
                facts=facts,
                novelty_score=cand["novelty_score"],
                initial_state="pesquisado",
                actor="creator_radar",
                reason=f"Creator radar trigger ({cand['metrics'].get('creator_id', '')})",
            )
            cand["db_id"] = stored["id"]
            saved_ids.append(stored["id"])

    return {
        "days": days,
        "source_health": meta["sources"],
        "clusters": meta["clusters"],
        "errors": meta["errors"],
        "total_fetched": len(raw_items),
        "saved_ids": saved_ids,
        "items": selected,
    }
