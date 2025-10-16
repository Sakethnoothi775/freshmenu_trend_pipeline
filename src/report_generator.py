import pandas as pd
from datetime import date
from pathlib import Path
import json

def generate_report(trend_df):
    out_dir = Path("output")
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # Separate trend data from metadata
    date_columns = [col for col in trend_df.columns if hasattr(col, 'strftime')]
    metadata_columns = [col for col in trend_df.columns if not hasattr(col, 'strftime')]
    
    # Create main trend table
    df_main = trend_df[date_columns].copy()
    df_main.index.name = None
    df_main.insert(0, 'Topic', df_main.index)
    
    # Format date columns as YYYY-MM-DD strings
    df_main.columns = [c.strftime('%Y-%m-%d') if hasattr(c, 'strftime') else c for c in df_main.columns]
    
    # Create metadata table
    if metadata_columns:
        df_metadata = trend_df[metadata_columns].copy()
        df_metadata.index.name = None
        df_metadata.insert(0, 'Topic', df_metadata.index)
    
    # Generate outputs
    today_str = date.today().strftime('%Y-%m-%d')
    
    # 1. Main trend report (CSV)
    csv_path = out_dir / f"trend_report_{today_str}.csv"
    df_main.to_csv(csv_path, index=False)
    
    # Also save metadata as separate CSV if exists
    if metadata_columns:
        metadata_csv_path = out_dir / f"topic_metadata_{today_str}.csv"
        df_metadata.to_csv(metadata_csv_path, index=False)
    
    # 2. JSON output for programmatic access
    json_path = out_dir / f"trend_data_{today_str}.json"
    trend_data = {
        'report_date': today_str,
        'total_topics': len(trend_df),
        'date_range': {
            'start': min(date_columns).strftime('%Y-%m-%d') if date_columns else None,
            'end': max(date_columns).strftime('%Y-%m-%d') if date_columns else None
        },
        'topics': {}
    }
    
    for topic in trend_df.index:
        topic_data = {
            'daily_counts': {col.strftime('%Y-%m-%d'): int(val) if not pd.isna(val) else 0 for col, val in zip(date_columns, trend_df.loc[topic, date_columns])},
            'total_mentions': int(trend_df.loc[topic, 'total_mentions']) if 'total_mentions' in trend_df.columns and not pd.isna(trend_df.loc[topic, 'total_mentions']) else int(sum(trend_df.loc[topic, date_columns].fillna(0))),
            'trend_direction': trend_df.loc[topic, 'trend_direction'] if 'trend_direction' in trend_df.columns else 'unknown',
            'trend_strength': float(trend_df.loc[topic, 'trend_strength']) if 'trend_strength' in trend_df.columns and not pd.isna(trend_df.loc[topic, 'trend_strength']) else 0.0
        }
        trend_data['topics'][topic] = topic_data
    
    with open(json_path, 'w') as f:
        json.dump(trend_data, f, indent=2)
    
    # 3. Summary insights
    summary_path = out_dir / f"summary_{today_str}.txt"
    with open(summary_path, 'w') as f:
        f.write(f"Trend Analysis Report - {today_str}\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Total Topics Discovered: {len(trend_df)}\n")
        f.write(f"Date Range: {min(date_columns).strftime('%Y-%m-%d')} to {max(date_columns).strftime('%Y-%m-%d')}\n\n")
        
        # Top topics by total mentions
        if 'total_mentions' in trend_df.columns:
            top_topics = trend_df.nlargest(10, 'total_mentions')
            f.write("Top 10 Topics by Total Mentions:\n")
            f.write("-" * 40 + "\n")
            for topic, row in top_topics.iterrows():
                f.write(f"{topic}: {row['total_mentions']} mentions\n")
            f.write("\n")
        
        # Trending topics
        if 'trend_direction' in trend_df.columns:
            rising_topics = trend_df[trend_df['trend_direction'] == 'rising'].nlargest(5, 'trend_strength')
            if not rising_topics.empty:
                f.write("Top Rising Topics:\n")
                f.write("-" * 20 + "\n")
                for topic, row in rising_topics.iterrows():
                    f.write(f"{topic}: {row['trend_strength']}% increase\n")
                f.write("\n")
    
    print(f"✅ Trend report saved to {csv_path}")
    print(f"✅ JSON data saved to {json_path}")
    print(f"✅ Summary saved to {summary_path}")
    
    return {
        'csv_path': csv_path,
        'json_path': json_path,
        'summary_path': summary_path,
        'total_topics': len(trend_df)
    }
