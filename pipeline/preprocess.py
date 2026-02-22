import pandas as pd
import numpy as np


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and normalize raw inspection data.
    - Drop duplicates
    - Handle missing values
    - Normalize numeric columns
    - Standardize column names
    """
    # Standardize column names
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Drop fully empty rows
    df.dropna(how="all", inplace=True)

    # Drop duplicate rows
    df.drop_duplicates(inplace=True)

    # Fill missing numeric values with column median
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        median_val = df[col].median()
        df[col].fillna(median_val, inplace=True)

    # Fill missing string/categorical values with 'unknown'
    string_cols = df.select_dtypes(include=["object"]).columns
    for col in string_cols:
        df[col].fillna("unknown", inplace=True)

    # Remove obvious outliers using IQR on numeric columns
    for col in numeric_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 3 * IQR
        upper = Q3 + 3 * IQR
        df = df[(df[col] >= lower) & (df[col] <= upper)]

    df.reset_index(drop=True, inplace=True)
    return df
