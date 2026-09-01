import json
import re
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from build_selection_preview import build


class SelectionPreviewTest(unittest.TestCase):
    def test_spec_options_are_independent_vertical_rows(self):
        css = (Path(__file__).parents[1] / "assets" / "selection-preview" / "styles.css").read_text(encoding="utf-8")
        self.assertRegex(css, r"#specOptions\{[^}]*display:grid")
        self.assertRegex(css, r"#specOptions\{[^}]*grid-template-columns:1fr")
        self.assertRegex(css, r"\.spec-option\{[^}]*display:flex")
        self.assertRegex(css, r"\.spec-option\{[^}]*width:100%")

    def test_standalone_html_embeds_manifest_and_assets(self):
        manifest = {"selectedFormat": None, "visualDraft": {"level": None}, "candidates": []}
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "manifest.json"
            target = Path(folder) / "preview.html"
            source.write_text(json.dumps(manifest), encoding="utf-8")
            build(source, target)
            html = target.read_text(encoding="utf-8")
        self.assertIn("window.SELECTION_MANIFEST", html)
        self.assertIn("vertical-webtoon", html)
        self.assertIn("승인 문구 복사", html)
        self.assertIn("formatApproval", html)
        self.assertIn("usageApproval", html)
        self.assertIn("customCount", html)
        self.assertIn("제작 시 필수, 자동 선택 안 함", html)
        self.assertIn("requiredSupplements", html)
        self.assertIn("styleUsageApproval", html)
        self.assertIn("styleApproval", html)
        self.assertIn("selectedSpec", html)
        self.assertIn("styleCandidates", html)
        self.assertIn("styleUsageApproval", html)
        self.assertIn("specOptions", html)
        self.assertEqual(html.count("data:image/png;base64,"), 1)
        self.assertIn("window.STYLE_ATLAS_SRC", html)
        self.assertNotIn("--style-atlas:url", html)
        self.assertIn("style-sample-image ${style.id}", html)
        self.assertIn("width:400%;height:200%", html)
        self.assertIn(".style-sample-image.clean-webtoon{left:0;top:0}", html)
        self.assertIn(".style-sample-image.custom-style{left:-300%;top:-100%}", html)
        self.assertNotIn("http://", html)
        self.assertNotIn("https://", html)

    def test_style_atlas_is_kept_inside_skill_assets(self):
        atlas = Path(__file__).parents[1] / "assets" / "selection-preview" / "style-atlas-v1.png"
        self.assertTrue(atlas.is_file())
        self.assertGreater(atlas.stat().st_size, 1000)

    def test_initial_manifest_has_no_selection(self):
        data = json.loads((Path(__file__).parents[2] / "samples" / "selection-manifest.json").read_text())
        self.assertIsNone(data["selectedFormat"])
        self.assertIsNone(data["visualDraft"]["level"])
        self.assertFalse(data["formatApproval"])
        self.assertFalse(data["usageApproval"])

    def test_builder_keeps_candidate_manifest_data(self):
        manifest = {"selectedFormat": "page-comic", "spec": "2쪽", "visualDraft": {"level": "visual-2"}, "candidates": [{"id": "a", "label": "후보 A"}]}
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "manifest.json"
            target = Path(folder) / "preview.html"
            source.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
            build(source, target)
            html = target.read_text(encoding="utf-8")
        self.assertIn('"selectedFormat": "page-comic"', html)
        self.assertIn('"candidates": [{"id": "a"', html)

    def test_builder_embeds_split_approval_copy_flow(self):
        manifest = {"selectedFormat": None, "visualDraft": {"level": None}, "candidates": []}
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "manifest.json"
            target = Path(folder) / "preview.html"
            source.write_text(json.dumps(manifest), encoding="utf-8")
            build(source, target)
            html = target.read_text(encoding="utf-8")
        self.assertIn("generationReady", html)
        self.assertIn("finalReady", html)
        self.assertIn("후보 생성 승인 문구 복사", html)
        self.assertIn("최종 승인 문구 복사", html)
        self.assertIn("구조 후보", html)
        self.assertIn("화풍 후보", html)
        self.assertIn("최종 승인이 아닙니다", html)
        self.assertIn("approvalStatus", html)
        self.assertIn("2026-09-01 승인 흐름 개선", html)

    def test_project_manifest_is_embedded_with_final_style_and_structure_candidate(self):
        project_root = Path(__file__).parents[2] / "projects" / "grade5-solar-system"
        manifest = json.loads((project_root / "selection-manifest.json").read_text(encoding="utf-8"))
        html = (project_root / "selection-preview.html").read_text(encoding="utf-8")
        match = re.search(r"window\.SELECTION_MANIFEST=(.*?);</script>", html, re.DOTALL)
        self.assertIsNotNone(match, "standalone preview must embed a JSON manifest")
        embedded = json.loads(match.group(1))
        self.assertEqual(embedded["selectedStyleCandidate"], "style-clean-textbook")
        self.assertTrue(embedded["styleApproval"])
        self.assertEqual(embedded["context"]["approvedStructureCandidate"]["id"], "structure-cinematic")
        self.assertEqual(embedded["storageKey"], manifest["storageKey"])
        self.assertEqual(embedded["title"], manifest["title"])

    def test_fact_check_maps_claims_to_dated_official_sources(self):
        path = Path(__file__).parents[2] / "projects" / "grade5-solar-system" / "fact-check.md"
        text = path.read_text(encoding="utf-8")
        expected_urls = [
            "https://science.nasa.gov/solar-system/solar-system-facts/",
            "https://science.nasa.gov/universe/glossary/",
            "https://science.nasa.gov/mission/cassini/faq/",
            "https://science.nasa.gov/learn/basics-of-space-flight/chapter1-2/",
            "https://science.nasa.gov/solar-system/planets/",
            "https://science.nasa.gov/solar-system/planet-sizes-and-locations-in-our-solar-system/",
            "https://science.nasa.gov/resource/solar-system-scales-artists-concept/",
        ]
        self.assertIn("| 주장 | 스토리보드 반영 | 직접 근거 범위 | 공식 출처 | 확인일 |", text)
        for url in expected_urls:
            self.assertIn(url, text)
        self.assertGreaterEqual(text.count("2026-09-01"), 10)
        self.assertIn("수업 설계상 추론", text)

    def test_teacher_guide_includes_student_worksheet_answers(self):
        path = Path(__file__).parents[2] / "projects" / "grade5-solar-system" / "teacher-guide.md"
        text = path.read_text(encoding="utf-8")
        self.assertIn("학생 활동지 정답/예시 답안", text)
        for phrase in ("수성", "금성", "해왕성", "암석형", "기체행성", "얼음거대행성", "4개", "태양빛", "공전 시간은 서로 다릅니다"):
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
