import re
import pandas as pd

def clean_text(text):
    if pd.isna(text) or not isinstance(text, str):
        return ""
    
    # Convert to lowercase but preserve important phrases
    text = text.lower()
    
    # Remove URLs
    text = re.sub(r"http\S+", "", text)
    
    # Preserve important punctuation for phrase detection
    # Replace multiple punctuation with single space, but keep some for context
    text = re.sub(r"[^\w\s\-']", " ", text)
    
    # Clean up whitespace
    text = re.sub(r"\s+", " ", text).strip()
    
    return text

def preprocess(df):
    df['clean_text'] = df['content'].apply(clean_text)
    return df
