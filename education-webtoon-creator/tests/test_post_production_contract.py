import unittest
from pathlib import Path


REFERENCE = Path(__file__).parents[1] / "references" / "post-production-and-publishing.md"
SKILL = Path(__file__).parents[1] / "SKILL.md"


class PostProductionContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = REFERENCE.read_text(encoding="utf-8")
        cls.skill = SKILL.read_text(encoding="utf-8")

    def test_download_gate_precedes_release_approval(self):
        download = self.reference.index("## 1. 후속 자료 안내를 먼저 완료한다")
        release = self.reference.index("## 2. 별도 릴리스 승인")
        self.assertLess(download, release)
        self.assertIn("개별 다운로드 링크", self.reference)
        self.assertIn("전체 자료 ZIP", self.reference)
        self.assertIn("GitHub 저장소 생성·커밋·푸시·Pages 설정을 시작하지 않습니다", self.reference)

    def test_release_contract_requires_identity_scope_and_explicit_approval(self):
        for phrase in ("저장소 소유자", "저장소 이름", "공개 범위", "배포할 루트 디렉터리 또는 파일 목록", "Pages 주소", "별도의 승인을 받습니다"):
            self.assertIn(phrase, self.reference)
        self.assertIn("릴리스 승인을 대신하지 않습니다", self.reference)

    def test_publication_order_and_safety_invariants_are_documented(self):
        for phrase in ("학생 이름", "API 키", "임시 스크린샷", "명시적으로 stage", "git diff --cached --check", "git push -u origin <branch>", "비강제 푸시", "GitHub Actions 기반 Pages", "모바일 폭", "브라우저 콘솔 오류"):
            self.assertIn(phrase, self.reference)
        self.assertLess(self.reference.index("## 3. 공개 전 안전 점검"), self.reference.index("## 4. 저장소 생성·커밋·푸시"))

    def test_failure_limit_and_voice_exclusion_are_preserved(self):
        self.assertIn("세 번째 반복되면 자동 재시도를 멈추고", self.reference)
        self.assertIn("VoiceOver 구현과 검증은 이 절차에도 포함하지 않습니다", self.reference)
        self.assertIn("별도 릴리스 승인을 받습니다", self.skill)


if __name__ == "__main__":
    unittest.main()
