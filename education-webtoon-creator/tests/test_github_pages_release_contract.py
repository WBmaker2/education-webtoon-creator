import re
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[2]
PLAN = ROOT / "plans" / "github-pages-release-plan.md"
README = ROOT / "README.md"
WORKFLOW = ROOT / ".github" / "workflows" / "pages.yml"
GALLERY = ROOT / "preview" / "final-site-templates" / "index.html"


class GithubPagesReleaseContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = PLAN.read_text(encoding="utf-8")
        cls.readme = README.read_text(encoding="utf-8")
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")
        cls.gallery = GALLERY.read_text(encoding="utf-8")

    def test_release_plan_locks_approved_repository_scope(self):
        for value in ("WBmaker2", "education-webtoon-creator", "public", "preview/final-site-templates", "https://wbmaker2.github.io/education-webtoon-creator/"):
            self.assertIn(value, self.plan)
        self.assertLess(self.plan.index("1. 부가 교육자료"), self.plan.index("3. 사용자의 별도 릴리스 승인"))
        self.assertIn("실제 저장소 생성·커밋·푸시·Pages 배포는", self.plan)

    def test_workflow_uses_pages_permissions_actions_and_approved_artifact(self):
        for phrase in ("contents: read", "pages: write", "id-token: write", "actions/checkout@v4", "actions/configure-pages@v5", "actions/upload-pages-artifact@v3", "actions/deploy-pages@v4", "path: preview/final-site-templates"):
            self.assertIn(phrase, self.workflow)
        self.assertRegex(self.workflow, r"on:\n(?:.*\n){0,8}\s+workflow_dispatch:")
        self.assertIn("branches: [main]", self.workflow)

    def test_readme_documents_generator_viewers_and_both_preview_links(self):
        self.assertIn("build_final_site.py", self.readme)
        for viewer in ("scroll-viewer", "page-viewer", "card-viewer", "storyboard-viewer", "package-viewer"):
            self.assertIn(viewer, self.readme)
            self.assertTrue((ROOT / "preview" / "final-site-templates" / viewer / "index.html").is_file())
        self.assertIn("http://127.0.0.1:8789/preview/final-site-templates/", self.readme)
        self.assertIn("https://wbmaker2.github.io/education-webtoon-creator/", self.readme)

    def test_gallery_links_are_relative_and_resolve_inside_artifact(self):
        paths = re.findall(r'href="([^"]+/index\.html)"', self.gallery)
        self.assertEqual(set(paths), {f"{name}/index.html" for name in ("scroll-viewer", "page-viewer", "card-viewer", "storyboard-viewer", "package-viewer")})
        self.assertNotIn("http://", self.gallery)
        self.assertNotIn("https://", self.gallery)

    def test_preview_runtime_and_css_are_copied_from_source_assets(self):
        source = ROOT / "education-webtoon-creator" / "assets" / "final-site"
        for viewer in ("scroll-viewer", "page-viewer", "card-viewer", "storyboard-viewer", "package-viewer"):
            preview = ROOT / "preview" / "final-site-templates" / viewer / "assets"
            self.assertEqual((preview / "runtime.js").read_text(encoding="utf-8"), (source / "runtime.js").read_text(encoding="utf-8"), viewer)
            self.assertEqual((preview / "common.css").read_text(encoding="utf-8"), (source / "common.css").read_text(encoding="utf-8"), viewer)

    def test_ignore_excludes_generated_and_sensitive_material(self):
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for pattern in (".playwright-*/", "output/", "deploy/", "__pycache__/", "*.py[cod]", ".env.*", "*.key", "secrets/"):
            self.assertIn(pattern, ignore)


if __name__ == "__main__":
    unittest.main()
