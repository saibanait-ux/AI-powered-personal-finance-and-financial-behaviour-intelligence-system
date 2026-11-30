import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime, timedelta

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
IMAGE_DIR = BASE_DIR / "images"
REPORT_DIR = BASE_DIR / "reports"


def create_folders():
    for folder in [DATA_DIR, OUTPUT_DIR, IMAGE_DIR, REPORT_DIR]:
        folder.mkdir(parents=True, exist_ok=True)


def create_sample_dataset():
    np.random.seed(42)

    categories = [
        "Food", "Travel", "Shopping",
        "Bills", "Entertainment", "Healthcare"
    ]

    payment_methods = ["Cash", "UPI", "Card", "Net Banking"]

    descriptions = {
        "Food": ["Restaurant", "Groceries", "Snacks"],
        "Travel": ["Bus", "Taxi", "Fuel"],
        "Shopping": ["Clothing", "Electronics", "Accessories"],
        "Bills": ["Electricity", "Internet", "Mobile Recharge"],
        "Entertainment": ["Movies", "Games", "Events"],
        "Healthcare": ["Medicine", "Doctor Visit", "Health Checkup"]
    }

    records = []

    for i in range(150):
        category = np.random.choice(categories)

        records.append({
            "Date": (
                datetime.today() - timedelta(
                    days=int(np.random.randint(0, 90))
                )
            ).strftime("%Y-%m-%d"),
            "Category": category,
            "Description": np.random.choice(descriptions[category]),
            "Amount": round(
                float(np.random.randint(100, 5000)), 2
            ),
            "Payment_Method": np.random.choice(payment_methods)
        })

    df = pd.DataFrame(records)

    file_path = DATA_DIR / "sample_expenses.csv"
    df.to_csv(file_path, index=False)

    print("Sample expense dataset created.")

    return df


def clean_expense_data(df):
    df = df.copy()

    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")

    df.drop_duplicates(inplace=True)
    df.dropna(
        subset=["Date", "Category", "Amount"],
        inplace=True
    )

    df = df[df["Amount"] > 0]

    return df


def analyze_category_expenses(df):
    result = (
        df.groupby("Category")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    result.to_csv(OUTPUT_DIR / "category_analysis.csv")

    return result


def analyze_monthly_expenses(df):
    df = df.copy()

    df["Month"] = df["Date"].dt.to_period("M").astype(str)

    result = (
        df.groupby("Month")["Amount"]
        .sum()
        .sort_index()
    )

    result.to_csv(OUTPUT_DIR / "monthly_analysis.csv")

    return result


def analyze_payment_methods(df):
    result = (
        df.groupby("Payment_Method")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    result.to_csv(OUTPUT_DIR / "payment_analysis.csv")

    return result


def analyze_daily_spending(df):
    daily = df.groupby(df["Date"].dt.date)["Amount"].sum()

    all_dates = pd.date_range(
        df["Date"].min().normalize(),
        df["Date"].max().normalize(),
        freq="D"
    )

    daily = daily.reindex(
        all_dates.date,
        fill_value=0
    )

    result = daily.rename_axis("Date").reset_index()
    result.columns = ["Date", "Amount"]

    result.to_csv(
        OUTPUT_DIR / "daily_analysis.csv",
        index=False
    )

    return result


def create_category_chart(category_data):
    plt.figure(figsize=(9, 5))

    category_data.plot(kind="bar")

    plt.title("Category-wise Expenses")
    plt.xlabel("Category")
    plt.ylabel("Amount")
    plt.xticks(rotation=30)
    plt.tight_layout()

    plt.savefig(IMAGE_DIR / "category_chart.png")
    plt.close()


def create_monthly_chart(monthly_data):
    plt.figure(figsize=(9, 5))

    monthly_data.plot(
        kind="line",
        marker="o"
    )

    plt.title("Monthly Expense Trend")
    plt.xlabel("Month")
    plt.ylabel("Amount")
    plt.xticks(rotation=30)
    plt.tight_layout()

    plt.savefig(IMAGE_DIR / "monthly_trend.png")
    plt.close()


def create_payment_chart(payment_data):
    plt.figure(figsize=(7, 7))

    payment_data.plot(
        kind="pie",
        autopct="%1.1f%%"
    )

    plt.title("Payment Method Distribution")
    plt.ylabel("")
    plt.tight_layout()

    plt.savefig(IMAGE_DIR / "payment_method_chart.png")
    plt.close()


def create_daily_chart(daily_data):
    plt.figure(figsize=(10, 5))

    plt.plot(
        daily_data["Date"],
        daily_data["Amount"],
        marker="."
    )

    plt.title("Daily Spending Trend")
    plt.xlabel("Date")
    plt.ylabel("Amount")
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig(IMAGE_DIR / "daily_spending_trend.png")
    plt.close()


def generate_financial_report(
    df, category_data, monthly_data, payment_data
):
    total = df["Amount"].sum()
    average = df["Amount"].mean()
    highest = category_data.idxmax()
    highest_amount = category_data.max()

    report = f"""
PERSONAL EXPENSE TRACKER
FINANCIAL ANALYSIS REPORT
================================

Total Transactions: {len(df)}
Total Expenses: Rs. {total:.2f}
Average Transaction: Rs. {average:.2f}

Highest Spending Category:
{highest} - Rs. {highest_amount:.2f}

Category-wise Expenses:
{category_data.to_string()}

Monthly Expenses:
{monthly_data.to_string()}

Payment Method Analysis:
{payment_data.to_string()}

================================
Report Generated: {datetime.now()}
"""

    report_path = REPORT_DIR / "financial_report.txt"

    with open(report_path, "w", encoding="utf-8") as file:
        file.write(report)

    return report


def main():
    print("\nPERSONAL EXPENSE TRACKER")
    print("=" * 40)

    create_folders()

    df = create_sample_dataset()
    df = clean_expense_data(df)

    category_data = analyze_category_expenses(df)
    monthly_data = analyze_monthly_expenses(df)
    payment_data = analyze_payment_methods(df)
    daily_data = analyze_daily_spending(df)

    create_category_chart(category_data)
    create_monthly_chart(monthly_data)
    create_payment_chart(payment_data)
    create_daily_chart(daily_data)

    report = generate_financial_report(
        df,
        category_data,
        monthly_data,
        payment_data
    )

    print("\nANALYSIS COMPLETED")
    print("=" * 40)
    print(f"Total Expenses: Rs. {df['Amount'].sum():.2f}")
    print(f"Total Transactions: {len(df)}")
    print(f"Highest Spending Category: {category_data.idxmax()}")

    print("\nGenerated Files:")
    print("- Data: data/sample_expenses.csv")
    print("- Analysis: outputs/")
    print("- Charts: images/")
    print("- Report: reports/financial_report.txt")

    print("\nProject completed successfully!")


if __name__ == "__main__":
    main()
  
