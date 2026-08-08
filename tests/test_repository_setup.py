from pathlib import Path
import unittest


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


class RepositorySetupTests(unittest.TestCase):
    def test_gitignore_excludes_local_environments_and_generated_artifacts(self) -> None:
        gitignore = (REPOSITORY_ROOT / ".gitignore").read_text(encoding="utf-8")

        for ignored_path in (".venv/", "__pycache__/", ".pytest_cache/", "*.log"):
            self.assertIn(ignored_path, gitignore)

    def test_submodule_manifest_tracks_the_requested_project_versions(self) -> None:
        manifest = (REPOSITORY_ROOT / ".gitmodules").read_text(encoding="utf-8")

        self.assertIn("path = MDD", manifest)
        self.assertIn("branch = main", manifest)
        self.assertIn("path = Quality_Control_Province_Wide", manifest)
        self.assertIn("branch = codex/province-wide_QC", manifest)
        self.assertIn("path = Quality_Control_Hospital_Comparison", manifest)
        self.assertIn("branch = feature/provincial-hospital-comparison", manifest)

    def test_update_script_refreshes_submodules_and_starts_all_local_services(self) -> None:
        script = (REPOSITORY_ROOT / "scripts" / "Update-IDAP.ps1").read_text(encoding="utf-8")

        self.assertIn('@("submodule", "update", "--init", "--remote", "--recursive")', script)
        self.assertIn("usr\\bin", script)
        self.assertIn("safe.directory=$projectRoot", script)
        for port in ("8501", "8502", "8503", "8504"):
            self.assertIn(port, script)


if __name__ == "__main__":
    unittest.main()
