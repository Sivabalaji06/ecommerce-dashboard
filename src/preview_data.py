import pandas as pd

# Load the CSV
df = pd.read_csv("data/sales_data.csv")

# Show basic preview
print("📊 Data Preview:")
print(df.head())
print("\n🔢 Shape:", df.shape)
print("\n📝 Columns:", df.columns.tolist())

# Add Total Sales column
df["total_sales"] = df["quantity"] * df["price"]

print("\n💰 Quick Insights:")
print(f"Total Revenue: ${df['total_sales'].sum():,.2f}")
print(f"Average Order Value: ${df['total_sales'].mean():.2f}")
print(f"Max Order Value: ${df['total_sales'].max():.2f}")
print(f"Unique Customers: {df['customer_id'].nunique()}")
print(f"Unique Products: {df['product_id'].nunique()}")

# Group by date (daily sales)
daily_sales = df.groupby("order_date")["total_sales"].sum().reset_index()
print("\n📅 Daily Sales (first 5 days):")
print(daily_sales.head())
