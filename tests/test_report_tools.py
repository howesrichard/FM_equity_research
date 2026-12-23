"""Tests for report_tools.py. Everything is written to pytest's temporary folder."""

import os
import re

import pandas as pd
import pytest
from fpdf import FPDF
from fpdf.enums import XPos, YPos

import market_data
import report_tools
from kurrajong_content import build_kurrajong_content


def count_pages(path):
    """Count the page objects in a PDF file."""
    with open(path, "rb") as file:
        return len(re.findall(rb"/Type /Page\b", file.read()))


def test_disclaimer_text():
    assert report_tools.DISCLAIMER == (
        "Prepared by students for educational purposes as part of a university course. "
        "This document is not financial product advice and must not be relied on. "
        "The authors do not hold an Australian financial services licence. "
        "It does not take into account any person's objectives, financial situation or needs. "
        "Not for distribution or publication.")
    assert report_tools.DISCLAIMER.isascii()


def test_clean_text():
    awkward = "\u201cQuoted\u201d \u2018text\u2019 \u2013 with \u2014 dashes\u2026\u00a0end \u20ac"
    assert report_tools.clean_text(awkward) == "\"Quoted\" 'text' - with - dashes... end ?"
    assert report_tools.clean_text("plain A$3.85") == "plain A$3.85"
    assert report_tools.clean_text(12.5) == "12.5"
    report_tools.clean_text(awkward).encode("latin-1")


def test_format_numbers():
    table = pd.DataFrame({"a": [1234.56, None], "b": [0.125, 2], "c": ["text", "more"]},
                         index=["x", "y"])
    formatted = report_tools.format_numbers(table)
    assert formatted.shape == table.shape
    assert formatted.index.tolist() == ["x", "y"]
    assert formatted.columns.tolist() == ["a", "b", "c"]
    assert formatted["a"].tolist() == ["1,234.6", ""]
    assert formatted["b"].tolist() == ["0.1", "2.0"]
    assert formatted["c"].tolist() == ["text", "more"]
    assert report_tools.format_numbers(table[["a"]], decimals=0)["a"].tolist() == ["1,235", ""]
    percent = report_tools.format_numbers(pd.DataFrame({"g": [0.125, 0.08]}), decimals=1,
                                          percent=True)
    assert percent["g"].tolist() == ["12.5%", "8.0%"]
    for value in formatted.to_numpy().ravel():
        assert isinstance(value, str)


