#!/usr/bin/env python3
"""Build one standalone selection-preview HTML from a JSON manifest."""
from __future__ import annotations
import base64
import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "assets" / "selection-preview"

def build(manifest_path: Path, output_path: Path) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    css = (ASSET / "styles.css").read_text(encoding="utf-8")
    js = (ASSET / "app.js").read_text(encoding="utf-8")
    state_js = (ASSET / "state.js").read_text(encoding="utf-8")
    style_catalog = json.loads((ROOT / "data" / "style-catalog.json").read_text(encoding="utf-8"))
    atlas = ASSET / "style-atlas-v1.png"
    atlas_data = base64.b64encode(atlas.read_bytes()).decode("ascii")
    atlas_src = json.dumps(f"data:image/png;base64,{atlas_data}")
    payload = json.dumps(manifest, ensure_ascii=False).replace("</", "<\\/")
    title = escape(str(manifest.get("title") or "교육 콘텐츠 선택 편집실"))
    introduction = escape(str(manifest.get("introduction") or "형식과 시각 초안을 직접 선택하고, 생성 전에 사용량을 확인합니다."))
    html = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title><style>__CSS__</style></head>
<body><main id="app"><header class="masthead"><div><p class="eyebrow">EDU CONTENT STUDIO · SELECTION</p><h1>__TITLE__</h1><p class="lede">__INTRODUCTION__</p></div><button id="updates" class="text-button">업데이트 내역</button></header>
<section class="status-strip" aria-live="polite"><span class="status-dot"></span><strong id="statusText">선택 대기</strong><span id="statusDetail">아직 결과물이나 시각 초안이 선택되지 않았습니다.</span></section>
<section class="workspace"><aside class="formats-panel"><div class="section-heading"><span class="step">01</span><div><h2>결과물 유형 비교</h2><p>추천은 참고용이며 자동 선택되지 않습니다.</p></div></div><div id="formatList" class="format-list"></div></aside>
<section class="canvas-panel"><div class="section-heading"><span class="step">02</span><div><h2>중앙 미리보기</h2><p id="canvasHint">유형을 선택하면 구조가 나타납니다.</p></div></div><div id="canvas" class="canvas empty" aria-live="polite"><div class="empty-mark">＋</div><p>아직 펼친 결과물이 없습니다</p></div><div id="candidateArea"></div></section>
<aside class="controls-panel"><div class="section-heading"><span class="step">03</span><div><h2>제작 조건</h2><p>선택 내용을 승인 전에 검토합니다.</p></div></div><label class="field">규격<input id="spec" placeholder="예: 12컷 · 1080px 폭" /></label><fieldset><legend>보조 결과물</legend><div id="supplements" class="checks"></div></fieldset><fieldset><legend>시각 초안 수준</legend><div id="visualLevels" class="visual-levels"></div><p id="usageNote" class="usage-note">시각 초안을 선택하지 않았습니다.</p></fieldset></aside></section>
<section class="site-section"><div class="section-heading"><span class="step">05</span><div><h2>최종 사이트 구성</h2><p>선택한 결과물과 화풍에 맞는 뷰어·읽기 방식을 정합니다.</p></div></div><div id="siteArea" class="site-locked">결과물·규격·화풍을 먼저 승인해 주세요.</div></section>
<section class="approval"><div class="section-heading"><span class="step">06</span><div><h2>승인 요약</h2><p>결과물, 사용량, 화풍, 최종 사이트 구성을 별도 기록합니다.</p></div></div><pre id="summary" class="summary">결과물 유형과 시각 초안을 선택하면 요약이 표시됩니다.</pre><div class="approval-gates"><label class="approval-check"><input type="checkbox" id="formatApproval"> 결과물 종류와 규격을 확인했으며, 이 구성만 승인합니다.</label><label class="approval-check"><input type="checkbox" id="usageApproval"> 시각 초안 수준과 예상 사용량 안내를 확인했으며, 이 사용량만 승인합니다.</label></div><div class="approval-actions"><button id="copyApproval" class="primary" disabled>승인 문구 복사</button><button id="exportManifest" class="secondary">JSON manifest 내보내기</button><label class="secondary file-button">불러오기<input id="importManifest" type="file" accept="application/json" hidden></label></div></section>
<footer><button id="reset" class="text-button">선택 초기화</button><span>브라우저에만 저장 · 백엔드 없음 · 음성 기능 없음</span></footer></main><dialog id="updateDialog"><h2>업데이트 내역</h2><p><b>2026-09-01 개발</b> — 무기본값 결과물 선택, 사용량 안내, CSS 구조 미리보기.</p><p><b>2026-09-01 개선</b> — 후보 비교·승인 문구·manifest 저장/불러오기를 추가했습니다.</p><button id="closeUpdates" class="secondary">닫기</button></dialog><script>window.SELECTION_MANIFEST=__MANIFEST__;</script><script>window.STYLE_ATLAS_SRC=__ATLAS_SRC__;</script><script>__JS__</script></body></html>"""
    html = html.replace('<label class="field">규격<input id="spec" placeholder="예: 12컷 · 1080px 폭" /></label>', '<div class="spec-picker"><h3>규격 선택</h3><p>결과물 유형을 고르면 형식에 맞는 규격만 표시됩니다.</p><div id="specOptions"></div><input id="spec" type="hidden"></div>')
    html = html.replace('2026-09-01 개선</b> — 후보 비교·승인 문구·manifest 저장/불러오기를 추가했습니다.', '2026-09-01 개선</b> — 후보 비교·승인 문구·manifest 저장/불러오기를 추가했습니다.<br><b>2026-09-01 화풍 확장</b> — 8개 화풍, 무드보드, 화풍 사용량·최종 승인 게이트를 추가했습니다.<br><b>2026-09-01 개선</b> — 규격 선택지를 항목별 독립 행으로 개선했습니다.<br><b>2026-09-01 모바일 개선</b> — 390px 화면에서 화풍 카드가 한 열로 읽히도록 줄바꿈과 터치 높이를 보강했습니다.<br><b>2026-09-01 화풍 예시 이미지</b> — 같은 장면의 8개 화풍 아틀라스를 선택 카드에 연결했습니다.')
    style_section = '<section class="style-section"><div class="section-heading"><span class="step">04</span><div><h2>화풍 선택</h2><p id="styleLock">결과물 종류 승인 후 잠금이 해제됩니다.</p></div></div><div id="styleArea" class="style-locked">먼저 결과물 종류와 규격을 승인해 주세요.</div></section>'
    html = html.replace('<section class="site-section">', style_section + '<section class="site-section">')
    html = html.replace('<div class="approval-actions">', '<p id="approvalStatus" class="usage-note">필수 선택과 승인 단계를 완료하면 문구를 복사할 수 있습니다.</p><div class="approval-actions">')
    html = html.replace('</p><button id="closeUpdates"', '<br><b>2026-09-01 승인 흐름 개선</b> — 후보 생성 승인과 최종 승인 문구를 분리하고 후보 선택 전 최종 승인을 잠갔습니다.<br><b>2026-09-07 사이트 구성 승인</b> — 결과물에서 파생된 뷰어와 읽기 방식을 선택하고 최종 승인을 기록하도록 보강했습니다.</p><button id="closeUpdates"')
    output_path.parent.mkdir(parents=True, exist_ok=True)
    catalog_payload = json.dumps(style_catalog, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace('<script>window.SELECTION_MANIFEST=__MANIFEST__;</script>', '<script>window.SELECTION_MANIFEST=__MANIFEST__;</script><script>window.STYLE_CATALOG=__STYLE_CATALOG__;</script>')
    output_path.write_text(html.replace("__CSS__", css).replace("__JS__", state_js + "\n" + js).replace("__MANIFEST__", payload).replace("__STYLE_CATALOG__", catalog_payload).replace("__ATLAS_SRC__", atlas_src).replace("__TITLE__", title).replace("__INTRODUCTION__", introduction), encoding="utf-8")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: build_selection_preview.py manifest.json output.html")
    build(Path(sys.argv[1]), Path(sys.argv[2]))
