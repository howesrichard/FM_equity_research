"""Value per share for a grid of discount rates and terminal growth rates.

Written by the course team for this exercise. It contains one deliberate fault, of a
kind that assistants make. Do not use it for anything else.
"""

import numpy as np
import pandas as pd


def sensitivity_table(cash_flows, wacc_values, growth_values, net_debt, shares):
    """Return a DataFrame of value per share: WACC down the side, terminal growth across."""
    table = pd.DataFrame(np.nan, index=pd.Index(wacc_values, name="wacc"),
                         columns=pd.Index(growth_values, name="terminal_growth"))
    amounts = np.array(cash_flows, dtype=float)
    years = np.arange(1, len(amounts) + 1)
    for row, wacc_value in enumerate(wacc_values):
        for column, growth_value in enumerate(growth_values):
            wacc = wacc_value / 100
            growth = growth_value / 100
            if growth < wacc:
                pv_cash_flows = (amounts / (1 + wacc) ** years).sum()
                terminal_value = amounts[-1] * (1 + growth) / (wacc - growth)
                pv_terminal_value = terminal_value / (1 + wacc) ** len(amounts)
                equity_value = pv_cash_flows + pv_terminal_value - net_debt
                table.iloc[row, column] = equity_value / shares
    return table
