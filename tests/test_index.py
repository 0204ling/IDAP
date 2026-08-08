from pathlib import Path
import unittest


class IndexProjectRegistrationTests(unittest.TestCase):
    def test_aki_project_uses_the_first_streamlit_port(self) -> None:
        index_html = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")

        self.assertIn('title: "术后 AKI 风险预测"', index_html)
        self.assertIn('href: "http://localhost:8501"', index_html)
        self.assertIn('kind: "local-service"', index_html)

    def test_mdd_project_uses_the_second_streamlit_port(self) -> None:
        index_html = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")

        self.assertIn('title: "剖宫产抑郁指标分析"', index_html)
        self.assertIn('href: "http://localhost:8502"', index_html)

    def test_province_wide_quality_control_uses_the_third_streamlit_port(self) -> None:
        index_html = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")

        self.assertIn('title: "江苏省麻醉质控 · 全省版"', index_html)
        self.assertIn('href: "http://localhost:8503"', index_html)

    def test_hospital_comparison_uses_the_fourth_streamlit_port(self) -> None:
        index_html = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")

        self.assertIn('title: "江苏省麻醉质控 · 医院对比版"', index_html)
        self.assertIn('href: "http://localhost:8504"', index_html)


if __name__ == "__main__":
    unittest.main()
