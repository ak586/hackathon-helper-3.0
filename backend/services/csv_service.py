import pandas as pd
from typing import Dict, Any, Tuple
import io
import math

def process_csv(file_content: bytes, filename: str) -> Tuple[bool, str, list]:
    try:
        df = pd.read_csv(io.BytesIO(file_content))
        
        if df.empty:
            return False, "CSV file is empty", []
            
        # Basic validation to see if it's actually reviews
        text_columns = []
        for col in df.columns:
            if df[col].dtype == object and df[col].str.len().mean() > 10:
                text_columns.append(col)
                
        if not text_columns:
            return False, "No valid text columns found in CSV", []
            
        # Take the most likely review column
        review_col = text_columns[0]
        
        # Clean data
        df = df.dropna(subset=[review_col])
        
        # Extract reviews (limit to first 1000 for demo token constraints, or batch them)
        reviews = df[review_col].head(100).tolist()
        
        return True, "Success", reviews
        
    except pd.errors.EmptyDataError:
        return False, "Empty CSV file", []
    except Exception as e:
        return False, f"Failed to parse CSV: {str(e)}", []

def generate_csv_summary(reviews: list) -> str:
    # We will pass this to the LLM
    text_content = "\n".join([f"- {r}" for r in reviews])
    return text_content
