import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]


class CatalogAndPipelineContractTest(unittest.TestCase):
    def test_runtime_styles_match_single_catalog(self):
        catalog = json.loads((ROOT / "data" / "style-catalog.json").read_text(encoding="utf-8"))
        state = (ROOT / "assets" / "selection-preview" / "state.js").read_text(encoding="utf-8")
        block = state[state.index("const fallbackStyleCatalog"):state.index("const defaults")]
        ids = re.findall(r"\['([^']+)',\s*'[^']+'", block, re.S)
        self.assertEqual(ids, [item["id"] for item in catalog])
        reference = (ROOT / "references" / "style-catalog.md").read_text(encoding="utf-8")
        for item in catalog:
            self.assertIn(f"| {item['id']} | {item['label']} |", reference)

    def test_pipeline_links_each_stage_to_artifact_and_gate(self):
        text = (ROOT / "references" / "production-pipeline.md").read_text(encoding="utf-8")
        for phrase in ("학습 설계", "사실 근거", "스토리보드", "캐릭터·화풍 기준", "대사 없는 원화", "텍스트 합성", "교육·시각·기술 검수", "재생성", "learning-brief.md", "fact-check.md", "storyboard.md", "production-brief.md", "review-report.md", "승인 게이트"):
            self.assertIn(phrase, text)

    def test_minimal_fixture_is_self_contained(self):
        fixture = ROOT / "tests" / "fixtures"
        manifest = json.loads((fixture / "selection-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["selectedStyle"], "clean-webtoon")
        self.assertTrue((fixture / "fact-check.md").is_file())
        self.assertTrue((fixture / "teacher-guide.md").is_file())


if __name__ == "__main__":
    unittest.main()
