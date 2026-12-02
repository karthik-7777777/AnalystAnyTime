
import pandas as pd
from app.services.cleaner import clean_dataset

df = pd.DataFrame({
    "salary": ["100", "200", "unknown", None],
    "employee": ["A", "B", "C", "D"]
})

for strategy in ["keep", "coerce", "skip_column"]:
    cleaned_df, report = clean_dataset(
        df,
        fill_numeric_missing=True,
        invalid_numeric_values=strategy
    )

    print(f"\nStrategy: {strategy}")
    print(cleaned_df)
    print(report["invalid_values_handled"])
