import pandas as pd
import numpy as np

def ingest_reviews(path: str) -> pd.DataFrame:
    """Load and prepare review data with date grouping"""
    df = pd.read_csv(path)
    print(f"📊 Loaded {len(df)} reviews from {path}")
    
    # Convert date column
    df["at"] = pd.to_datetime(df["at"])
    df["date"] = df["at"].dt.date
    
    # Filter from June 2024 till date
    # df = df[df['at'] >= '2024-06-01']
    print(f"📅 Filtered to {len(df)} reviews from June 2024 onwards")
    
    # Group by date for batch processing
    grouped = df.groupby(df["at"].dt.strftime("%Y-%m-%d"))["content"].apply(list).to_dict()
    print(f"📅 Found reviews across {len(grouped)} dates")
    
    # Add grouped data as metadata
    df['date_str'] = df["at"].dt.strftime("%Y-%m-%d")
    print(df.head())
    
    return df
