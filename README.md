# FM_equity_research: data and valuation (Day 2)

Day 2 of the Financial Modelling course, a six-day taught course for people who work or want to
work in finance and are new to Python. You work with ten years of daily prices for two ASX
companies and the S&P/ASX 200, read financial statements and compute ratios in one consistent
currency, build a small discounted cash flow valuation in Python for a fictional company, move data
between pandas and Excel, and turn the results into a two-page PDF report. The PDF is the output of
the work, not its subject. The day ends with an AI session, in which you specify a task for an
assistant and check what comes back, and with the briefing for the assessed team task.

## The six days

| Day | Repository | Subject |
|---|---|---|
| 1 | [FM_intro](https://github.com/howesrichard/FM_intro) | Python, pandas and Git: the tools for the rest of the course |
| **2 (today)** | **[FM_equity_research](https://github.com/howesrichard/FM_equity_research)** | **Data and valuation: prices, financial statements, a discounted cash flow model, Excel and a PDF report** |
| 3 | [FM_yield_curve](https://github.com/howesrichard/FM_yield_curve) | Classes, bank bills and bonds, and a zero curve bootstrapped from market yields |
| 4 | [FM_momentum](https://github.com/howesrichard/FM_momentum) | Backtesting done properly, with momentum as the case study |
| 5 | [FM_portfolio_optimisation](https://github.com/howesrichard/FM_portfolio_optimisation) | Building portfolios from data, and what goes wrong |
| 6 | [FM_options](https://github.com/howesrichard/FM_options) | Pricing options three ways, and an introduction to machine learning |

## Before the day

- **Pre-work**: the [FM_intro app](https://howesrichard.github.io/FM_intro/python_basics_app/), completed before
  Day 1: functions, loops, lists and dictionaries, the terminal and Git.
- **Day 1 (FM_intro)**: writing your own module, files, pandas with NumPy and Matplotlib, web APIs with
  yfinance, and working as a team on GitHub.
- **For the assessed task, not for today's class**: the Git
  [cheat sheet](https://github.com/howesrichard/FM_intro/blob/main/git_via_terminal/git_cheat_sheet.md)
  and the two fpdf2 guides in FM_intro's
  [team exercise folder](https://github.com/howesrichard/FM_intro/tree/main/git_via_terminal/exercise_equity_research_with_git).
  The guides run in the FM_intro Codespace, not in this one.

There is nothing to prepare for Day 2 itself.

## What you will be able to do by the end of the day

1. Load a date-indexed price table, say which kind of closing price it holds, and compare a share
   with the index on the same basis.
2. Read a financial statement, compute EPS and P/E in one currency with a date on every figure, and
   check the result against an independent figure.
3. Build a small DCF valuation and a sensitivity table, checking each step with `assert`.
4. Read a valuation from an Excel workbook by label, explain what a cached value is, and write
   results back to Excel.
5. Specify a coding task for an AI assistant, and verify what comes back.

## Run sheet

Times are a guide, and the instructor may move them.

| Time | Min | Activity | Notebook and section |
|---|---|---|---|
| 09:00 | 15 | Opening: quiz on Day 1, today's outcomes | |
| 09:15 | 11 | The data; selecting by date | Notebook 1, sections 1 and 2 |
| 09:26 | 6 | **Hands-on**: a close on a date | Notebook 1, exercise 1 |
| 09:32 | 10 | Missing values, alignment, `assert` (ends with 3 minutes **hands-on**) | Notebook 1, section 3 |
| 09:42 | 13 | Two kinds of closing price | Notebook 1, section 4 |
| 09:55 | 7 | **Hands-on**: price return and total return | Notebook 1, exercise 2 |
| 10:02 | 19 | Returns; rebasing and relative performance (3 minutes **hands-on**) | Notebook 1, sections 5 and 6 |
| 10:21 | 3 | Month-end prices | Notebook 1, section 7 |
| 10:24 | 6 | Time in hand | |
| 10:30 | 15 | *Break* | |
| 10:45 | 15 | Where fundamentals come from; reading an income statement (ends with 3 minutes **hands-on**) | Notebook 2, sections 1 and 2 |
| 11:00 | 11 | Company information; EPS and P/E | Notebook 2, sections 3 and 4 |
| 11:11 | 12 | Currency: the BHP trap | Notebook 2, section 5 |
| 11:23 | 13 | Trailing and forward P/E; from cells to `ratios.py` | Notebook 2, sections 6 and 7 |
| 11:36 | 8 | **Hands-on**: book value per share in AUD | Notebook 2, exercise 1 |
| 11:44 | 14 | What a DCF is; inputs; forecasting free cash flow | Notebook 3, sections 1 to 3 |
| 11:58 | 7 | The discount rate (ends with 3 minutes **hands-on**) | Notebook 3, section 4 |
| 12:05 | 11 | Discounting the forecast; terminal value | Notebook 3, sections 5 and 6 |
| 12:16 | 10 | Value per share; the sensitivity table | Notebook 3, sections 7 and 8 |
| 12:26 | 4 | Time in hand | |
| 12:30 | 60 | *Lunch* | |
| 13:30 | 3 | Restart after lunch: run notebook 3 again down to the end of section 8 | Notebook 3 |
| 13:33 | 8 | **Hands-on**: a 13 per cent margin | Notebook 3, exercise 1 |
| 13:41 | 4 | From value today to a price target | Notebook 3, section 9 |
| 13:45 | 14 | Excel and pandas; reading by label (2 minutes **hands-on**) | Notebook 4, sections 1 and 2 |
| 13:59 | 7 | Cached values, not formulas | Notebook 4, section 3 |
| 14:06 | 5 | Writing to Excel, and reading it back (3 minutes **hands-on**) | Notebook 4, section 4 |
| 14:11 | 8 | What a report contains; the finished report in one call | Notebook 6, sections 1 and 3 |
| 14:19 | 30 | **Lab**: a bear case for Kurrajong, steps 1 to 6 | Day 2 Lab 1 |
| 14:49 | 11 | Time in hand (the lab carries on if it needs it) | |
| 15:00 | 15 | *Break* | |
| 15:15 | 8 | **Lab**: step 7, the report rebuilt | Day 2 Lab 1 |
| 15:23 | 55 | **AI session 1**: specify and verify | [ai_session/](ai_session/AI_1_specify_and_verify.ipynb) |
| 16:18 | 13 | Briefing: the assessed team task; teams formed, workstreams shared out | [task_sheet.ipynb](task_sheet.ipynb), with notebook 6, section 2 |
| 16:31 | 14 | Time in hand | |
| 16:45 | 15 | Wrap-up and exit ticket | |

## Contents

A notebook has a **Part A, in class**, and a **Part B, going further**, for after class. Part A
runs on its own, and nothing later in the day depends on a Part B. Notebook 5 is an extension
notebook and has a Part B only. Exercises have collapsed solutions. The after-class times are
estimates.

| Notebook | In class (Part A) | Min | Going further (Part B) | Min |
|---|---|---|---|---|
| [1_prices_and_returns.ipynb](1_prices_and_returns.ipynb) | Selecting by date, missing values and `assert`, adjusted and unadjusted closes, returns, rebasing against the S&P/ASX 200, month-end prices | 69 | Monthly and calendar-year returns, a first rolling window | 35 |
| [2_statements_and_ratios.ipynb](2_statements_and_ratios.ipynb) | Reading an income statement, EPS and P/E, the currency trap, "not meaningful", the module `ratios.py` | 59 | Dividend yield, ROA and ROE, one table for both companies, a pattern to avoid | 50 |
| [3_dcf_valuation.ipynb](3_dcf_valuation.ipynb) | A discounted cash flow valuation of a fictional company, a sensitivity table, a 12-month price target | 57 | The growth rate the market price implies, the module `dcf.py` | 40 |
| [4_excel_csv_and_web_tables.ipynb](4_excel_csv_and_web_tables.ipynb) | Reading a workbook by label, cached values, writing to Excel and reading it back | 26 | The cached-value trap by another route and a second trap, the workbook reproduced in Python, dated price targets from a CSV, a table from the web | 70 |
| [5_fpdf2_layout_guide.ipynb](5_fpdf2_layout_guide.ipynb) (extension) | Not taught in class | 0 | Header and footer on every page, a table from a DataFrame, two columns | 45, plus exercises |
| [6_building_the_report.ipynb](6_building_the_report.ipynb) | What a research report contains, how it maps to the assessed task, the finished report in one call | 8 | The same report built step by step, and the checks before it leaves your hands | 75 |
| [ai_session/AI_1_specify_and_verify.ipynb](ai_session/AI_1_specify_and_verify.ipynb) | Checks written first, a weak prompt, a specification, a wrong answer diagnosed, disclosure | 55 | Writing the function by hand, a sixth check | 30 |

Your team needs some of the after-class material for the assessed task: notebook 2, sections G1 and
G2; notebook 4, sections G4 and G5; notebook 5; and notebook 6, Part B.

## The assessed team task

[task_sheet.ipynb](task_sheet.ipynb) is the brief: an equity research report on a company allocated
to your team. It is introduced at 16:18, when teams are
formed and the workstreams are shared out. The team leader creates the repository after class, and the
work is done after class.

## The lab

**Day 2 Lab 1: a bear case for Kurrajong, from inputs to report** (14:19, 38 minutes in pairs, with
the break in the middle). You lower three assumptions, revalue the company, write the results to
Excel and rebuild the report. The lab is not in this repository; the instructor distributes it. Save
it in this repository's top folder, beside the modules, so that its imports work. Git ignores it
there, so your answers are not committed by accident.

## The AI session

**AI session 1: specify and verify** (15:23, 55 minutes), in
[ai_session/](ai_session/AI_1_specify_and_verify.ipynb). You write the checks before you ask, see
what an assistant does with a vague request, write a specification that leaves nothing to guess, and
diagnose two wrong answers. The folder holds sample answers, so the session can be done without an
assistant.

## Using AI assistants

**Using AI assistants.** On Day 1 you were asked not to use AI coding assistants. From Day 2
onward you may use them, for example GitHub Copilot or a chat assistant, on two conditions. You must
understand your code and be able to explain any line of it when asked. And anything you submit must
say how you used AI: which tool, for what, and how you checked the result. Never paste API keys,
passwords or other people's personal information into an assistant.

Today's AI session, at 15:23, is about how to specify a task, check the answer against a value you
already know, and what to do when the answer is wrong. [AI_USE.md](AI_USE.md) is a short template
for practice; [task_sheet.ipynb](task_sheet.ipynb), section 10, covers the assessed work.

## Getting started in a Codespace

1. **Open this repository in a Codespace.** On the repository page click the green **Code**
   button, choose the **Codespaces** tab, then **Create codespace on main**. It takes a minute
   or two to start, and it installs the libraries in `requirements.txt` for you.
2. **Open the first notebook**, `1_prices_and_returns.ipynb`. When VS Code asks for a kernel,
   choose **Python 3**.
3. **If an import fails** with `ModuleNotFoundError`, open a terminal
   (menu **Terminal > New Terminal**), run the line below, then restart the kernel.

   ```bash
   pip install -r requirements.txt
   ```

## Data

Every notebook runs from the dated snapshot in `data/`, retrieved on 23 December 2026 (see
[data/README.md](data/README.md)), so it works offline and gives the same numbers every time.
Live downloads are optional: each sits in a cell that runs only if you set `USE_LIVE_DATA = True`,
and a live download gives different numbers from the ones quoted in the text.

No API key is needed today. Keys never go in notebooks: Day 1 showed how to keep one in a `.env`
file that Git ignores.

The company in notebooks 3 to 6, Kurrajong Logistics Limited, is fictional, and every number about
it is illustrative.

## The modules, tests and tools

| Path | Contents |
|---|---|
| [market_data.py](market_data.py) | Loaders for the data files, each with an optional live download; `rebase`; `fetch_table` |
| [ratios.py](ratios.py) | The ratio functions written in notebook 2 |
| [dcf.py](dcf.py) | The valuation functions written in notebook 3 |
| [report_tools.py](report_tools.py) | Chart and PDF helpers used in notebooks 5 and 6, and the disclaimer text |
| [kurrajong_report.py](kurrajong_report.py) | The content of the fictional company's report in one call, used in notebook 6 and in the lab |
| `output/` | Created by the notebooks for the charts, workbooks and PDFs they write; it is not committed |
| [tests/](tests/), [tools/](tools/) | For the people who maintain the course: tests of the modules and the data, the script that built `data/`, and checks of the numbers and pointers in the notebooks and of Part A running alone. You do not need to run them |
| [CONTENT_REVIEW.md](CONTENT_REVIEW.md) | For the people who maintain the course: the review of an earlier version |

## Getting help

- **An error you do not understand**: read the last line of the traceback first (Day 1).
- **`ModuleNotFoundError`, or `ImportError` mentioning `openpyxl`**: run
  `pip install -r requirements.txt` in the terminal, then restart the kernel.
- **yfinance is refused or returns nothing**: Yahoo sometimes rate-limits requests. Set
  `USE_LIVE_DATA = False` and the notebook uses the snapshot.
- **Both `fpdf` and `fpdf2` are installed** (`pip list` shows both): run `pip uninstall fpdf`,
  then `pip install --force-reinstall fpdf2`. The package to install is `fpdf2`; it is imported
  as `fpdf`.
- **A cell gives a strange result**: run **Restart Kernel and Run All** so the cells run in order.
- Otherwise ask the instructor, or the person next to you.

## Glossary additions

Terms new today. They add to the glossaries of the earlier days. The basics (ticker, library, module,
notebook, Codespace) are in the FM_intro README.

| Term | Meaning in this course |
|---|---|
| **close** and **adjusted close** | The closing price, adjusted for share splits only; and the same series rescaled so that percentage changes include dividends. yfinance returns the adjusted series under the name `Close` unless you pass `auto_adjust=False`. |
| **price return**, **total return** | Change in price alone; change in price plus dividends. Never compare one with the other. |
| **price index**, **accumulation index** | An index of prices only; an index that also counts dividends. In today's data the S&P/ASX 200 series (`^AXJO` on Yahoo) behaves as a price index. |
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
| **Part A**, **Part B** | The in-class part of a notebook; the part for after class, with sections numbered G1, G2 and so on. |
| **specification** | A written description of a task that leaves nothing to guess: what goes in, what comes out, the method, the edge cases and what not to do. |

## Renamed in the six-day refit

In December 2026 the repository was refitted from self-study to one taught day. No file was renamed.
The sections of each notebook were divided between Part A and Part B, and some exercises were
renumbered. Use these tables to follow an older reference.

| Notebook | Old section: new section |
|---|---|
| `1_prices_and_returns.ipynb` | 1 to 6: unchanged; 7: 7 (month-end prices) and G1 (monthly and calendar-year returns); 8: G2 |
| `2_statements_and_ratios.ipynb` | 1 to 6: unchanged; 7: G1; 8: G2; 9: 7 (the module), G3 (one labelled table) and G4 (the pattern to avoid) |
| `3_dcf_valuation.ipynb` | 1 to 7: unchanged; 8: 8 and G1 (the reverse question); 9: `ai_session/AI_1_specify_and_verify.ipynb`; 10: 9; 11: G2 |
| `4_excel_csv_and_web_tables.ipynb` | 1: unchanged; 2: 2, except that 2.5 is G2.1 and 2.6 is 2.5; 3: 3, and G1 for the workbook copy and 3.3; 4: G2; 5: G3; 6: G4; 7: G5; the new section 4 is a short form of old section 5 |
| `5_fpdf2_layout_guide.ipynb` | 1 to 6: G1 to G6 |
| `6_building_the_report.ipynb` | 1: unchanged; 2 to 9: G1 to G8; 10: 2; the new section 3 builds the report in one call |

Exercise numbers changed in one notebook, where the exercise done in class now comes first. All
others kept their numbers.

| Old exercises | New exercises |
|---|---|
| `2_statements_and_ratios.ipynb`: 1, 2, 3, 4, 5 | 3, 2, 1, 4, 5 |

The modules, their public names and the data files kept their names. `kurrajong_report.py` is new.

## Licence

MIT. See [LICENSE](LICENSE).