def test_report_pdf_is_an_fpdf_with_header_and_footer(tmp_path):
    assert issubclass(report_tools.ReportPDF, FPDF)
    assert "header" in vars(report_tools.ReportPDF)
    assert "footer" in vars(report_tools.ReportPDF)
    pdf = report_tools.ReportPDF("Header text", report_tools.DISCLAIMER)
    assert pdf.auto_page_break is True
    assert pdf.b_margin == 22
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    for number in range(100):
        pdf.cell(0, 6, text=f"Line {number + 1}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    assert pdf.page_no() == 3
    path = str(tmp_path / "three_pages.pdf")
    pdf.output(path)
    assert count_pages(path) == 3


def test_add_dataframe_table_starts_at_the_current_x(tmp_path):
    pdf = report_tools.ReportPDF("Header", "Footer")
    pdf.add_page()
    table = report_tools.format_numbers(pd.DataFrame({"FY2027F": [864.0], "FY2028F": [924.48]},
                                                     index=["Revenue"]))
    left_margin = pdf.l_margin
    pdf.set_x(110)
    y_before = pdf.get_y()
    result = report_tools.add_dataframe_table(pdf, table, index_label="A$ million", width=80)
    assert result is None
    assert pdf.get_y() > y_before
    assert pdf.l_margin == left_margin
    assert pdf.get_x() == pytest.approx(left_margin)
    with pytest.raises(ValueError):
        report_tools.add_dataframe_table(pdf, table, col_widths=[1, 1])
    path = str(tmp_path / "table.pdf")
    pdf.output(path)
    assert os.path.getsize(path) > 0


def test_a_long_table_continues_on_the_next_page():
    pdf = report_tools.ReportPDF("Header", "Footer")
    pdf.add_page()
    long_table = pd.DataFrame({"value": [str(number) for number in range(80)]})
    report_tools.add_dataframe_table(pdf, long_table)
    assert pdf.page_no() == 2


def test_save_price_chart(tmp_path):
    prices = market_data.load_fictional_prices()
    index = market_data.load_prices(["^AXJO"])["^AXJO"]
    targets = market_data.load_price_targets()["target_price"]
    path = str(tmp_path / "charts" / "chart.png")
    assert report_tools.save_price_chart(prices, index, targets=targets, path=path) == path
    assert os.path.getsize(path) > 0
    other_dates = pd.Series([1.0, 2.0], index=pd.DatetimeIndex(["1999-01-04", "1999-01-05"]))
    with pytest.raises(ValueError):
        report_tools.save_price_chart(prices, other_dates, path=str(tmp_path / "none.png"))


def test_build_report_for_the_fictional_company(tmp_path):
    content = build_kurrajong_content(str(tmp_path / "kjl_price_chart.png"))
    assert content["rating"] == "Buy"
    assert content["target_price"] == 3.85
    assert round(content["implied_total_return"], 3) == 0.215
    path = str(tmp_path / "KJL_report.pdf")
    assert report_tools.build_report(content, path) == path
    assert os.path.getsize(path) > 20000
    assert count_pages(path) == 2


def test_build_report_works_without_the_optional_keys(tmp_path):
    content = build_kurrajong_content(str(tmp_path / "chart.png"))
    del content["company_note"]
    del content["sector_table_source"]
    assert sorted(content) == sorted(report_tools.REPORT_KEYS)
    path = str(tmp_path / "report.pdf")
    report_tools.build_report(content, path)
    assert count_pages(path) == 2


def test_build_report_names_every_missing_key(tmp_path):
    content = build_kurrajong_content(str(tmp_path / "chart.png"))
    del content["rating"]
    del content["sources"]
    with pytest.raises(ValueError) as error:
        report_tools.build_report(content, str(tmp_path / "report.pdf"))
    assert "rating" in str(error.value)
    assert "sources" in str(error.value)
    assert not os.path.exists(str(tmp_path / "report.pdf"))


def test_build_report_needs_the_chart_file(tmp_path):
    content = build_kurrajong_content(str(tmp_path / "chart.png"))
    content["chart_path"] = str(tmp_path / "no_such_chart.png")
    with pytest.raises(FileNotFoundError):
        report_tools.build_report(content, str(tmp_path / "report.pdf"))


def body_row_fills(stream):
    """The fill colour in force for each table body cell in a page's drawing commands.

    fpdf2 draws a heading cell as `q <colour> rg <box> re B Q` on one line, and a body cell as
    `<box> re B` (or `re S` when no fill colour was ever set) on a line of its own, painted
    with whichever fill colour was set last.
    """
    fills = []
    current = "default"
    for line in stream.split("\n"):
        if line.endswith(" rg") or line.endswith(" g"):
            current = line
        elif line.endswith(" re B") and not line.startswith("q "):
            fills.append(current)
    return fills


def test_tables_after_the_key_figure_strip_have_white_body_rows():
    pdf = report_tools.ReportPDF("Header", "Footer")
    pdf.add_page()
    report_tools._key_figure_strip(pdf, ["Rating", "Share price"], ["Buy", "A$3.30"])
    assert pdf.fill_color.colors == (1.0, 1.0, 1.0)
    assert pdf.text_color.colors == (0.0, 0.0, 0.0)

    start = len(pdf.pages[1].contents)
    table = pd.DataFrame({"FY2027": ["1.0", "2.0"]}, index=["Revenue", "EBIT"])
    report_tools.add_dataframe_table(pdf, table)
    stream = bytes(pdf.pages[1].contents[start:]).decode("latin-1")
    grey = "0.8824 0.902 0.9255 rg"
    assert stream.count("q " + grey) == 2                 # the two heading cells are shaded
    assert body_row_fills(stream) == ["1 1 1 rg"] * 4     # the four body cells are white
