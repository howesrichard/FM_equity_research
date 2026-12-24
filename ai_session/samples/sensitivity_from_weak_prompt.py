"""DCF sensitivity table.

Written by the course team for this exercise. It stands in for an assistant's answer to the
prompt "Write a DCF sensitivity table in Python." Do not use it for anything else.
"""

import numpy as np
import pandas as pd


def dcf_sensitivity_table(free_cash_flows, wacc_range, growth_range, net_debt, shares_outstanding):
    """Calculate the implied share price for each combination of WACC and terminal growth."""
    table = pd.DataFrame(index=wacc_range, columns=growth_range, dtype=float)
    for wacc in wacc_range:
        for growth in growth_range:
            if growth >= wacc:
                table.loc[wacc, growth] = np.nan
                continue
            pv_of_cash_flows = 0
            for year, cash_flow in enumerate(free_cash_flows, start=1):
                # Mid-year convention: cash arrives on average halfway through the year
                pv_of_cash_flows += cash_flow / (1 + wacc) ** (year - 0.5)
            terminal_value = free_cash_flows[-1] * (1 + growth) / (wacc - growth)
            pv_of_terminal_value = terminal_value / (1 + wacc) ** (len(free_cash_flows) - 0.5)
            enterprise_value = pv_of_cash_flows + pv_of_terminal_value
            table.loc[wacc, growth] = (enterprise_value - net_debt) / shares_outstanding
    return table
