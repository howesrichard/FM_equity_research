"""PDF and chart helpers for the week 2 report. Taught in notebooks 5 (optional) and 6.

The package is `fpdf2`, imported as `fpdf`. The basics (creating a document, `cell`,
`multi_cell`, fonts, images) are in FM_intro's two fpdf2 guides. This module adds a header and
footer on every page (`ReportPDF`), a table drawn from a DataFrame (`add_dataframe_table`), a
price chart against an index (`save_price_chart`) and a whole two-page report
(`build_report`).

Conventions: lengths are millimetres on an A4 page; font sizes are points; tables are drawn
from DataFrames of strings, so format the numbers first with `format_numbers`.
"""

import os

import matplotlib.pyplot as plt
import pandas as pd
from fpdf import FPDF
from fpdf.enums import XPos, YPos
from fpdf.fonts import FontFace

DISCLAIMER = (
    "Prepared by students for educational purposes as part of a university course. "
    "This document is not financial product advice and must not be relied on. "
    "The authors do not hold an Australian financial services licence. "
    "It does not take into account any person's objectives, financial situation or needs. "
    "Not for distribution or publication."
)

REPORT_KEYS = [
    "company_name", "code", "as_at", "rating", "rating_definition", "share_price",
    "target_price", "implied_total_return", "thesis", "commentary", "risks", "key_data",
    "forecast", "valuation", "sensitivity", "sector_table", "chart_path", "sources",
    "holdings_statement",
]

HEADING_FILL = (225, 230, 236)
RATING_FILL = (31, 73, 125)
GUTTER = 6


def clean_text(text):
    """Make any text safe for fpdf2's built-in fonts, which print Latin-1 characters only.

    Parameters
    ----------
    text : str
        Any text, for example a commentary read from a file. Other types are converted with
        `str()`.

    Returns
    -------
    str
        The text with curly quotes, en and em dashes, the ellipsis character and the
        non-breaking space replaced by plain equivalents. Any other character the built-in
        fonts cannot print becomes `?`, so the result never raises
        `FPDFUnicodeEncodingException`.
    """
    text = str(text)
    replacements = {
        "\u2018": "'", "\u2019": "'", "\u201c": "\"", "\u201d": "\"",
        "\u2013": "-", "\u2014": "-", "\u2026": "...", "\u00a0": " ",
    }
    for character in replacements:
        text = text.replace(character, replacements[character])
    return text.encode("latin-1", "replace").decode("latin-1")


def _is_number(value):
    """True for an int or float that is not a bool."""
    if isinstance(value, bool):
        return False
    return isinstance(value, (int, float))


def format_numbers(df, decimals=1, percent=False):
    """Turn a DataFrame of numbers into a DataFrame of strings, ready for a table.

    Parameters
    ----------
    df : pandas.DataFrame
        The table to format. Its index and column labels are kept as they are.
    decimals : int
        Decimal places (default 1).
    percent : bool
        `False` (default) formats 1234.5 as `"1,234.5"`. `True` treats the numbers as decimals
        and formats 0.125 as `"12.5%"`.

    Returns
    -------
    pandas.DataFrame
        The same shape, every cell a str. Missing values become `""`. Cells that are not
        numbers are passed through `str()`.
    """
    formatted = {}
    for column in df.columns:
        cells = []
        for value in df[column].tolist():
            if value is None or (_is_number(value) and pd.isna(value)) or value is pd.NA:
                cells.append("")
            elif _is_number(value) and percent:
                cells.append(f"{value:.{decimals}%}")
            elif _is_number(value):
                cells.append(f"{value:,.{decimals}f}")
            else:
                cells.append(str(value))
        formatted[column] = cells
    result = pd.DataFrame(formatted, index=df.index, columns=df.columns)
    return result.astype(object)


