from collections import Counter, defaultdict
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def aggregate(df):
    trend = defaultdict(Counter)
    if 'at' not in df.columns:
        raise ValueError("Input dataframe missing 'at' column")
    if 'topics_final' not in df.columns:
        # nothing to aggregate
        return pd.DataFrame()

    for _, row in df.iterrows():
        at_val = row.get('at')
        if pd.isna(at_val):
            continue
        try:
            date = pd.to_datetime(at_val).date()
        except Exception:
            continue
        topics = row.get('topics_final') or []
        if not topics:
            # ensure every review counts at least once
            topics = ["General Feedback"]
        for topic in topics:
            if isinstance(topic, str) and topic:
                trend[topic][date] += 1

    if not trend:
        return pd.DataFrame()

    trend_df = pd.DataFrame(trend).T.fillna(0).astype(int)
    # ensure columns sorted by date
    trend_df = trend_df.sort_index(axis=1)

    # Keep ALL days - no restriction to 31 days
    if not trend_df.empty:
        # Add trend indicators
        trend_df = _add_trend_indicators(trend_df)

    return trend_df

def _add_trend_indicators(trend_df):
    """Add trend indicators to help identify emerging and declining topics"""
    trend_df = trend_df.copy()
    
    # Calculate trend direction and strength
    for topic in trend_df.index:
        values = trend_df.loc[topic].values
        if len(values) < 7:  # Need at least a week of data
            continue
            
        # Simple trend calculation: compare first half vs second half
        mid_point = len(values) // 2
        first_half_avg = np.mean(values[:mid_point])
        second_half_avg = np.mean(values[mid_point:])
        
        # Calculate trend strength
        if first_half_avg == 0:
            trend_strength = 100 if second_half_avg > 0 else 0
        else:
            trend_strength = ((second_half_avg - first_half_avg) / first_half_avg) * 100
        
        # Add trend metadata
        trend_df.loc[topic, 'trend_direction'] = 'rising' if trend_strength > 20 else 'declining' if trend_strength < -20 else 'stable'
        trend_df.loc[topic, 'trend_strength'] = round(trend_strength, 1) if not np.isnan(trend_strength) else 0.0
        trend_df.loc[topic, 'total_mentions'] = sum(values) if not np.isnan(sum(values)) else 0
    
    return trend_df
