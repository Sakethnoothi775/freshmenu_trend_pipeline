"""
Advanced Topic Discovery Agent
Identifies emerging topics and provides deeper insights into review patterns
"""
import pandas as pd
import numpy as np
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import re
from openai import AzureOpenAI
import os
from dotenv import load_dotenv

load_dotenv()

def discover_emerging_topics(df, lookback_days=7, min_emergence_threshold=3):
    """
    Identify topics that are emerging (new or rapidly growing)
    
    Args:
        df: DataFrame with 'at' and 'topics_final' columns
        lookback_days: Number of days to look back for comparison
        min_emergence_threshold: Minimum mentions in recent period to consider as emerging
    
    Returns:
        Dict with emerging topic analysis
    """
    if df.empty:
        return {}
    
    # Get date range
    df['date'] = pd.to_datetime(df['at']).dt.date
    max_date = df['date'].max()
    cutoff_date = max_date - timedelta(days=lookback_days)
    
    # Split data into recent and historical periods
    recent_df = df[df['date'] > cutoff_date]
    historical_df = df[df['date'] <= cutoff_date]
    
    # Count topics in each period
    recent_topics = Counter()
    historical_topics = Counter()
    
    for _, row in recent_df.iterrows():
        for topic in row.get('topics_final', []):
            if isinstance(topic, str) and topic.strip():
                recent_topics[topic] += 1
    
    for _, row in historical_df.iterrows():
        for topic in row.get('topics_final', []):
            if isinstance(topic, str) and topic.strip():
                historical_topics[topic] += 1
    
    # Identify emerging topics
    emerging_topics = {}
    for topic, recent_count in recent_topics.items():
        if recent_count >= min_emergence_threshold:
            historical_count = historical_topics.get(topic, 0)
            
            # Calculate emergence score
            if historical_count == 0:
                emergence_score = recent_count  # New topic
            else:
                emergence_score = recent_count / max(historical_count, 1)
            
            emerging_topics[topic] = {
                'recent_mentions': recent_count,
                'historical_mentions': historical_count,
                'emergence_score': round(emergence_score, 2),
                'is_new': historical_count == 0
            }
    
    # Sort by emergence score
    emerging_topics = dict(sorted(emerging_topics.items(), 
                                key=lambda x: x[1]['emergence_score'], 
                                reverse=True))
    
    return emerging_topics

def analyze_topic_patterns(df):
    """
    Analyze patterns in topic mentions across time periods
    """
    if df.empty:
        return {}
    
    df['date'] = pd.to_datetime(df['at']).dt.date
    df['hour'] = pd.to_datetime(df['at']).dt.hour
    df['day_of_week'] = pd.to_datetime(df['at']).dt.day_name()
    
    # Topic frequency analysis
    all_topics = []
    for _, row in df.iterrows():
        for topic in row.get('topics_final', []):
            if isinstance(topic, str) and topic.strip():
                all_topics.append(topic)
    
    topic_freq = Counter(all_topics)
    
    # Temporal patterns
    hourly_patterns = defaultdict(Counter)
    daily_patterns = defaultdict(Counter)
    
    for _, row in df.iterrows():
        hour = row['hour']
        day = row['day_of_week']
        for topic in row.get('topics_final', []):
            if isinstance(topic, str) and topic.strip():
                hourly_patterns[topic][hour] += 1
                daily_patterns[topic][day] += 1
    
    # Find peak times for each topic
    peak_patterns = {}
    for topic in topic_freq.keys():
        if topic in hourly_patterns:
            peak_hour = hourly_patterns[topic].most_common(1)[0]
            peak_day = daily_patterns[topic].most_common(1)[0]
            
            peak_patterns[topic] = {
                'peak_hour': peak_hour[0],
                'peak_hour_count': peak_hour[1],
                'peak_day': peak_day[0],
                'peak_day_count': peak_day[1],
                'total_mentions': topic_freq[topic]
            }
    
    return {
        'topic_frequency': dict(topic_freq),
        'temporal_patterns': peak_patterns
    }

