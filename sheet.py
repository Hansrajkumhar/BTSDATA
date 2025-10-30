import os
import json
import pandas as pd
import gspread


def google_cred():
    """
    Supports both local and Render environments:
      - Locally: uses your saved JSON file path
      - On Render: uses GOOGLE_APPLICATION_CREDENTIALS or GOOGLE_CREDENTIALS_JSON
    """
    local_path = "C:/Users/Hanshraj/Downloads/PYTHON/gleaming-glass-394303-a32a50e54159.json"
    if os.path.exists(local_path):
        return gspread.service_account(filename=local_path)

    cred_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if cred_path and os.path.exists(cred_path):
        return gspread.service_account(filename=cred_path)

    cred_json = os.environ.get("GOOGLE_CREDENTIALS_JSON")
    if cred_json:
        cred_dict = json.loads(cred_json)
        return gspread.service_account_from_dict(cred_dict)

    raise RuntimeError("No Google credentials found.")


# ---------------- Data Loading & Processing ---------------- #
def data_pro(gc):
    sh = gc.open("BTS_10_NEW")
    worksheet = sh.worksheet("FR3")
    scrd = sh.worksheet("scrdata")

    scrdata = scrd.get_all_values()
    scddf = pd.DataFrame(scrdata)

    btspt = gc.open("BTSPT")
    FRSHEET = btspt.worksheet("FR_SHEET")

    VFRS = FRSHEET.get_all_values()
    dffrs = pd.DataFrame(VFRS)
    values = worksheet.get_all_values()

    if len(values) < 2:
        raise ValueError("No data found in sheet")

    return values, scddf, dffrs


def compute(gc):
    values, scddf, dffrs = data_pro(gc)
    df = pd.DataFrame(values)
    df.columns = df.iloc[0]
    scddf.columns = scddf.iloc[0]
    dffrs.columns = dffrs.iloc[0]

    # Filtering
    mask = df["BTS-ID -Don't Change"].isin(scddf["BTS ID"])
    result = df.loc[mask]

    # Drop unwanted columns
    result = result.drop(columns=result.columns[14:21], axis=1)

    # Merge Project
    result = result.merge(
        scddf[['BTS ID', 'Project']],
        left_on="BTS-ID -Don't Change",
        right_on='BTS ID',
        how='inner'
    )

    # Remove duplicates already in FR_SHEET
    result = result[~result["BTS-ID -Don't Change"].isin(dffrs["BTS-ID -Don't Change"])]

    return result
