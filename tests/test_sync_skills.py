from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location("sync_skills", ROOT / "scripts/sync_skills.py")
sync_skills = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(sync_skills)


class SyncSkillsTests(unittest.TestCase):
    def test_published_skills_match_their_manifest(self) -> None:
        self.assertEqual(sync_skills.validate(ROOT / ".agents/skills"), [])

    def test_translation_record_names_only_shared_skills(self) -> None:
        manifest = json.loads((ROOT / ".agents/skills/manifest.json").read_text(encoding="utf-8"))
        translation = manifest["translation"]
        self.assertEqual((translation["language"], translation["source_language"]), ("en", "zh-TW"))
        current = {item["path"]: item["sha256"] for item in manifest["files"]}
        for item in translation["files"]:
            with self.subTest(path=item["path"]):
                self.assertNotEqual(current[item["path"]], item["source_sha256"])
                self.assertNotIn(item["path"].split("/")[0], sync_skills.LOCAL_SKILLS)

    def test_install_refuses_to_replace_a_translation_unless_asked(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            bundle, dest = self._bundle(base / "bundle"), base / "skills"
            dest.mkdir()
            marker = dest / "manifest.json"
            sync_skills.write_json(marker, {"translation": {"language": "en"}})
            before = marker.read_bytes()

            with self.assertRaisesRegex(sync_skills.SyncError, "translated edition"):
                sync_skills.install(bundle, ROOT / "skills-local", dest, False)
            self.assertEqual(marker.read_bytes(), before)
            self.assertEqual([path.name for path in dest.iterdir()], ["manifest.json"])

            with patch.object(sync_skills, "_git_value", return_value="fixture"):
                sync_skills.install(bundle, ROOT / "skills-local", dest, False, replace_translation=True)
            self.assertEqual(sync_skills.validate(dest), [])
            self.assertNotIn("translation", sync_skills.read_json(marker))
            self.assertEqual(len(list(dest.glob("se-*"))), 13)

    @staticmethod
    def _bundle(root: Path) -> Path:
        for index in range(9):
            skill = root / f"se-core-{index}"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(f"---\nname: se-core-{index}\n---\n", encoding="utf-8")
        sync_skills.write_json(root / "manifest.json", {
            "schema_version": 1, "bundle_version": "0.0.0", "source_repo": "fixture", "source_commit": "fixture",
            "files": sync_skills._manifest_files(root)})
        return root


if __name__ == "__main__":
    unittest.main()
