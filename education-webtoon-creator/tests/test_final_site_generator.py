import json
import tempfile
import zipfile
import unittest
from unittest.mock import patch
from pathlib import Path
import importlib.util

ROOT = Path(__file__).parents[2]
SCRIPT = ROOT / "education-webtoon-creator/scripts/build_final_site.py"
spec = importlib.util.spec_from_file_location("final_builder", SCRIPT)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class FinalSiteGeneratorTest(unittest.TestCase):
    def manifest(self, fmt="vertical-webtoon", **extra):
        value = {"version":"1.0", "title":"안전한 제목", "selectedFormat":fmt, "selectedSpec":fmt+"-1", "spec":"샘플 규격", "formatApproval":True, "usageApproval":True, "teacherApproval":True, "styleApproval":True, "siteApproval":True, "selectedStyle":"clean-webtoon", "styleTokens":{"color":"#17243c"}, "siteTemplate":"package-viewer", "scenes":[{"title":"장면", "text":"<script>는 글자로만 보여야 합니다."}]}
        value.update(extra)
        return value

    def test_all_formats_derive_expected_viewer_and_ignore_untrusted_template(self):
        expected = {"vertical-webtoon":"scroll-viewer","page-comic":"page-viewer","concept-picturebook":"page-viewer","learning-cards":"card-viewer","short-sequence":"card-viewer","cinematic-board":"storyboard-viewer","clean-reedit":"package-viewer","localization":"package-viewer","multi-package":"package-viewer"}
        for fmt, viewer in expected.items():
            self.assertEqual(builder.validate(self.manifest(fmt), False), viewer)

    def test_preview_and_release_gates(self):
        value = self.manifest()
        value["formatApproval"] = False
        self.assertEqual(builder.validate(value, False), "scroll-viewer")
        with self.assertRaises(builder.ManifestError): builder.validate(value, True)

    def test_rejects_path_traversal_remote_and_mutable_secret(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder); (base / "safe.txt").write_text("ok", encoding="utf-8")
            (base / "keyframe.png").write_bytes(b"png"); (base / "keyboard-guide.pdf").write_bytes(b"pdf")
            self.assertEqual(builder.safe_path("keyframe.png", base).name, "keyframe.png")
            self.assertEqual(builder.safe_path("keyboard-guide.pdf", base).name, "keyboard-guide.pdf")
            for bad in ("../secret.txt", "https://example.com/a.png", ".env.local", ".gitignore", ".playwright-cli/page.png", "notes/token.txt", "private.pem", "private-key.txt", "api-key.pem", "debug.log"):
                with self.assertRaises(builder.ManifestError): builder.safe_path(bad, base)

    def test_rejects_remote_and_unsafe_style_tokens(self):
        for tokens in ({"background":"url(https://evil.test/x)"}, {"accent":"javascript:alert(1)"}, {"font":"url(https://evil.test/font)"}, {"texture":"https://evil.test"}):
            with self.assertRaises(builder.ManifestError): builder.validate(self.manifest(styleTokens=tokens), False)
        safe = builder.sanitize_style_tokens({"color":"#123456", "font":"serif", "texture":"paper"})
        self.assertEqual(safe["font"], "Georgia,serif")

    def test_release_rejects_mismatched_spec_and_invalid_content_shape(self):
        with self.assertRaises(builder.ManifestError):
            builder.validate(self.manifest(selectedSpec="page-comic-1"), True, Path("."))
        with self.assertRaises(builder.ManifestError):
            builder.validate(self.manifest(scenes=[{"internalNotes":"only private notes"}], selectedStyle="clean-webtoon", styleTokens={"color":"#123456"}), True, Path("."))

    def test_public_manifest_drops_private_notes_prompts_and_approval_source(self):
        value = self.manifest(selectedStyle="clean-webtoon", styleTokens={"color":"#123456"}, internalNotes="private", prompt="secret prompt", approvalSource="teacher email", approvalFingerprint="public-fingerprint")
        public = builder.public_manifest(value, "scroll-viewer")
        self.assertNotIn("internalNotes", public)
        self.assertNotIn("prompt", public)
        self.assertNotIn("approvalSource", public)
        self.assertEqual(public["approvalFingerprint"], "public-fingerprint")

    def test_public_manifest_preserves_selected_style_tokens_and_structured_spec(self):
        value = self.manifest(
            selectedStyle="soft-watercolor",
            styleLabel="부드러운 수채화",
            styleTokens={"color":"#123456", "font":"serif", "texture":"paper"},
            specDetails={"label":"표준 세로형", "detail":"12컷 교육 웹툰", "ratio":"9:16", "pages":1, "count":12, "privateNote":"drop"},
        )
        public = builder.public_manifest(value, "scroll-viewer")
        self.assertEqual(public["selectedStyle"], "soft-watercolor")
        self.assertEqual(public["styleLabel"], "부드러운 수채화")
        self.assertEqual(public["styleTokens"]["font"], "Georgia,serif")
        self.assertEqual(public["specDetails"], {"label":"표준 세로형", "detail":"12컷 교육 웹툰", "ratio":"9:16", "pages":1, "count":12})

    def test_release_rejects_non_zip_and_zip_download_mismatch(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder); (base / "guide.md").write_text("guide", encoding="utf-8"); (base / "other.md").write_text("other", encoding="utf-8")
            value = self.manifest(downloads=[{"label":"안내서", "path":"guide.md"}], zipPath="all.zip")
            (base / "all.zip").write_bytes(b"not zip")
            with self.assertRaises(builder.ManifestError): builder.validate(value, True, base)
            with zipfile.ZipFile(base / "all.zip", "w") as archive: archive.write(base / "other.md", "other.md")
            with self.assertRaises(builder.ManifestError): builder.validate(value, True, base)

    def test_refuses_unmarked_nonempty_output_and_preserves_it_on_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder); manifest=base/"manifest.json"; manifest.write_text(json.dumps(self.manifest()),encoding="utf-8"); output=base/"site"; output.mkdir(); old=output/"keep.txt"; old.write_text("keep",encoding="utf-8")
            with self.assertRaises(builder.ManifestError): builder.build(manifest, output)
            self.assertEqual(old.read_text(encoding="utf-8"), "keep")
            old.unlink(); (output/".education-webtoon-site").write_text("education-webtoon-creator\n",encoding="utf-8"); builder.build(manifest, output)
            self.assertTrue((output/"index.html").is_file())

    def test_release_requires_content_download_and_zip_then_builds(self):
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder); (base/"guide.md").write_text("guide",encoding="utf-8")
            with zipfile.ZipFile(base/"all.zip", "w") as archive: archive.write(base/"guide.md", "guide.md")
            value=self.manifest(downloads=[{"label":"안내서","path":"guide.md"}],zipPath="all.zip"); manifest=base/"manifest.json"; manifest.write_text(json.dumps(value),encoding="utf-8")
            value["internalNotes"] = "교사 내부 메모"; value["prompt"] = "internal prompt"
            manifest.write_text(json.dumps(value), encoding="utf-8")
            output=base/"release"; builder.build(manifest, output, release=True); self.assertTrue((output/"assets/site-data.js").is_file())
            site_data = (output / "assets/site-data.js").read_text(encoding="utf-8")
            self.assertNotIn("교사 내부 메모", site_data); self.assertNotIn("internal prompt", site_data)
            value["downloads"]=[]; manifest.write_text(json.dumps(value),encoding="utf-8")
            with self.assertRaises(builder.ManifestError): builder.build(manifest, base/"bad", release=True)

    def test_failed_rebuild_preserves_marked_output(self):
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder); manifest=base/"manifest.json"; manifest.write_text(json.dumps(self.manifest()),encoding="utf-8"); output=base/"site"; builder.build(manifest, output); sentinel=output/"sentinel.txt"; sentinel.write_text("keep",encoding="utf-8")
            with patch.object(builder, "_write_site", side_effect=RuntimeError("simulated build failure")):
                with self.assertRaises(RuntimeError): builder.build(manifest, output)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "keep")

    def test_build_outputs_relative_files_and_escaped_site_data(self):
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder); manifest=base/"manifest.json"; manifest.write_text(json.dumps(self.manifest(),ensure_ascii=False),encoding="utf-8"); output=base/"site"
            builder.build(manifest, output)
            for name in ("index.html","assets/common.css","assets/runtime.js","assets/viewer.js","assets/site-data.js"):
                self.assertTrue((output/name).is_file(), name)
            html=(output/"index.html").read_text(encoding="utf-8"); data=(output/"assets/site-data.js").read_text(encoding="utf-8")
            self.assertIn('src="assets/runtime.js"', html); self.assertIn('"siteTemplate":"scroll-viewer"', data); self.assertNotIn("<script>", data)

    def test_viewer_hooks_exist(self):
        root=ROOT/"education-webtoon-creator/assets/final-site/viewers"
        for name, hook in (("scroll-viewer.js","scroll-items"),("page-viewer.js","이전"),("card-viewer.js","격자"),("storyboard-viewer.js","타임라인"),("package-viewer.js","package-tabs")):
            self.assertIn(hook,(root/name).read_text(encoding="utf-8"))

    def test_runtime_renders_structured_spec_and_derives_ratio_and_viewer_label(self):
        runtime = (ROOT / "education-webtoon-creator/assets/final-site/runtime.js").read_text(encoding="utf-8")
        for phrase in (
            "const specDetails = data.specDetails && typeof data.specDetails === 'object'",
            "const aspectRatio = data.aspectRatio || (specDetails && specDetails.ratio) || ''",
            "const styleName = data.styleLabel || data.selectedStyle || ''",
            "const renderSpec = value =>",
            "Object.entries(specFieldLabels)",
            "viewerLabels[viewer]",
        ):
            self.assertIn(phrase, runtime)
        self.assertNotIn("text('dd',value)", runtime)
        self.assertNotIn("[object Object]", runtime)

    def test_gallery_updates_dialog_avoids_window_name_collisions(self):
        gallery=(ROOT/"preview/final-site-templates/index.html").read_text(encoding="utf-8")
        self.assertIn("header{display:block}", gallery)
        self.assertIn("h1{font-size:1.6rem;line-height:1.25}", gallery)
        self.assertIn("white-space:nowrap", gallery)
        self.assertIn("const updatesButton=document.getElementById('updates')", gallery)
        self.assertIn("const closeButton=document.getElementById('close')", gallery)
        self.assertNotIn("close.addEventListener", gallery)
        self.assertIn("updatesDialog.showModal()", gallery)
        self.assertIn("updatesDialog.close()", gallery)


if __name__ == "__main__": unittest.main()