def generate_topic_insights(emerging_topics, topic_patterns):
    """
    Generate actionable insights from topic analysis
    """
    insights = {
        'emerging_topics': emerging_topics,
        'recommendations': [],
        'alerts': []
    }
    
    # Analyze emerging topics
    new_topics = [topic for topic, data in emerging_topics.items() if data['is_new']]
    growing_topics = [topic for topic, data in emerging_topics.items() 
                     if not data['is_new'] and data['emergence_score'] > 2]
    
    if new_topics:
        insights['alerts'].append({
            'type': 'new_topic',
            'message': f"Found {len(new_topics)} new topics: {', '.join(new_topics[:5])}",
            'priority': 'high'
        })
        
        insights['recommendations'].append({
            'action': 'investigate_new_topics',
            'topics': new_topics[:5],
            'reason': 'New topics may indicate emerging issues or feature requests'
        })
    
    if growing_topics:
        insights['alerts'].append({
            'type': 'growing_topic',
            'message': f"Found {len(growing_topics)} rapidly growing topics",
            'priority': 'medium'
        })
        
        insights['recommendations'].append({
            'action': 'monitor_growing_topics',
            'topics': growing_topics[:5],
            'reason': 'Rapidly growing topics may require immediate attention'
        })
    
    # Analyze temporal patterns
    if 'temporal_patterns' in topic_patterns:
        high_frequency_topics = [
            topic for topic, data in topic_patterns['temporal_patterns'].items()
            if data['total_mentions'] > 10
        ]
        
        if high_frequency_topics:
            insights['recommendations'].append({
                'action': 'schedule_review',
                'topics': high_frequency_topics[:3],
                'reason': 'High-frequency topics require regular monitoring and potential action'
            })
    
    return insights

def save_insights(insights, output_dir="output"):
    """Save insights to files"""
    from pathlib import Path
    import json
    
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    today = datetime.now().strftime('%Y-%m-%d')
    
    # Save insights as JSON
    insights_path = output_path / f"topic_insights_{today}.json"
    with open(insights_path, 'w') as f:
        json.dump(insights, f, indent=2, default=str)
    
    # Save summary report
    summary_path = output_path / f"insights_summary_{today}.txt"
    with open(summary_path, 'w') as f:
        f.write(f"Topic Insights Report - {today}\n")
        f.write("=" * 50 + "\n\n")
        
        # Emerging topics
        if 'emerging_topics' in insights and insights['emerging_topics']:
            f.write("Emerging Topics:\n")
            f.write("-" * 20 + "\n")
            for topic, data in list(insights['emerging_topics'].items())[:10]:
                status = "NEW" if data['is_new'] else "GROWING"
                f.write(f"{topic} ({status}): {data['recent_mentions']} recent mentions\n")
            f.write("\n")
        
        # Alerts
        if 'alerts' in insights and insights['alerts']:
            f.write("Alerts:\n")
            f.write("-" * 10 + "\n")
            for alert in insights['alerts']:
                f.write(f"[{alert['priority'].upper()}] {alert['message']}\n")
            f.write("\n")
        
        # Recommendations
        if 'recommendations' in insights and insights['recommendations']:
            f.write("Recommendations:\n")
            f.write("-" * 15 + "\n")
            for i, rec in enumerate(insights['recommendations'], 1):
                f.write(f"{i}. {rec['action'].replace('_', ' ').title()}\n")
                f.write(f"   Reason: {rec['reason']}\n")
                if 'topics' in rec:
                    f.write(f"   Topics: {', '.join(rec['topics'])}\n")
                f.write("\n")
    
    print(f"✅ Topic insights saved to {insights_path}")
    print(f"✅ Insights summary saved to {summary_path}")
    
    return insights_path, summary_path
