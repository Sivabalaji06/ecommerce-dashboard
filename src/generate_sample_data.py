import os
import pandas as pd
import numpy as np

# Always point to project root /data/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

np.random.seed(42)
n = 1000

df = pd.DataFrame({
    "order_id": range(1, n + 1),
    "customer_id": np.random.randint(1, 101, size=n),
    "product_id": np.random.randint(1, 51, size=n),
    "quantity": np.random.randint(1, 5, size=n),
    "price": np.random.uniform(10, 500, size=n).round(2),
    "order_date": pd.date_range(start="2023-01-01", periods=n, freq="D").strftime("%Y-%m-%d")
})

file_path = os.path.join(DATA_DIR, "sales_data.csv")
df.to_csv(file_path, index=False)

print(f"✅ Sample sales_data.csv generated at: {file_path}")
