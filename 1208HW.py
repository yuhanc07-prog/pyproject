import sys, io
from contextlib import redirect_stdout

buffer = io.StringIO()
_ctx = redirect_stdout(buffer)
_ctx.__enter__()
import pandas as pd

# 讀取資料
df = pd.read_csv("Grocery_Inventory_and_Sales_Dataset.csv")

# Unit_Price 是 "$4.50" 這種字串，需要先轉成數字
df["Unit_Price"] = df["Unit_Price"].str.replace("$", "", regex=False).str.strip().astype(float)

# ---------- 1. 每個商品的總庫存價值 = 庫存數量 × 單價 ----------
df["Inventory_Value"] = df["Stock_Quantity"] * df["Unit_Price"]

# 每一列 Product_ID 都是唯一的，所以直接以列為單位
print("【1】每個商品的總庫存價值（前10筆，依價值由高到低）")
print(df[["Product_ID", "Product_Name", "Stock_Quantity", "Unit_Price", "Inventory_Value"]]
      .sort_values("Inventory_Value", ascending=False)
      .head(10).to_string(index=False))

# 若要以「商品名稱」合併（同名商品有多筆）
by_name_value = (df.groupby("Product_Name")["Inventory_Value"].sum()
                   .sort_values(ascending=False))
print("\n依商品名稱彙總的庫存價值（前10）")
print(by_name_value.head(10).round(2))
print(f"\n全部庫存總價值：${df['Inventory_Value'].sum():,.2f}")

# ---------- 2. 最暢銷商品 (依 Sales_Volume) ----------
best_row = df.loc[df["Sales_Volume"].idxmax()]
print("\n【2】單筆最暢銷商品")
print(best_row[["Product_ID", "Product_Name", "Sales_Volume"]].to_string())

by_name_sales = (df.groupby("Product_Name")["Sales_Volume"].sum()
                   .sort_values(ascending=False))
print("\n依商品名稱彙總的銷量 Top 5")
print(by_name_sales.head(5))
print(f"最暢銷（名稱彙總）：{by_name_sales.index[0]}，銷量 {by_name_sales.iloc[0]}")

# ---------- 3. 9折後的收入 ----------
df["Revenue"] = df["Sales_Volume"] * df["Unit_Price"]
df["Revenue_90off"] = df["Revenue"] * 0.9

print("\n【3】收入")
print(f"原價總收入：${df['Revenue'].sum():,.2f}")
print(f"9折後總收入：${df['Revenue_90off'].sum():,.2f}")
_ctx.__exit__(None, None, None)
text = buffer.getvalue()

with open("1208HW.txt", "w", encoding="utf-8-sig") as f:
    f.write(text)

print(text)  # 終端機也顯示一份