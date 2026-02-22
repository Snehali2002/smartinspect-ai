import pandas as pd
import json
import io


def load_data(uploaded_file) -> pd.DataFrame:
    """
    Load inspection data from a CSV or JSON uploaded file.
    Returns a pandas DataFrame.
    """
    filename = uploaded_file.name.lower()

    if filename.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    elif filename.endswith(".json"):
        content = uploaded_file.read()
        data = json.loads(content)
        # Handle both list of records and dict formats
        if isinstance(data, list):
            df = pd.DataFrame(data)
        elif isinstance(data, dict):
            df = pd.DataFrame([data])
        else:
            raise ValueError("Unsupported JSON structure. Expected a list of records or a single object.")
    else:
        raise ValueError("Unsupported file type. Please upload a CSV or JSON file.")

    if df.empty:
        raise ValueError("Uploaded file is empty.")

    return df
