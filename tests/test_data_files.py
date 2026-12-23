"""The real-market snapshot files are the ones the whole course was checked against.

Weeks 4, 5 and 6 hold their own snapshots of the same shares, retrieved on the same day, and
the numbers quoted in the notebooks were computed from these exact files. If this test fails,
a file was edited or downloaded again: restore it, or refresh every snapshot of the course
together and update the notebooks, tools/check_expected_values.py and the checksums below.
"""

import hashlib
import os

import market_data

SHA256 = {
    "prices_close.csv": "1ce4ff689e584879c2c92df8fce3f1ff9bd53f27c1985b808afa87b17b42eb68",
    "prices_adj_close.csv": "42132a575a87cbaa3a4975d71c9cb0e34d31338c721031a021467c0b9fc0055f",
    "audusd.csv": "c227ec8ee1e9fb86d6555e7916156a2e2d865e4d7a575cb59472287b45ca4fb4",
    "dividends.csv": "b47cff1efa677a71580451137847241fe7fa4d363973587080a6f3d5e3c66cd7",
    "BHP_AX_income.csv": "ba3249a7fc222a09d88cc59ff85f63570de9b448b1124f67cf3fb3013c868b6f",
    "BHP_AX_balance.csv": "b46b0e4bd72e24a29de9c478ac28b5a188def2b394d0915e36afc3c30e4bfdce",
    "BHP_AX_cashflow.csv": "e7bc1d0d3eedf61c3758b293c9ced35847c775a6063a1a28ec01a8ea2dc62ffe",
    "CBA_AX_income.csv": "3a486e0519669441a9cc78b7e653bbb153254ffc29219e43b45c5caf76d098c1",
    "CBA_AX_balance.csv": "3f1f085fffd73b60221a1851d3540c9d1ae1fc11fe71e44ae848f2ed2f1dcc75",
    "CBA_AX_cashflow.csv": "7901bcb788ba468be1ff2551d8c3d1db423463278a65bc9dd819ecddfe71c85b",
    "company_info.json": "645e023ecf2dbff39bee2e4120c5062f729e146be04421611e232a9b832ab9b4",
    "asx200_constituents.csv": "fbe83c04919bb2d82adb09283e4e0496e64f78f6b43ce7f48f7cb87973f467ab",
}

FICTIONAL_FILES = [
    "kurrajong_dcf.xlsx", "kurrajong_company.json", "kurrajong_prices.csv",
    "kurrajong_price_targets.csv", "kurrajong_commentary.txt",
]


def test_real_market_files_are_unchanged():
    for name in SHA256:
        with open(os.path.join(market_data.DATA_DIR, name), "rb") as file:
            digest = hashlib.sha256(file.read()).hexdigest()
        assert digest == SHA256[name], f"data/{name} has changed"


def test_data_folder_holds_exactly_the_documented_files():
    expected = sorted(list(SHA256) + FICTIONAL_FILES + ["README.md"])
    assert sorted(os.listdir(market_data.DATA_DIR)) == expected
