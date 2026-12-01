"""Multi-platform social publishing helper (Instagram Reels, TikTok, X) via BrowserOS neo."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib import error, parse, request

REPO_ROOT = Path(r"D:\Utilitarios\avatar-journal")
CONFIG_PATH = REPO_ROOT / "data" / "social_accounts.json"
HISTORY_PATH = REPO_ROOT / "data" / "published_history.json"
ENV_PATH = REPO_ROOT / ".env"
FFPROBE = r"D:\Utilitarios\ffmpeg\bin\ffprobe.exe"
FFMPEG = r"D:\Utilitarios\ffmpeg\bin\ffmpeg.exe"


def _load_dotenv() -> None:
    if not ENV_PATH.is_file():
        return
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def load_config() -> dict[str, Any]:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def save_config(cfg: dict[str, Any]) -> None:
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def probe_video(video_path: Path) -> dict[str, Any]:
    cmd = [
        FFPROBE, "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,duration",
        "-of", "json", str(video_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    stream = (data.get("streams") or [{}])[0]
    dur = float(stream.get("duration") or 0.0)
    size_mb = round(video_path.stat().st_size / (1024 * 1024), 2)
    return {
        "path": str(video_path),
        "width": int(stream.get("width") or 0),
        "height": int(stream.get("height") or 0),
        "duration_s": round(dur, 3),
        "size_mb": size_mb,
    }


def make_x_trimmed_copy(video_path: Path, max_dur_s: float = 139.5) -> Path:
    out_path = video_path.with_name(f"{video_path.stem}_x140s{video_path.suffix}")
    subprocess.run(
        [
            FFMPEG, "-y", "-v", "error", "-i", str(video_path),
            "-t", f"{max_dur_s:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            str(out_path),
        ],
        check=True,
    )
    return out_path


def build_platform_caption(
    platform: str,
    title: str,
    description: str,
    hashtags: list[str],
    youtube_url: str = "",
    max_chars: int = 2200,
) -> str:
    tags_str = " ".join(f"#{t.lstrip('#').replace(' ', '')}" for t in hashtags if t.strip())
    if platform == "x":
        base = title.strip()
        if youtube_url:
            base = f"{base}\n\n{youtube_url}"
        if tags_str and len(base) + len(tags_str) + 2 <= max_chars:
            return f"{base}\n\n{tags_str}"[:max_chars]
        return base[:max_chars]

    parts = [title.strip()]
    if description.strip():
        parts.append(description.strip())
    if youtube_url and youtube_url not in description:
        parts.append(f"Assista completo no YouTube: {youtube_url}")
    if tags_str:
        parts.append(tags_str)
    full = "\n\n".join(parts)
    if len(full) > max_chars:
        full = full[: max_chars - 3].rstrip() + "..."
    return full


def cmd_status(_args: argparse.Namespace) -> int:
    cfg = load_config()
    print(json.dumps(cfg, indent=2, ensure_ascii=False))
    return 0


def cmd_prepare(args: argparse.Namespace) -> int:
    video_path = Path(args.video)
    if not video_path.is_file():
        print(f"[ERROR] Video not found: {video_path}", file=sys.stderr)
        return 1

    cfg = load_config()
    meta = probe_video(video_path)
    hashtags = [t.strip() for t in args.tags.split(",") if t.strip()]
    desc = Path(args.description_file).read_text(encoding="utf-8") if args.description_file else args.description

    bundle: dict[str, Any] = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source_video": meta,
        "title": args.title,
        "youtube_url": args.youtube_url,
        "require_review_before_post": cfg.get("require_review_before_post", True),
        "platforms": {},
    }

    for key, pcfg in cfg.get("platforms", {}).items():
        if not pcfg.get("enabled", True):
            continue
        vid_for_platform = video_path
        dur = meta["duration_s"]
        warnings: list[str] = []

        if dur > float(pcfg["max_duration_s"]):
            if key == "x" and args.auto_trim_x:
                vid_for_platform = make_x_trimmed_copy(video_path, max_dur_s=139.5)
                dur = probe_video(vid_for_platform)["duration_s"]
                warnings.append(f"Auto-trimmed for X free limit (<=140s) -> {vid_for_platform.name} ({dur}s)")
            else:
                warnings.append(f"Duration {dur}s exceeds {key} limit {pcfg['max_duration_s']}s")

        if meta["size_mb"] > float(pcfg["max_size_mb"]):
            warnings.append(f"Size {meta['size_mb']}MB exceeds {key} limit {pcfg['max_size_mb']}MB")

        caption = build_platform_caption(
            platform=key,
            title=args.title,
            description=desc,
            hashtags=hashtags,
            youtube_url=args.youtube_url,
            max_chars=int(pcfg["max_caption_chars"]),
        )
        bundle["platforms"][key] = {
            "name": pcfg["name"],
            "studio_url": pcfg["studio_url"],
            "video_path": str(vid_for_platform),
            "duration_s": dur,
            "caption": caption,
            "caption_chars": len(caption),
            "account_verified": pcfg.get("account_verified", False),
            "warnings": warnings,
        }

    out_json = Path(args.out) if args.out else video_path.with_name("social_bundle.json")
    out_json.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] Social bundle written -> {out_json}")
    print(json.dumps(bundle, indent=2, ensure_ascii=False))
    return 0


def cmd_publish_ig(args: argparse.Namespace) -> int:
    """Publish an Instagram Reel via official Meta Graph API (local resumable upload or HTTPS video_url)."""
    _load_dotenv()
    ig_user_id = os.environ.get("IG_USER_ID", "").strip()
    token = os.environ.get("META_ACCESS_TOKEN", "").strip()
    if not ig_user_id or not token:
        print(
            "[ERROR] Defina IG_USER_ID e META_ACCESS_TOKEN no .env (conta Creator/Business + Pagina FB).",
            file=sys.stderr,
        )
        return 1

    caption = args.caption
    if args.bundle:
        bundle = json.loads(Path(args.bundle).read_text(encoding="utf-8"))
        caption = (bundle.get("platforms", {}).get("instagram", {}).get("caption")) or caption

    base = f"https://graph.facebook.com/v21.0/{ig_user_id}"
    local_video = Path(args.video) if args.video else None
    video_url = args.video_url
    if local_video:
        if not local_video.is_file():
            print(f"[ERROR] Video not found: {local_video}", file=sys.stderr)
            return 1
        ig_ready = local_video.with_name(f"{local_video.stem}_ig_reel.mp4")
        print(f"[IG] Normalizing MP4 for Meta Reels (CFR 30fps, GOP 60, faststart) -> {ig_ready.name}...")
        subprocess.run(
            [
                FFMPEG, "-y", "-v", "error", "-i", str(local_video),
                "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.0",
                "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-keyint_min", "60", "-crf", "21",
                "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                "-movflags", "+faststart", "-shortest", str(ig_ready),
            ],
            check=True,
        )
        import requests
        print(f"[IG] Staging temporary 1h HTTPS URL for Meta ingestion ({ig_ready.stat().st_size} bytes)...")
        with ig_ready.open("rb") as vf:
            up = requests.post(
                "https://litterbox.catbox.moe/resources/internals/api.php",
                data={"reqtype": "fileupload", "time": "1h"},
                files={"fileToUpload": (ig_ready.name, vf, "video/mp4")},
                timeout=180,
            )
        video_url = up.text.strip()
        if up.status_code != 200 or not video_url.startswith("https://"):
            print(f"[IG_ERROR] Temporary HTTPS staging failed: {up.status_code} {video_url}", file=sys.stderr)
            return 2
        print(f"[IG] Staged URL: {video_url}")
    elif not video_url:
        print("[ERROR] Informe --video <arquivo.mp4> ou --video-url <https>.", file=sys.stderr)
        return 1

    payload: dict[str, str] = {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption[:2200],
        "share_to_feed": "true",
        "access_token": token,
    }

    params = parse.urlencode(payload).encode("utf-8")
    try:
        req = request.Request(f"{base}/media", data=params, method="POST")
        with request.urlopen(req, timeout=30) as resp:
            creation = json.loads(resp.read().decode("utf-8"))
    except error.HTTPError as exc:
        print(f"[IG_ERROR] Container creation failed: {exc.read().decode('utf-8', 'replace')}", file=sys.stderr)
        return 2

    creation_id = creation.get("id")
    if not creation_id:
        print(f"[IG_ERROR] Missing creation id: {creation}", file=sys.stderr)
        return 2
    print(f"[IG] Container created: {creation_id}")

    print("[IG] Polling processing status...")
    for _ in range(48):
        time.sleep(5)
        q = parse.urlencode({"fields": "status_code,status", "access_token": token})
        with request.urlopen(f"https://graph.facebook.com/v21.0/{creation_id}?{q}", timeout=20) as resp:
            st_data = json.loads(resp.read().decode("utf-8"))
        st = st_data.get("status_code")
        if st == "FINISHED":
            break
        if st in {"ERROR", "EXPIRED"}:
            print(f"[IG_ERROR] Processing failed: {st_data}", file=sys.stderr)
            return 2

    pub_params = parse.urlencode({"creation_id": creation_id, "access_token": token}).encode("utf-8")
    req_pub = request.Request(f"{base}/media_publish", data=pub_params, method="POST")
    try:
        with request.urlopen(req_pub, timeout=30) as resp:
            published = json.loads(resp.read().decode("utf-8"))
    except error.HTTPError as exc:
        print(f"[IG_ERROR] Publish failed: {exc.read().decode('utf-8', 'replace')}", file=sys.stderr)
        return 2
    print(f"[OK] Instagram Reel published: {json.dumps(published, ensure_ascii=False)}")
    return 0


def cmd_record(args: argparse.Namespace) -> int:
    if not HISTORY_PATH.is_file():
        print(f"[ERROR] History not found: {HISTORY_PATH}", file=sys.stderr)
        return 1
    data = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
    videos = data.get("videos") or []
    found = False
    for v in videos:
        if v.get("video_id") == args.video_id:
            social = v.setdefault("social_posts", {})
            social[args.platform] = {
                "url": args.post_url,
                "posted_at": datetime.now(timezone.utc).isoformat(),
            }
            found = True
            break
    if not found:
        print(f"[WARN] video_id {args.video_id} not found in published_history.json")
        return 1
    HISTORY_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] Recorded {args.platform} post for {args.video_id}: {args.post_url}")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Prepare and track social posts for Instagram, TikTok, and X.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Show social_accounts.json config")

    p_prep = sub.add_parser("prepare", help="Validate video & generate social_bundle.json")
    p_prep.add_argument("--video", required=True)
    p_prep.add_argument("--title", required=True)
    p_prep.add_argument("--description", default="")
    p_prep.add_argument("--description-file", default="")
    p_prep.add_argument("--tags", default="IA,InteligenciaArtificial,Tech,Automacao")
    p_prep.add_argument("--youtube-url", default="")
    p_prep.add_argument("--auto-trim-x", action="store_true")
    p_prep.add_argument("--out", default="")

    p_ig = sub.add_parser("publish-ig", help="Publish Reel via official Meta Graph API")
    p_ig.add_argument("--video", default="", help="Local 9:16 MP4 path (resumable upload)")
    p_ig.add_argument("--video-url", default="", help="Public HTTPS URL of the 9:16 MP4")
    p_ig.add_argument("--caption", default="")
    p_ig.add_argument("--bundle", default="", help="Optional social_bundle.json to read IG caption from")

    p_rec = sub.add_parser("record", help="Record a published social post URL in published_history.json")
    p_rec.add_argument("--video-id", required=True)
    p_rec.add_argument("--platform", required=True, choices=["instagram", "tiktok", "x"])
    p_rec.add_argument("--post-url", required=True)

    args = ap.parse_args()
    if args.cmd == "status":
        return cmd_status(args)
    if args.cmd == "prepare":
        return cmd_prepare(args)
    if args.cmd == "publish-ig":
        return cmd_publish_ig(args)
    if args.cmd == "record":
        return cmd_record(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
