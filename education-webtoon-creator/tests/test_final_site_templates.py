import json
import re
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[2]
SKILL_ROOT = ROOT / "education-webtoon-creator"
REFERENCE = SKILL_ROOT / "references" / "final-site-templates.md"
SCHEMA = SKILL_ROOT / "references" / "selection-manifest-schema.md"
STATE = SKILL_ROOT / "assets" / "selection-preview" / "state.js"
APP = SKILL_ROOT / "assets" / "selection-preview" / "app.js"
SKILL = SKILL_ROOT / "SKILL.md"
AGENT_METADATA = SKILL_ROOT / "agents" / "openai.yaml"


MAPPING = {
    "vertical-webtoon": "scroll-viewer",
    "page-comic": "page-viewer",
    "concept-picturebook": "page-viewer",
    "learning-cards": "card-viewer",
    "short-sequence": "card-viewer",
    "cinematic-board": "storyboard-viewer",
    "clean-reedit": "package-viewer",
    "localization": "package-viewer",
    "multi-package": "package-viewer",
}


class FinalSiteTemplateContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = REFERENCE.read_text(encoding="utf-8")
        cls.schema = SCHEMA.read_text(encoding="utf-8")

    def test_all_nine_formats_have_exact_viewer_mapping(self):
        for selected_format, viewer in MAPPING.items():
            self.assertIn(f"| `{selected_format}` | `{viewer}` |", self.reference)
        self.assertIn("사용자 선택 항목이 아니다", self.reference)
        self.assertIn("정확히 하나", self.reference)

    def test_common_shell_and_viewer_ux_are_required(self):
        for phrase in (
            "제목, 학년, 교과, 단원, 학습목표",
            "사실 검증 상태",
            "연락시트",
            "자료별 다운로드와 전체 ZIP",
            "업데이트 내역",
            "결과물 전용 뷰어 슬롯",
            "긴 세로 스크롤",
            "페이지 넘김",
            "카드 스와이프",
            "16:9 프레임",
            "형식별 탭",
        ):
            self.assertIn(phrase, self.reference)

    def test_derived_reset_and_presentation_rules_are_documented(self):
        for phrase in (
            "siteTemplate`, `sitePresentation`, `siteApproval",
            "사용자가 `siteTemplate`을 직접 입력",
            "초안이 필요하지 않으면 `sitePresentation: null`",
            "화풍은 사이트 뷰어 구조가 아닌 별도 디자인 토큰",
            "결과물 또는 규격 변경 이벤트",
        ):
            self.assertIn(phrase, self.reference + self.schema)

    def test_style_tokens_are_separate_from_viewer_structure(self):
        for token in ("color", "font", "background", "border", "texture", "accent"):
            self.assertIn(f"`{token}`", self.reference)
        self.assertIn("콘텐츠 구조·뷰어 매핑·다운로드 목록을 바꾸지 않는다", self.reference)
        self.assertIn("화풍·화풍 설명·화풍 초안·화풍 후보·화풍 승인 변경", self.schema)

    def test_mobile_accessibility_download_and_pages_checks_are_required(self):
        for phrase in (
            "좁은 모바일 폭",
            "가로 스크롤",
            "키보드로 주요 이동·승인·다운로드",
            "대체 텍스트",
            "개별 다운로드와 전체 ZIP",
            "Pages URL",
            "브라우저 콘솔 오류",
        ):
            self.assertIn(phrase, self.reference)

    def test_manifest_has_safe_site_fields_and_keeps_version(self):
        for field in ('"siteTemplate": null', '"sitePresentation": null', '"siteApproval": false'):
            self.assertIn(field, self.schema)
        self.assertIn('스키마 버전은 `1.0`을 유지합니다', self.schema)
        self.assertIn("입력의 `siteTemplate`은 신뢰하지 않고", self.schema)
        self.assertIn("항상 `false`", self.schema)

    def test_runtime_derives_viewer_and_resets_site_approval(self):
        script = f"""
const s = require({json.dumps(str(STATE))});
const approved = s.normalize({{
  selectedFormat: 'vertical-webtoon', selectedSpec: 'vertical-webtoon-2',
  formatApproval: true, siteTemplate: 'package-viewer',
  sitePresentation: 'long-scroll', siteApproval: true
}});
const reset = s.resetForFormat(approved, 'page-comic');
console.log(JSON.stringify({{approved, reset}}));
"""
        result = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)
        self.assertEqual(data["approved"]["siteTemplate"], "scroll-viewer")
        self.assertEqual(data["approved"]["sitePresentation"], "long-scroll")
        self.assertTrue(data["approved"]["siteApproval"])
        self.assertIsNone(data["reset"]["siteTemplate"])
        self.assertIsNone(data["reset"]["sitePresentation"])
        self.assertFalse(data["reset"]["siteApproval"])

    def test_runtime_exposes_one_mapping_and_site_gate(self):
        script = f"""
const s = require({json.dumps(str(STATE))});
const x = s.normalize({{selectedFormat: 'cinematic-board', selectedSpec: 'cinematic-board-1', formatApproval: true, sitePresentation: 'frame-grid', siteApproval: true}});
console.log(JSON.stringify({{mapping: s.viewerByFormat, x, gate: s.gates(x)}}));
"""
        result = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)
        self.assertEqual(data["mapping"], MAPPING)
        self.assertEqual(data["x"]["siteTemplate"], "storyboard-viewer")
        self.assertTrue(data["gate"]["siteReady"])

    def test_style_events_use_shared_site_approval_invalidation(self):
        app = APP.read_text(encoding="utf-8")
        self.assertIn("const clearSiteApproval = () =>", app)
        self.assertGreaterEqual(app.count("clearSiteApproval();"), 7)
        self.assertIn("resetSiteApproval: state", STATE.read_text(encoding="utf-8"))
        for phrase in (
            "화풍·화풍 설명·화풍 초안·화풍 후보·화풍 승인",
            "`siteTemplate`과 `sitePresentation`은 유지",
            "`siteApproval`을 초기화",
        ):
            self.assertIn(phrase, self.reference + self.schema)

    def test_style_approval_checkboxes_lock_until_selection_and_usage_approval(self):
        app = APP.read_text(encoding="utf-8")
        self.assertIn("const styleSelectionReady = Boolean(state.selectedStyle && state.styleDraft.level", app)
        self.assertIn("const styleUsageDisabled = !styleSelectionReady", app)
        self.assertIn("!state.styleUsageApproval", app)
        self.assertIn("${styleUsageDisabled ? 'disabled' : ''}", app)
        self.assertIn("${styleApprovalDisabled ? 'disabled' : ''}", app)

    def test_skill_metadata_describes_full_workflow(self):
        frontmatter = SKILL.read_text(encoding="utf-8").split("---", 2)[1]
        metadata = AGENT_METADATA.read_text(encoding="utf-8")
        for phrase in ("결과물 형식", "화풍", "하이브리드 최종 사이트", "교육자료 패키지", "별도 릴리스 승인", "GitHub Pages"):
            self.assertIn(phrase, frontmatter)
        for phrase in ("결과물·화풍 선택", "교육자료 패키징", "승인형 GitHub Pages", "hybrid final site", "separate release approval", "GitHub Pages"):
            self.assertIn(phrase, metadata)
        self.assertRegex(metadata, r"allow_implicit_invocation:\s*true")


if __name__ == "__main__":
    unittest.main()
