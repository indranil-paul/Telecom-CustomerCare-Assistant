import sqlite3
import pandas as pd

xlsx_path = "../resources/telecom_past_tickets_v2.xlsx"
xlsx_sheet_name = "Tickets"
db_path = "../resources/telecom.db"
table_name = "tickets_repo"

try:
    df = pd.read_excel(xlsx_path, sheet_name=xlsx_sheet_name)
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table_name, conn, if_exists="replace", index=False)
except Exception as e:
    print(f"Error: {e}")
