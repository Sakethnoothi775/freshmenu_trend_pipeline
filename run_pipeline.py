from src.ingest_agent import ingest_reviews
from src.preprocess_agent import preprocess
from src.topic_extractor_agent import extract_topics
from src.canonicalizer_agent import canonicalize
from src.aggregator_agent import aggregate
from src.report_generator import generate_report
from src.emerging_topic_agent import discover_emerging_topics, analyze_topic_patterns, generate_topic_insights, save_insights
from pathlib import Path


def main():
    base_dir = Path(__file__).parent
    data_path = r"C:\Users\Sakethnoothi\EAIFBase\Componentized\AI\BS_Templates\KM_And_Search\data\inputData\personal\pulse_news_analysis\google__play_reviews_freshmenu.csv"
    # if not data_path.exists():
    #     raise FileNotFoundError(f"Input CSV not found: {data_path}")

    print("🚀 Starting AI-powered topic discovery pipeline...")
    
    # Core pipeline
    print("📥 Ingesting reviews...")
    df = ingest_reviews(str(data_path))
    
    print("🔧 Preprocessing data...")
    df = preprocess(df)
    
    print("🧠 Extracting topics with AI...")
    df = extract_topics(df)
    
    print("🔄 Canonicalizing similar topics...")
    df = canonicalize(df)
    
    print("📊 Aggregating trends...")
    trend_df = aggregate(df)
    
    if not trend_df.empty:
        print("📋 Generating trend report...")
        report_files = generate_report(trend_df)
        print(f"✅ Generated {report_files['total_topics']} topics")
        
        # Advanced analysis
        print("🔍 Discovering emerging topics...")
        emerging_topics = discover_emerging_topics(df)
        
        print("📈 Analyzing topic patterns...")
        topic_patterns = analyze_topic_patterns(df)
        
        print("💡 Generating insights...")
        insights = generate_topic_insights(emerging_topics, topic_patterns)
        
        print("💾 Saving insights...")
        save_insights(insights)
        
        print("\n🎉 Pipeline completed successfully!")
        print(f"📁 Reports saved in: {base_dir / 'output'}")
        
        # Print summary
        if emerging_topics:
            print(f"\n🔍 Found {len(emerging_topics)} emerging topics")
            new_topics = [t for t, d in emerging_topics.items() if d['is_new']]
            if new_topics:
                print(f"🆕 New topics: {', '.join(new_topics[:3])}")
        
    else:
        print("⚠️ No trend data to report.")

if __name__ == "__main__":
    main()
