import pandas as pd
df = pd.read_csv("data/transaction_messy.csv")
print("row and columns:",df.shape)

print("Missing Values per column:")
print(df.isnull().sum())

print("Extra Duplicated Rows:", df.duplicated().sum())

print ("Repeated transaction IDs:")
print(df["transaction_id"].value_counts())

amount_before = int(df["amount"].isnull().sum())
amount_num = pd.to_numeric(df["amount"], errors ="coerce")
amount_after = int(amount_num.isnull().sum())

print(f"Amounts missing at load: {amount_before}")
print(f"Amounts NaN after to_numeric: {amount_after}")
print("Amounts killed by coercion:",
    df.loc[amount_num.isnull() & df["amount"].notnull(),
           "transaction_id"].tolist())
dates_parsed = pd.to_datetime(df["txn_date"], errors ="coerce", format = "mixed")
print("Bad dates:",
      df.loc[dates_parsed.isnull(), ["transaction_id", "txn_date"]].values.tolist())           
# --- Session 5: rule checks ---
# Rule 1: amount must be > 0 (checked on the coerced numbers from S4)
neg = df.loc[amount_num <= 0, ["transaction_id", "amount"]]
print(f"Rule 1 - amount not positive: {len(neg)}")
print(neg.values.tolist())

# Rule 2: status must be one of the allowed values
bad_status = df.loc[~df["status"].isin(["Completed", "Pending", "Failed"]),
                    ["transaction_id", "status"]]
print(f"Rule 2 - bad status: {len(bad_status)}")
print(bad_status.values.tolist())

# Rule 3: currency must be CAD or USD
bad_curr = df.loc[~df["currency"].isin(["CAD", "USD"]),
                  ["transaction_id", "currency"]]
print(f"Rule 3 - bad currency: {len(bad_curr)}")
print(bad_curr.values.tolist())

def check_missing(df):
    missing= df[df.isnull().any(axis=1)]
    return("missing values",missing['transaction_id'].tolist(), missing.index.tolist())

def check_duplicates(df):
    duplicates = df[df.duplicated()]
    return("duplicate rows",duplicates['transaction_id'].tolist(),duplicates.index.tolist())

def check_bad_dates(df):
    dates_parsed= pd.to_datetime(df["txn_date"], errors= "coerce",format ='mixed')
    bad_dates = df[dates_parsed.isnull()]
    return("bad dates",bad_dates['transaction_id'].tolist(),bad_dates.index.tolist())


def check_broken_amounts(df):
    broken_amount = pd.to_numeric(df['amount'], errors = 'coerce')
    bad_amounts= df[broken_amount.isnull() & df['amount'].notnull()]
    return("broken amounts",bad_amounts['transaction_id'].tolist(),bad_amounts.index.tolist())

def check_negative_amounts(df):
    amounts = pd.to_numeric(df['amount'], errors = 'coerce')
    negative_amounts = df[amounts <=0]
    return("negative amounts",negative_amounts['transaction_id'].tolist(),negative_amounts.index.tolist())

def check_status (df):
    bad_status = df[~df['status'].isin(['Completed','Pending','Failed'])]
    return("bad status",bad_status['transaction_id'].tolist(),bad_status.index.tolist())

def check_currency(df):
    bad_currency = df[~df['currency'].isin(['CAD','USD'])]
    return("bad currency", bad_currency['transaction_id'].tolist(),bad_currency.index.tolist())
    

results = [check_missing(df), check_duplicates(df), check_bad_dates(df), check_broken_amounts(df), check_negative_amounts(df), check_status(df), check_currency(df)]
for name, ids, idx in results:
    print(f"{name}: {len(ids)}")
    print(f"transaction_ids: {ids}")
    print(f"indices: {idx}")    


def compute_score(results,total_rows):
    failing = set()
    for name, ids, idx in results:
        failing.update(idx)
    bad_data = len(failing)
    score = (total_rows - bad_data)/total_rows *100
    return score

score =compute_score(results, len(df))
print(f"Data Quality Score: {score:.1f}%")

def write_report(lines, filename):
    with open(filename, "w") as f:
        for line in lines:
            f.write(line + "\n")

lines = []
lines += [f"Rows and columns: {df.shape}"]
missing_per_col = df.isnull().sum()
lines += [f"Missing values per column: amount {missing_per_col['amount']}, customer_id {missing_per_col['customer_id']}, branch {missing_per_col['branch']}"]
amount_num = pd.to_numeric(df['amount'], errors='coerce')
lines += [f"NaN amounts after coercion: {amount_num.isnull().sum()}"]
for name, ids, idx in results:
    lines += [f"{name}: {len(ids)} - {ids}"]
lines += [f"Data Quality Score: {score:.1f}% (26 of 43 rows clean)"]

write_report(lines, "data_quality_report.txt")