class ReportPDF(FPDF):
    """An FPDF with two extra functions: a header and a footer printed on every page.

    This is a recipe to copy for now. fpdf2 calls the functions named `header` and `footer`
    itself, at the top and bottom of each page; inside them `self` is the PDF. Week 3 teaches
    classes properly and returns to this block.

    Parameters
    ----------
    header_text : str
        One line printed at the top of every page, 9-point bold, with a rule under it.
    footer_text : str
        Text printed at the bottom of every page in 7-point type, starting 18 mm from the
        bottom edge (for example `DISCLAIMER`). `Page n of N` is printed under it, right
        aligned, 8 mm from the bottom edge.

    Notes
    -----
    The constructor sets the automatic page-break margin to 22 mm, which must stay larger than
    the footer so that body text never runs over it. The page is A4 portrait in millimetres.
    Both texts must be printable in the built-in fonts: pass them through `clean_text` first.
    """

    def __init__(self, header_text, footer_text):
        super().__init__()
        self.header_text = header_text
        self.footer_text = footer_text
        self.set_auto_page_break(auto=True, margin=22)

    def header(self):
        self.set_font("Helvetica", style="B", size=9)
        self.cell(0, 6, text=self.header_text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-18)
        self.set_font("Helvetica", size=7)
        self.multi_cell(0, 3, text=self.footer_text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_y(-8)
        self.cell(0, 3, text=f"Page {self.page_no()} of {{nb}}", align="R")


def add_dataframe_table(pdf, df, index_label="", width=None, col_widths=None, font_size=9):
    """Draw a DataFrame as a table at the current position of a PDF.

    Parameters
    ----------
    pdf : fpdf.FPDF
        The document, with a page already added.
    df : pandas.DataFrame
        The table. The index becomes the first column (left aligned); the other columns are
        right aligned. Cells are written with `str()`, so format numbers first with
        `format_numbers`.
    index_label : str
        The heading of the first column (default empty).
    width : float, optional
        Table width in mm. The default is the space from the current x position to the right
        margin.
    col_widths : list of float, optional
        Relative widths of the columns, first column included, for example `[3, 1, 1]`. The
        default gives the first column twice the width of each other column.
    font_size : float
        Font size in points (default 9). The font is set to Helvetica at this size and stays
        set afterwards.

    Returns
    -------
    None
        The table starts at the current x position, so it can be drawn inside a column. The
        heading row is bold and shaded, and is repeated if the table continues on a new page.
        Afterwards the cursor is at the left margin, below the table.

    Raises
    ------
    ValueError
        If `col_widths` does not have one entry per column (index column included).
    """
    column_count = len(df.columns) + 1
    if width is None:
        width = pdf.w - pdf.r_margin - pdf.get_x()
    if col_widths is None:
        col_widths = [2] + [1] * (column_count - 1)
    if len(col_widths) != column_count:
        raise ValueError(
            f"col_widths needs {column_count} entries (the index column and "
            f"{column_count - 1} others), not {len(col_widths)}"
        )
    alignments = ["LEFT"] + ["RIGHT"] * (column_count - 1)
    heading_style = FontFace(emphasis="BOLD", fill_color=HEADING_FILL)
    pdf.set_font("Helvetica", size=font_size)
    line_height = font_size * 0.3528 * 1.7
    with pdf.table(width=width, col_widths=tuple(col_widths), text_align=tuple(alignments),
                   align="LEFT", headings_style=heading_style, line_height=line_height) as table:
        heading_row = table.row()
        heading_row.cell(clean_text(index_label))
        for column in df.columns:
            heading_row.cell(clean_text(column))
        for position in range(len(df)):
            row = table.row()
            row.cell(clean_text(df.index[position]))
            for value in df.iloc[position].tolist():
                row.cell(clean_text(value))


def save_price_chart(stock, index, targets=None, path="output/price_chart.png",
                     stock_label="Share price",
                     index_label="S&P/ASX 200, rebased to the first share price",
                     currency="A$", title=""):
    """Chart a share price against an index, in dollars, with optional price targets.

    Parameters
    ----------
    stock : pandas.Series
        Closing share prices by date (the unadjusted close, so that the chart shows the price
        return and is on the same basis as the price targets).
    index : pandas.Series
        Closing levels of a price index by date. Only dates that both series have are used,
        and the index is rebased to the first share price, so the y-axis stays in dollars.
    targets : pandas.Series, optional
        Price targets indexed by date, in currency per share. Drawn as diamond markers with
        no line.
    path : str
        Where to save the PNG file (default `"output/price_chart.png"`). The folder is created
        if it does not exist.
    stock_label, index_label : str
        Legend labels for the two lines.
    currency : str
        Currency symbol for the y-axis label (default `"A$"`).
    title : str
        Chart title. Say that it shows the price return, and say so if the data is fictional.

    Returns
    -------
    str
        `path`.

    Raises
    ------
    ValueError
        If the two series share no dates on which both have a value.
    """
    joined = stock.to_frame("share").join(index.to_frame("index"), how="inner").dropna()
    if len(joined) == 0:
        raise ValueError("the share price and the index share no dates")
    rebased_index = joined["index"] / joined["index"].iloc[0] * joined["share"].iloc[0]
    folder = os.path.dirname(path)
    if folder != "":
        os.makedirs(folder, exist_ok=True)
    plt.figure(figsize=(9, 4.5))
    plt.plot(joined.index, joined["share"], label=stock_label, color="tab:blue")
    plt.plot(joined.index, rebased_index, label=index_label, color="tab:grey")
    if targets is not None:
        plt.plot(targets.index, targets.to_numpy(), linestyle="", marker="D", color="tab:orange",
                 label="Past price targets (illustrative)")
    plt.xlabel("Date")
    plt.ylabel(f"Price ({currency})")
    plt.title(title)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def _heading(pdf, text, x=None, width=0):
    """Print a bold section heading at `x` (the left margin by default)."""
    if x is not None:
        pdf.set_x(x)
    pdf.set_font("Helvetica", style="B", size=10)
    pdf.cell(width, 6, text=clean_text(text), new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def _paragraph(pdf, text, x, width, size=9):
    """Print wrapped body text in a column that starts at `x` and is `width` mm wide."""
    pdf.set_x(x)
    pdf.set_font("Helvetica", size=size)
    pdf.multi_cell(width, size * 0.3528 * 1.4, text=clean_text(text), new_x=XPos.LMARGIN,
                   new_y=YPos.NEXT)


def _bullets(pdf, items, x, width, size=9):
    """Print each item of a list as a paragraph that starts with a hyphen."""
    for item in items:
        _paragraph(pdf, "- " + str(item), x, width, size)
        pdf.ln(1)


def _key_figure_strip(pdf, labels, values):
    """Draw a row of boxes, each with a small label above a large value.

    The first box is dark with white text and the others are light grey. Afterwards the text
    colour is black and the fill colour is white again, so that a table drawn later has white
    body rows.
    """
    box_width = (pdf.epw - GUTTER * (len(labels) - 1)) / len(labels)
    y_top = pdf.get_y()
    for position in range(len(labels)):
        x = pdf.l_margin + position * (box_width + GUTTER)
        filled = position == 0
        if filled:
            pdf.set_fill_color(RATING_FILL[0], RATING_FILL[1], RATING_FILL[2])
            pdf.set_text_color(255, 255, 255)
        else:
            pdf.set_fill_color(HEADING_FILL[0], HEADING_FILL[1], HEADING_FILL[2])
            pdf.set_text_color(0, 0, 0)
        pdf.set_xy(x, y_top)
        pdf.set_font("Helvetica", size=8)
        pdf.cell(box_width, 5, text=clean_text(labels[position]), align="C", fill=True)
        pdf.set_xy(x, y_top + 5)
        pdf.set_font("Helvetica", style="B", size=14)
        pdf.cell(box_width, 9, text=clean_text(values[position]), align="C", fill=True)
    # Both colours go back to their defaults. The fill colour matters for what follows:
    # pdf.table() paints the body rows of a table with the current fill colour.
    pdf.set_text_color(0, 0, 0)
    pdf.set_fill_color(255, 255, 255)
    pdf.set_xy(pdf.l_margin, y_top + 14 + 2)


def build_report(content, output_path):
    """Write a two-page A4 equity research report as a PDF.

    Parameters
    ----------
    content : dict
        Every piece of the report. All of these keys are required:

        - `company_name`, `code`, `as_at` (str, for example `"30 June 2026"`)
        - `rating` (str) and `rating_definition` (str: the scale the rating comes from)
        - `share_price`, `target_price` (float, currency per share) and
          `implied_total_return` (float, a decimal)
        - `thesis` (list of str), `commentary` (str; separate paragraphs with a line break)
          and `risks` (list of str)
        - `key_data` (one-column DataFrame of str)
        - `forecast`, `valuation`, `sensitivity`, `sector_table` (DataFrames of str; the name
          of each index, if it has one, becomes the heading of the first column)
        - `chart_path` (str: a PNG file, for example from `save_price_chart`)
        - `sources` (list of str) and `holdings_statement` (str)

        Three more keys are optional: `company_note` (str, printed after the code, for
        example `"fictional company"`; default empty), `currency` (str, the symbol put before
        the share price and the target; default `"A$"`) and `sector_table_source` (str, a
        source line printed under the sector table; default empty). Any other key is ignored.
    output_path : str
        Where to write the PDF, for example `"output/KJL_report.pdf"`. The folder is created
        if it does not exist.

    Returns
    -------
    str
        `output_path`.

    Raises
    ------
    ValueError
        If any required key is missing; the message names every missing key.
    FileNotFoundError
        If the chart file does not exist.

    Notes
    -----
    Every page has the header `<company_name> (<code>)[, <company_note>]. As at <as_at>.` and
    the footer `DISCLAIMER` with page numbers. Page 1: a title line; a strip with the rating,
    share price, 12-month price target and implied total return; the rating definition; two
    columns (left: investment view, which is `commentary`, then the thesis; right: the
    key-data table); the chart at full width. Page 2: the forecast table; the valuation and
    sensitivity tables side by side; key risks; the sector table with its source line;
    sources; the holdings statement. Text is passed through `clean_text`. With content of
    about the size used in notebook 6 the report is exactly two pages; much longer text or
    tables run on to a third page.
    """
    missing = []
    for key in REPORT_KEYS:
        if key not in content:
            missing.append(key)
    if len(missing) > 0:
        raise ValueError("content is missing these keys: " + ", ".join(missing))
    chart_path = content["chart_path"]
    if not os.path.exists(chart_path):
        raise FileNotFoundError(f"chart file not found: {chart_path}")

    currency = content.get("currency", "A$")
    company_note = content.get("company_note", "")
    as_at = content["as_at"]
    company_line = content["company_name"] + " (" + content["code"] + ")"
    if company_note != "":
        company_line = company_line + ", " + company_note
    header_text = clean_text(f"{company_line}. As at {as_at}.")

    pdf = ReportPDF(header_text, DISCLAIMER)
    column_width = (pdf.epw - GUTTER) / 2
    right_x = pdf.l_margin + column_width + GUTTER

    # ---- Page 1 ----
    pdf.add_page()
    pdf.set_font("Helvetica", style="B", size=16)
    pdf.cell(0, 9, text=clean_text(company_line), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 6, text=clean_text(f"Equity research report. Prices as at {as_at}."),
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)

    _key_figure_strip(
        pdf,
        ["Rating", "Share price", "12-month price target", "Implied total return"],
        [content["rating"], currency + format(content["share_price"], ",.2f"),
         currency + format(content["target_price"], ",.2f"),
         format(content["implied_total_return"], ".1%")],
    )
    pdf.set_font("Helvetica", style="I", size=8)
    pdf.multi_cell(0, 4, text=clean_text(content["rating_definition"]), new_x=XPos.LMARGIN,
                   new_y=YPos.NEXT)
    pdf.ln(3)

    y_top = pdf.get_y()
    _heading(pdf, "Investment view")
    for paragraph in str(content["commentary"]).split("\n"):
        if paragraph.strip() != "":
            _paragraph(pdf, paragraph.strip(), pdf.l_margin, column_width)
            pdf.ln(1.5)
    _heading(pdf, "Thesis")
    _bullets(pdf, content["thesis"], pdf.l_margin, column_width)
    y_left = pdf.get_y()

    pdf.set_xy(right_x, y_top)
    _heading(pdf, "Key data", x=right_x)
    pdf.set_x(right_x)
    key_data = content["key_data"]
    add_dataframe_table(pdf, key_data, index_label=key_data.index.name or "", width=column_width,
                        col_widths=[3, 2], font_size=8)
    y_right = pdf.get_y()
    pdf.set_y(max(y_left, y_right) + 3)

    # The chart fills the width, or the height left on the page, whichever is reached first.
    height_left = pdf.h - 22 - pdf.get_y()
    pdf.image(chart_path, x=pdf.l_margin, y=pdf.get_y(), w=pdf.epw, h=height_left,
              keep_aspect_ratio=True)

    # ---- Page 2 ----
    pdf.add_page()
    forecast = content["forecast"]
    _heading(pdf, "Forecast")
    add_dataframe_table(pdf, forecast, index_label=forecast.index.name or "", font_size=8)
    pdf.ln(3)

    y_top = pdf.get_y()
    valuation = content["valuation"]
    _heading(pdf, "Valuation")
    add_dataframe_table(pdf, valuation, index_label=valuation.index.name or "",
                        width=column_width, col_widths=[3] + [1] * len(valuation.columns),
                        font_size=8)
    y_left = pdf.get_y()
    sensitivity = content["sensitivity"]
    pdf.set_xy(right_x, y_top)
    _heading(pdf, "Sensitivity: value per share", x=right_x)
    pdf.set_x(right_x)
    add_dataframe_table(pdf, sensitivity, index_label=sensitivity.index.name or "",
                        width=column_width, col_widths=[2] + [1] * len(sensitivity.columns),
                        font_size=8)
    y_right = pdf.get_y()
    pdf.set_y(max(y_left, y_right) + 3)

    _heading(pdf, "Key risks")
    _bullets(pdf, content["risks"], pdf.l_margin, pdf.epw)
    pdf.ln(2)

    sector_table = content["sector_table"]
    _heading(pdf, "Sector")
    add_dataframe_table(pdf, sector_table, index_label=sector_table.index.name or "",
                        width=column_width, col_widths=[3] + [1] * len(sector_table.columns),
                        font_size=8)
    sector_table_source = content.get("sector_table_source", "")
    if sector_table_source != "":
        pdf.set_font("Helvetica", style="I", size=7)
        pdf.multi_cell(0, 3.5, text=clean_text(sector_table_source), new_x=XPos.LMARGIN,
                       new_y=YPos.NEXT)
    pdf.ln(3)

    _heading(pdf, "Sources")
    _bullets(pdf, content["sources"], pdf.l_margin, pdf.epw, size=8)
    pdf.ln(1)
    _paragraph(pdf, content["holdings_statement"], pdf.l_margin, pdf.epw, size=8)

    folder = os.path.dirname(output_path)
    if folder != "":
        os.makedirs(folder, exist_ok=True)
    pdf.output(output_path)
    return output_path
