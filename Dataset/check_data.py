
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

for filename in ["news.csv", "stock_prices.csv"]:
    filepath = DATA_DIR / filename

    print("\n" + "=" * 60)
    print("FILE:", filename)
    print("=" * 60)

    if not filepath.exists():
        print("File not found:", filepath)
        continue

    df = pd.read_csv(filepath)

    print("Rows:", len(df))
    print("Columns:", list(df.columns))
    print("\nFirst 5 rows:")
    print(df.head().to_string(index=False))

    print("\nMissing values:")
    print(df.isnull().sum().to_string())

    print("\nDuplicate rows:", df.duplicated().sum())
