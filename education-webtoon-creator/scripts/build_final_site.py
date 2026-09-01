#!/usr/bin/env python3
"""Build a portable, dependency-free final learning site from a manifest."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
ASSET_ROOT = ROOT / "assets" / "final-site"
VIEWERS = {"vertical-webtoon":"scroll-viewer", "page-comic":"page-viewer", "concept-picturebook":"page-viewer", "learning-cards":"card-viewer", "short-sequence":"card-viewer", "cinematic-board":"storyboard-viewer", "clean-reedit":"package-viewer", "localization":"package-viewer", "multi-package":"package-viewer"}
LABELS = {"vertical-webtoon":"세로 스크롤 교육 웹툰", "page-comic":"페이지형 학습만화", "concept-picturebook":"교육용 그림책·개념 동화", "learning-cards":"학습 카드뉴스", "short-sequence":"9:16 쇼츠 이미지 시퀀스", "cinematic-board":"16:9 시네마틱 스토리보드", "clean-reedit":"클린 원고·재편집 패키지", "localization":"다국어·수준별 현지화판", "multi-package":"복합 패키지"}
FORBIDDEN_NAMES = {".env", ".git", ".cache", "cache", "node_modules", "logs", "log", "secrets", ".playwright", "playwright", "output"}
FORBIDDEN_WORD_RE = re.compile(r"(?:^|[._-])(key|token|secret|credential|password)(?:[._-]|$)", re.I)
REMOTE_RE = re.compile(r"^(?:https?:|//|data:|javascript:)", re.I)
CSS_COLOR_RE = re.compile(r"^(?:#[0-9a-f]{3,8}|(?:rgb|rgba|hsl|hsla)\([^()]{1,80}\)|[a-z]{1,30})$", re.I)
CSS_TOKEN_MAP = {"font": {"system":"ui-rounded,system-ui,sans-serif", "serif":"Georgia,serif", "mono":"ui-monospace,monospace"}, "texture": {"none":"none", "paper":"linear-gradient(135deg,#ffffff18 25%,transparent 25%) 0 0/8px 8px", "dots":"radial-gradient(#17243c14 1px,transparent 1px) 0 0/10px 10px"}}


class ManifestError(ValueError):
    pass


def forbidden_part(part: str) -> bool:
    """Reject mutable, private, generated, and secret-like path components."""
    lower = part.lower()
    if lower in FORBIDDEN_NAMES or lower.startswith(".env") or lower.startswith(".git") or lower.startswith(".playwright-"):
        return True
    if lower.endswith((".log", ".key", ".pem", ".crt", ".cer", ".p12", ".pfx")):
        return True
    return bool(FORBIDDEN_WORD_RE.search(lower))


def safe_path(raw: str, base: Path) -> Path:
    if not isinstance(raw, str) or not raw.strip() or REMOTE_RE.match(raw.strip()):
        raise ManifestError(f"원격·빈 경로는 허용하지 않습니다: {raw!r}")
    candidate = PurePosixPath(raw.replace("\\", "/"))
    if candidate.is_absolute() or ".." in candidate.parts or any(forbidden_part(part) for part in candidate.parts):
        raise ManifestError(f"안전하지 않은 경로입니다: {raw}")
    source = (base / Path(*candidate.parts)).resolve()
    if base.resolve() not in source.parents or not source.is_file():
        raise ManifestError(f"공개 파일을 찾을 수 없습니다: {raw}")
    return source


def sanitize_style_tokens(tokens) -> dict:
    if not isinstance(tokens, dict):
        return {}
    safe = {}
    for name in ("color", "muted", "background", "border", "accent"):
        value = tokens.get(name)
        if value is not None:
            if not isinstance(value, str) or not CSS_COLOR_RE.fullmatch(value.strip()) or any(x in value.lower() for x in ("url(", "@import", "javascript", ";")):
                raise ManifestError(f"안전하지 않은 CSS 색상입니다: {name}")
            safe[name] = value.strip()
    for name, choices in CSS_TOKEN_MAP.items():
        value = tokens.get(name)
        if value is not None:
            if value not in choices:
                raise ManifestError(f"허용되지 않은 {name} 토큰입니다: {value}")
            safe[name] = choices[value]
    return safe


def walk_references(value, key=""):
    if isinstance(value, dict):
        for name, child in value.items():
            yield from walk_references(child, name.lower())
    elif isinstance(value, list):
        for child in value:
            yield from walk_references(child, key)
    elif isinstance(value, str):
        if REMOTE_RE.match(value.strip()) and key in {"path", "image", "url", "src", "script", "source", "zippath"}:
            raise ManifestError(f"원격 리소스는 허용하지 않습니다: {value}")
        if key in {"path", "image", "zippath"} and value:
            yield value


def rewrite_paths(value, paths):
    if isinstance(value, dict):
        return {key: rewrite_paths(child, paths) for key, child in value.items()}
    if isinstance(value, list):
        return [rewrite_paths(child, paths) for child in value]
    return paths.get(value, value) if isinstance(value, str) else value


def copy_referenced_files(manifest, base: Path, output: Path) -> dict[str, str]:
    mapping = {}
    for raw in dict.fromkeys(walk_references(manifest)):
        source = safe_path(raw, base)
        name = f"{hashlib.sha1(raw.encode('utf-8')).hexdigest()[:8]}-{source.name}"
        shutil.copy2(source, output / "assets" / name)
        mapping[raw] = f"assets/{name}"
    return mapping


def json_script(value) -> str:
    encoded = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return encoded.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def validate(manifest: dict, release: bool) -> str:
    if not isinstance(manifest, dict):
        raise ManifestError("manifest는 JSON 객체여야 합니다")
    viewer = VIEWERS.get(manifest.get("selectedFormat"))
    if not viewer:
        raise ManifestError("selectedFormat이 9개 지원 형식 중 하나가 아닙니다")
    if not manifest.get("spec") and not manifest.get("selectedSpec"):
        raise ManifestError("규격(spec 또는 selectedSpec)이 필요합니다")
    sanitize_style_tokens(manifest.get("styleTokens"))
    if release:
        required = [field for field in ("formatApproval", "usageApproval", "styleApproval", "siteApproval") if manifest.get(field) is not True]
        if manifest.get("teacherApproval") is not True and manifest.get("finalApproval") is not True:
            required.append("teacherApproval")
        content_keys = {"scroll-viewer": ("scenes", "panels", "items"), "page-viewer": ("pages", "scenes", "items"), "card-viewer": ("cards", "items", "scenes"), "storyboard-viewer": ("frames", "scenes", "items"), "package-viewer": ("packages", "groups")}[viewer]
        if not any(isinstance(manifest.get(key), list) and manifest.get(key) for key in content_keys):
            required.append("viewer content")
        downloads = manifest.get("downloads")
        if not isinstance(downloads, list) or not any(isinstance(item, dict) and item.get("path") for item in downloads):
            required.append("downloads")
        if not isinstance(manifest.get("zipPath"), str) or not manifest.get("zipPath"):
            required.append("zipPath")
        if required:
            raise ManifestError("릴리스 승인 게이트가 충족되지 않았습니다: " + ", ".join(required))
    return viewer


def _write_site(manifest_path: Path, output: Path, release: bool) -> None:
    base = manifest_path.resolve().parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    viewer = validate(manifest, release)
    output.mkdir(parents=True, exist_ok=True)
    (output / "assets").mkdir(exist_ok=True)
    shutil.copy2(ASSET_ROOT / "common.css", output / "assets" / "common.css")
    shutil.copy2(ASSET_ROOT / "runtime.js", output / "assets" / "runtime.js")
    shutil.copy2(ASSET_ROOT / "viewers" / f"{viewer}.js", output / "assets" / "viewer.js")
    copied = copy_referenced_files(manifest, base, output)
    data = copy.deepcopy(manifest); data["siteTemplate"] = viewer; data["formatLabel"] = LABELS[manifest["selectedFormat"]]; data["styleTokens"] = sanitize_style_tokens(manifest.get("styleTokens")); data = rewrite_paths(data, copied)
    (output / "assets" / "site-data.js").write_text(f"window.SITE_DATA = {json_script(data)};", encoding="utf-8")
    (output / "index.html").write_text((ASSET_ROOT / "shell.html").read_text(encoding="utf-8"), encoding="utf-8")


def build(manifest_path: Path, output_dir: Path, release: bool = False) -> Path:
    """Build in a sibling temp directory, then replace only our marked output."""
    output_dir = output_dir.resolve()
    marker = output_dir / ".education-webtoon-site"
    if output_dir.exists() and not output_dir.is_dir():
        raise ManifestError(f"출력 경로가 폴더가 아닙니다: {output_dir}")
    if output_dir.exists() and any(output_dir.iterdir()) and not marker.is_file():
        raise ManifestError(f"생성기 marker가 없는 비어 있지 않은 출력 폴더는 교체하지 않습니다: {output_dir}")
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix=f".{output_dir.name}-build-", dir=output_dir.parent))
    try:
        _write_site(manifest_path, temp, release)
        (temp / ".education-webtoon-site").write_text("education-webtoon-creator\n", encoding="utf-8")
        backup = None
        if output_dir.exists():
            backup = Path(tempfile.mkdtemp(prefix=f".{output_dir.name}-backup-", dir=output_dir.parent))
            backup.rmdir()
            output_dir.rename(backup)
        try:
            temp.rename(output_dir)
        except Exception:
            if backup is not None and not output_dir.exists():
                backup.rename(output_dir)
            raise
        if backup is not None:
            shutil.rmtree(backup)
    except Exception:
        shutil.rmtree(temp, ignore_errors=True)
        raise
    return output_dir / "index.html"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("manifest", type=Path); parser.add_argument("output", type=Path); parser.add_argument("--release", action="store_true")
    args = parser.parse_args()
    try: built = build(args.manifest, args.output, args.release)
    except (OSError, json.JSONDecodeError, ManifestError) as error: raise SystemExit(f"build_final_site: {error}") from error
    print(f"built {built}")


if __name__ == "__main__": main()
