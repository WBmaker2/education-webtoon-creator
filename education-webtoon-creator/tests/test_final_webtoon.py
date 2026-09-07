import re
import json
import subprocess
import unittest
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).parents[2]
PROJECT = ROOT / "projects" / "grade5-solar-system"


@unittest.skipUnless((PROJECT / "final-webtoon.html").is_file(), "optional project integration fixture is not tracked")
class FinalWebtoonTest(unittest.TestCase):
    def setUp(self):
        self.html = (PROJECT / "final-webtoon.html").read_text(encoding="utf-8")
        self.css = (PROJECT / "final-webtoon.css").read_text(encoding="utf-8")
        self.data = (PROJECT / "final-webtoon-data.js").read_text(encoding="utf-8")
        self.js = (PROJECT / "final-webtoon.js").read_text(encoding="utf-8")

    def test_four_raw_pages_are_present_and_referenced(self):
        for number in range(1, 5):
            image = PROJECT / "assets" / "final" / f"raw-page-{number}.png"
            final_image = PROJECT / "assets" / "final" / f"final-page-{number}.png"
            self.assertTrue(image.is_file())
            self.assertTrue(final_image.is_file())
            self.assertGreater(image.stat().st_size, 1000)
            self.assertGreater(final_image.stat().st_size, 1000)
            self.assertIn(f"assets/final/raw-page-{number}.png", self.data)
            self.assertIn(f"finalImage: 'assets/final/final-page-{number}.png'", self.data)
            self.assertIn(f'final-page-${{page.number}}', self.js)
        contact_sheet = PROJECT / "contact-sheet.png"
        self.assertTrue(contact_sheet.is_file())
        self.assertGreater(contact_sheet.stat().st_size, 1000)

    def test_storyboard_has_exact_22_cuts_in_5_6_6_5_order(self):
        cuts = [int(value) for value in re.findall(r"cut: (\d+)", self.data)]
        self.assertEqual(cuts, list(range(1, 23)))
        page_counts = [len(re.findall(r"cut: \d+", block)) for block in re.findall(r"panels: \[(.*?)\]\n    }", self.data, re.S)]
        self.assertEqual(page_counts, [5, 6, 6, 5])
        self.assertIn("5·6·6·5 = 총 22컷", self.html)

    def test_a4_mobile_and_review_controls_are_present(self):
        self.assertIn("aspect-ratio:210/297", self.css)
        self.assertIn("@media(max-width:720px)", self.css)
        self.assertIn("id=\"contact-sheet\"", self.html)
        self.assertIn("page.finalImage", self.js)
        self.assertIn("id=\"downloads\"", self.html)
        for number in range(1, 5):
            self.assertIn(f'href="assets/final/final-page-{number}.png" download="final-page-{number}.png"', self.html)
        self.assertIn('href="contact-sheet.png" download="contact-sheet.png"', self.html)
        self.assertIn("data-open-updates", self.html)
        self.assertIn("교사 최종 승인 완료", self.html)
        self.assertIn("최종 웹툰과 수업 자료가 승인되었습니다.", self.html)
        self.assertIn('<a class="primary gi-pulse" href="#downloads">수업 자료 내려받기</a>', self.html)
        self.assertIn("수정된 17컷을 포함한 최종 4쪽 연락시트입니다.", self.html)
        self.assertGreaterEqual(self.html.count("gi-pulse"), 2)

    def test_final_approval_status_and_synchronized_documents(self):
        learning = (PROJECT / "learning-brief.md").read_text(encoding="utf-8")
        facts = (PROJECT / "fact-check.md").read_text(encoding="utf-8")
        teacher = (PROJECT / "teacher-guide.md").read_text(encoding="utf-8")
        worksheet = (PROJECT / "student-worksheet.md").read_text(encoding="utf-8")
        approval = (PROJECT / "approvals" / "teacher-final-approval.md").read_text(encoding="utf-8")
        self.assertIn("상태: 최종 승인 완료", learning)
        self.assertIn("# 사실 검증서", facts)
        self.assertIn("상태: 최종 교사 승인 완료", facts)
        self.assertIn("태양은 별이며 스스로 빛을 낸다 | 컷 02", facts)
        self.assertIn("행성은 주로 태양빛을 반사해 보인다 | 컷 03, 17", facts)
        self.assertNotIn("초안", teacher.splitlines()[0] + worksheet.splitlines()[0])
        self.assertIn("컷 02~03", teacher)
        self.assertIn("승인. 작업 진행", approval)
        self.assertIn("교사 최종 승인 완료", self.html + self.js)

    def test_alt_text_first_page_matches_final_art(self):
        alt = json.loads((PROJECT / "alt-text.json").read_text(encoding="utf-8"))
        self.assertEqual(alt["status"], "final-approval-complete")
        self.assertIn("교사 최종 승인 완료", alt["note"])
        first_page = {item["cut"]: item["alt"] for item in alt["cuts"] if item["page"] == 1}
        self.assertIn("태양 모형을 가리키는 하늘", first_page[2])
        self.assertIn("바라보는 준서", first_page[2])
        self.assertIn("준서가 손전등으로 공 모형을 비추고", first_page[3])
        self.assertIn("하늘이 반사광을 관찰", first_page[3])
        self.assertIn("세 칸 미션 카드", first_page[4])
        self.assertIn("탐사 도구를 들고", first_page[5])

    def test_required_overlay_copy_and_accessibility_strings_are_present(self):
        for text in ("학습용 그림 · 행성 크기와 거리는 실제 비례가 아닙니다.", "태양빛", "공전 시간", "음성/TTS/VoiceOver 없음"):
            self.assertIn(text, self.data + self.html + self.js)
        self.assertIn('aria-label="최종 4쪽 웹툰"', self.html)

    def test_first_page_overlay_matches_the_generated_art_sequence(self):
        expected = [
            '하늘: “오늘은 행성 탐사 미션이야!”',
            '하늘: “태양은 행성이 아니라 스스로 빛을 내는 별이야.”',
            '준서: “행성은 스스로 빛나지 않고, 주로 태양빛을 반사해서 보여.”',
            '준서: “순서·특징·축척, 세 단서를 확인하자!”',
            '하늘: “단서를 모아 안내판을 고치자!”',
        ]
        first_page = self.data.split("number: 2,", 1)[0]
        positions = [first_page.index(text) for text in expected]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('class="page-warning"', self.js)
        self.assertEqual(self.js.count('class="page-warning"'), 1)
        self.assertIn('목성·천왕성·해왕성의 가느다란 고리는 관찰을 위해 강조한 표현이다.', self.data)

    def test_cut17_uses_corrected_art_and_explicit_light_path(self):
        panel = PROJECT / "assets" / "final" / "panel-17-corrected.png"
        self.assertTrue(panel.is_file())
        self.assertGreater(panel.stat().st_size, 1000)
        self.assertIn("artOverride: {image: 'assets/final/panel-17-corrected.png'", self.data)
        self.assertIn('태양빛은 우리 뒤에서 행성으로 가고, 반사된 빛이 다시 우리 눈에 들어와!', self.data)
        self.assertIn('빛의 길: 관찰자 뒤쪽의 태양 → 행성 → 지구의 관찰자', self.data)
        self.assertIn('panel-art', self.js)
        self.assertIn('ray-diagram', self.js)
        self.assertIn('marker-end="url(#incident-arrow)"', self.js)
        self.assertIn('marker-end="url(#reflected-arrow)"', self.js)
        self.assertIn('x1="46" y1="99" x2="50" y2="35"', self.js)
        self.assertIn('x1="50" y1="35" x2="43" y2="63"', self.js)
        self.assertIn('.panel-art', self.css)
        self.assertIn('.ray-diagram', self.css)

    def test_downloads_include_classroom_resources_and_zip(self):
        resources = ("learning-brief.md", "fact-check.md", "teacher-guide.md", "student-worksheet.md", "alt-text.json", "review-report.md")
        self.assertIn("이미지", self.html)
        self.assertIn("수업 자료", self.html)
        self.assertIn("전체 묶음", self.html)
        for resource in resources:
            self.assertIn(f'href="{resource}" download="{resource}"', self.html)
        self.assertIn('href="grade5-solar-system-classroom-pack.zip" download="grade5-solar-system-classroom-pack.zip"', self.html)
        self.assertIn("자료별 다운로드와 전체 묶음 ZIP 추가", self.html)
        self.assertIn("class=\"download-card gi-pulse\"", self.html)

    def test_classroom_zip_contains_explicit_file_set(self):
        archive = PROJECT / "grade5-solar-system-classroom-pack.zip"
        self.assertTrue(archive.is_file())
        expected = {
            "final-webtoon.html", "final-webtoon.css", "final-webtoon.js", "final-webtoon-data.js",
            "assets/final/raw-page-1.png", "assets/final/raw-page-2.png", "assets/final/raw-page-3.png", "assets/final/raw-page-4.png",
            "assets/final/panel-17-corrected.png",
            "assets/final/final-page-1.png", "assets/final/final-page-2.png", "assets/final/final-page-3.png", "assets/final/final-page-4.png",
            "contact-sheet.png", "learning-brief.md", "fact-check.md", "teacher-guide.md", "student-worksheet.md", "alt-text.json", "review-report.md",
        }
        with ZipFile(archive) as bundle:
            names = set(bundle.namelist())
            self.assertEqual(names, expected)
            self.assertEqual(len(bundle.namelist()), len(expected))

    def test_javascript_passes_node_syntax_check(self):
        for name in ("final-webtoon-data.js", "final-webtoon.js"):
            completed = subprocess.run(["node", "--check", str(PROJECT / name)], capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)


if __name__ == "__main__":
    unittest.main()
