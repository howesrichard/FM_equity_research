"""Run tools/check_expected_values.py: every number quoted in the notebooks, from the data."""

import os
import runpy

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_every_quoted_number(capsys):
    script = runpy.run_path(os.path.join(REPO_ROOT, "tools", "check_expected_values.py"))
    script["main"]()
    assert "checks passed." in capsys.readouterr().out
