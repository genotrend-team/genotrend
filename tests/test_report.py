"""Smoke tests for genotrend.report (T4.2).

Builds the real report in a temp dir and checks its structure:
the 6 sections, the 4 embedded charts and the verified numbers.
"""
from genotrend.data_loader import load_data
from genotrend.report import build_report


def _html(tmp_path):
    path = build_report(
        load_data("data/genetic_publications.csv"),
        output_path=str(tmp_path / "report.html"),
    )
    return path.read_text(encoding="utf-8")


def test_report_has_six_sections(tmp_path):
    text = _html(tmp_path)
    for section in [
        "1. Resumo executivo",
        "2. Metodologia",
        "3. Ranking",
        "4. Poisson por país",
        "5. Previsão 2026",
        "6. Limitações",
    ]:
        assert section in text
    assert '<meta charset="utf-8">' in text


def test_report_embeds_four_images(tmp_path):
    text = _html(tmp_path)
    assert text.count("data:image/png;base64,") == 4


def test_report_numbers(tmp_path):
    text = _html(tmp_path)
    assert "42.059" in text  # China total
    assert "5.828" in text  # Brazil total
    assert "Brasil" in text
    assert "China" in text
