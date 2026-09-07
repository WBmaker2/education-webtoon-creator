import re
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[2]
PREVIEW = ROOT / "projects" / "grade5-solar-system" / "storyboard-preview.html"
STORYBOARD = ROOT / "projects" / "grade5-solar-system" / "storyboard.md"


@unittest.skipUnless(PREVIEW.is_file() and STORYBOARD.is_file(), "optional project integration fixture is not tracked")
class StoryboardPreviewTest(unittest.TestCase):
    def setUp(self):
        self.html = PREVIEW.read_text(encoding="utf-8")
        self.storyboard = STORYBOARD.read_text(encoding="utf-8")

    def test_storyboard_has_22_cuts_split_5_6_6_5(self):
        self.assertEqual(len(re.findall(r"^### 컷 \d+", self.storyboard, re.MULTILINE)), 22)
        self.assertIn("총 22컷: 1쪽 5컷 / 2쪽 6컷 / 3쪽 6컷 / 4쪽 5컷", self.storyboard)
        self.assertEqual(len(re.findall(r"\[\d+,\d+,'", self.html)), 22)
        self.assertIn("[['1쪽 · 안내판 오류 미션',0,5]", self.html)
        self.assertIn("['4쪽 · 축척·공전·수정·확인',17,22]", self.html)

    def test_approval_button_starts_disabled_and_has_three_gates(self):
        self.assertIn('id="copyApproval" class="primary" disabled', self.html)
        self.assertEqual(self.html.count('class="check"'), 3)
        self.assertIn("button.disabled = !complete", self.html)
        self.assertIn("세 항목을 확인하면 승인 문구를 복사할 수 있습니다", self.html)

    def test_copy_fallback_and_final_approval_text_are_present(self):
        approval = "스토리보드를 승인합니다. 구조 B · 탐사형, 화풍 B · 차분한 교과서형, 4쪽·총 22컷입니다. 이 승인으로 최종 이미지 생성을 진행해 주세요."
        self.assertIn(approval, self.html)
        self.assertIn("navigator.clipboard.writeText", self.html)
        self.assertIn("document.execCommand('copy')", self.html)
        self.assertIn("직접 선택해 복사해 주세요", self.html)
        self.assertIn("gi-pulse", self.html)

    def test_page_is_review_only_and_records_no_approval_state(self):
        self.assertIn("승인 상태를 자동 저장하지 않습니다", self.html)
        self.assertIn("최종 그림을", self.html)
        self.assertIn("contact-sheet.png", self.html)
        self.assertNotIn("localStorage", self.html)


if __name__ == "__main__":
    unittest.main()
