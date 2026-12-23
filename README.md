# FM_equity_research: data and valuation (week 2)

Week 2 of the Financial Modelling course, for finance students who have finished FM_intro. You
work with ten years of daily prices for two ASX companies and the S&P/ASX 200, read financial
statements and compute ratios in one consistent currency, build a small discounted cash flow
valuation in Python for a fictional company, move data between pandas and Excel, fetch one table
from the web politely, and assemble the results into a PDF report. The PDF is the output of the
work, not its subject. The week ends with the assessed team task, an equity research report on a
company allocated to your team.

## Where this fits

Week 2 of 6.

- **Before:** [FM_intro](https://github.com/howesrichard/FM_intro) (week 1): Python, pandas
  basics, simple charts, APIs and Git. Its README has the course map for that week.
- **After:** FM_yield_curve (week 3), which treats discounting properly and teaches classes.

## Before you start

You need the following from [FM_intro](https://github.com/howesrichard/FM_intro/tree/main):

- Notebooks 6 to 9: functions and your own module, files, pandas with NumPy and Matplotlib, and
  APIs with yfinance.
- The Git material in `git_via_terminal/`, including the
  [cheat sheet](https://github.com/howesrichard/FM_intro/blob/main/git_via_terminal/git_cheat_sheet.md).
- The team exercise in
  [`git_via_terminal/exercise_equity_research_with_git/`](https://github.com/howesrichard/FM_intro/tree/main/git_via_terminal/exercise_equity_research_with_git)
  and its two fpdf2 guides,
  [`1_fpdf_quick_guide.ipynb`](https://github.com/howesrichard/FM_intro/blob/main/git_via_terminal/exercise_equity_research_with_git/1_fpdf_quick_guide.ipynb)
  and
  [`2_fpdf_mechanics.ipynb`](https://github.com/howesrichard/FM_intro/blob/main/git_via_terminal/exercise_equity_research_with_git/2_fpdf_mechanics.ipynb).
  This week does not repeat them. Those two notebooks run in the FM_intro Codespace, not in this
  one.

## Getting started in a Codespace

1. On the repository page click the green **Code** button, choose the **Codespaces** tab, then
   **Create codespace on main**. The Codespace installs the libraries in `requirements.txt` for
   you while it starts.
2. Open `1_prices_and_returns.ipynb`. When VS Code asks for a kernel, choose **Python 3**.
3. Work through the notebooks in number order.

If you work somewhere else, install the libraries yourself:

```bash
pip install -r requirements.txt
```

## Contents with times

Work through the notebooks in order. Each one ends with a **Your turn** section of five exercises
with collapsed solutions.

| Notebook | What it covers | Core (min) | With optional (min) |
|---|---|---|---|
| `1_prices_and_returns.ipynb` | Date-indexed prices, adjusted and unadjusted closes, returns, rebasing against the S&P/ASX 200, `resample`, a first rolling window, and checking with `assert` | 100 | 100 |
| `2_statements_and_ratios.ipynb` | Reading financial statements, EPS, P/E, dividend yield, ROA and ROE, with the currency and the date of every figure stated | 100 | 100 |
| `3_dcf_valuation.ipynb` | A discounted cash flow valuation of a fictional company, a sensitivity table, a 12-month price target, and the week's section on using AI well | 110 | 110 |
| `4_excel_csv_and_web_tables.ipynb` | Reading and writing Excel, cached values, a dated CSV of price targets, and one table from the web with a saved fallback | 90 | 90 |
| `5_fpdf2_layout_guide.ipynb` (optional) | Header and footer on every page, a table from a DataFrame, two-column layout. Read it when your team builds the report | 0 | 45 |
| `6_building_the_report.ipynb` | What a research report contains, and assembling the fictional company's report as a two-page PDF | 80 | 80 |
| Total | | 480 (8 hours) | 525 (8 hours 45 minutes) |

Also in this repository:

| Path | Contents |
|---|---|
| `task_sheet.ipynb` | The assessed team task. About 20 minutes to read; the task itself is extra |
| `market_data.py` | Loaders for the data files, each with an optional live download; `rebase`; `fetch_table` |
| `ratios.py` | The ratio functions written in notebook 2 |
| `dcf.py` | The valuation functions written in notebook 3 |
| `report_tools.py` | Chart and PDF helpers used in notebooks 5 and 6, and the disclaimer text |
| `data/` | The data files the notebooks read. `data/README.md` describes each one |
| `output/` | Created by the notebooks for the charts, workbooks and PDFs they write; it is not committed |
| `tools/`, `tests/` | For maintainers: the scripts that built `data/` and that check the numbers quoted in the notebooks, and tests of the four modules. You do not need to run them |
| `CONTENT_REVIEW.md`, `REWRITE_BLUEPRINT.md` | For maintainers: the review of the earlier version of this week, and the design document this version was built from. You do not need to read them |

## Data

Every notebook runs from the dated snapshot in `data/`, retrieved on 23 December 2026 (see
[`data/README.md`](data/README.md)), so it works offline and gives the same numbers every time.
Live downloads are optional: each sits in a cell that runs only if you set `USE_LIVE_DATA = True`,
and a live download gives different numbers from the ones quoted in the text.

No API key is needed this week. Keys never go in notebooks: FM_intro notebook 9, section 4, shows
how to keep one in a `.env` file that Git ignores.

The company in notebooks 3 to 6, Kurrajong Logistics Limited, is fictional, and every number about
it is illustrative.

## Using AI assistants

**Using AI assistants.** In week 1 you were asked not to use AI coding assistants. From week 2
onward you may use them, for example GitHub Copilot or a chat assistant, on two conditions. You must
understand your code and be able to explain any line of it when asked. And anything you submit must
say how you used AI: which tool, for what, and how you checked the result. Never paste API keys,
passwords or other people's personal information into an assistant. Notebook 3 has a short section,
"Using AI well", on how to specify a task, check the answer against a value you already know, and
what to do when the answer is wrong.

## Getting help

- **An error you do not understand**: read the last line of the traceback first (FM_intro
  notebook 1).
- **`ModuleNotFoundError`, or `ImportError` mentioning `openpyxl`**: run
  `pip install -r requirements.txt` in the terminal, then restart the kernel.
- **yfinance is refused or returns nothing**: Yahoo sometimes rate-limits requests. Set
  `USE_LIVE_DATA = False` and the notebook uses the snapshot.
- **Both `fpdf` and `fpdf2` are installed** (`pip list` shows both): run `pip uninstall fpdf`,
  then `pip install --force-reinstall fpdf2`. The package to install is `fpdf2`; it is imported
  as `fpdf`.
- **A cell gives a strange result**: run **Restart Kernel and Run All** so the cells run in order.
- Otherwise ask in the course forum or at the next session.

## Glossary additions

Terms from week 1 (ticker, library, module, notebook, Codespace) are in the FM_intro README.

| Term | Meaning in this course |
|---|---|
| **close** and **adjusted close** | The closing price, adjusted for share splits only; and the same series rescaled so that percentage changes include dividends. yfinance returns the adjusted series under the name `Close` unless you pass `auto_adjust=False`. |
| **price return**, **total return** | Change in price alone; change in price plus dividends. Never compare one with the other. |
| **price index**, **accumulation index** | An index of prices only; an index that also counts dividends. In this week's data the S&P/ASX 200 series (`^AXJO` on Yahoo) behaves as a price index. |
| **rebased price** | A series divided by its first value and multiplied by 100 (or by another series' first value). Not called an "index". |
| **as-at date** | The date a figure refers to. Every figure in a report has one. |
| **trading currency**, **reporting currency** | The currency the shares are quoted in; the currency of the financial statements. They differ for some ASX companies. |
| **AUDUSD** | US dollars per one Australian dollar. |
| **EPS**, **P/E**, **trailing**, **forward** | Earnings per share; price over EPS; based on the last twelve months (or last financial year, stated); based on forecast earnings. |
| **n/m**, **n/a** | Not meaningful (for example a P/E on a loss); not available (an input is missing). |
| **trailing dividend yield** | Dividends per share paid in the last twelve months over the price. |
| **franking**, **grossed-up yield** | Tax already paid by the company that Australian shareholders can claim; the yield including that credit. |
| **market capitalisation**, **net debt**, **enterprise value** | Price times shares; debt less cash; market capitalisation plus net debt. |
| **ROA**, **ROE** | Net income over average total assets; over shareholders' equity. |
| **FCFF** | Free cash flow to the firm: NOPAT plus D&A less capital expenditure less the increase in net working capital. |
| **WACC** | Weighted average cost of capital, after tax. |
| **terminal value** | The value at the end of the forecast of all later cash flows. |
| **sensitivity table** | A grid showing the result for a range of two inputs. |
| **price target**, **rating** | The price the analyst expects in twelve months; Buy, Hold or Sell on a scale the report defines. |
| **cached value** | The last result Excel calculated and saved for a formula cell; what pandas reads. |
| **snapshot** | A dated copy of downloaded data, committed in `data/`. |
| **user agent** | The line a program sends to a website to say what it is. |

## Licence

See [LICENSE](LICENSE).
