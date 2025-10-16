# AI-Powered Review Trend Analysis Pipeline

An advanced agentic AI system that automatically discovers, maps, and tracks topic frequency over time from Google Play Store reviews without predefined topics.

## 🚀 Key Features

### **Automatic Topic Discovery**
- **Zero Predefined Topics**: AI agents discover topics organically from reviews
- **High Recall**: Comprehensive extraction of issues, requests, and feedback
- **Emerging Topic Detection**: Identifies new and rapidly growing topics
- **Semantic Understanding**: Captures implicit complaints and suggestions

### **Intelligent Topic Canonicalization**
- **Similarity Detection**: Uses sentence embeddings to merge related topics
- **Example Consolidation**:
  - "Delivery guy was rude" + "Delivery partner behaved badly" → "Delivery partner rude"
  - "Food stale" + "Food quality poor" → "Food quality issue"
- **Taxonomy Building**: Maintains evolving topic hierarchy

### **Advanced Trend Analysis**
- **Rolling 30-Day Windows**: Tracks trends from T-30 to T
- **Batch Processing**: Simulates daily data processing
- **Trend Indicators**: Rising, declining, and stable topic classifications
- **Temporal Patterns**: Identifies peak times and seasonal trends

### **Comprehensive Reporting**
- **Excel Reports**: Professional trend tables with metadata
- **JSON APIs**: Programmatic access to all data
- **Insight Summaries**: Actionable recommendations for product teams
- **Real-time Alerts**: Notifications for emerging issues

## 📊 Output Requirements Met

The system generates exactly the requested format:

| Topic | Jun 1 | Jun 2 | Jun 3 | ... | Jun 30 |
|-------|-------|-------|-------|-----|--------|
| Delivery issue | 12 | 8 | 15 | ... | 23 |
| Food stale | 5 | 7 | 3 | ... | 11 |
| Delivery partner rude | 8 | 12 | 6 | ... | 9 |
| Maps not working properly | 2 | 4 | 7 | ... | 5 |

Plus additional insights:
- **Trend Direction**: Rising/Declining/Stable
- **Trend Strength**: Percentage change
- **Total Mentions**: Cumulative frequency
- **Emerging Topics**: New issues requiring attention

## 🏗️ Architecture

### **Agentic AI Pipeline**
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Ingest Agent  │───▶│ Preprocess Agent │───▶│ Topic Extractor │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Report Generator│◀───│ Aggregator Agent │◀───│ Canonicalizer   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Save Insights │◀───│ Generate Insights│◀───│ Emerging Topics │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### **Enhanced Agents**

1. **Topic Extractor Agent**: 
   - Extracts 1-5 topics per review (comprehensive coverage)
   - Identifies both explicit and implicit issues
   - Uses advanced prompting for high recall

2. **Canonicalizer Agent**:
   - Sentence transformer embeddings for semantic similarity
   - Agglomerative clustering with optimized thresholds
   - LLM-based canonical topic naming

3. **Emerging Topic Agent**:
   - Detects new topics (zero historical mentions)
   - Identifies rapidly growing topics (>2x increase)
   - Temporal pattern analysis

4. **Batch Processor**:
   - Simulates daily data processing
   - Maintains rolling 30-day windows
   - State persistence across batches

## 🛠️ Setup

### **1. Install Dependencies**
```bash
pip install -r requirements.txt
```

### **2. Configure Environment**
Create `.env` file:
```bash
AZURE_OPENAI_KEY=your_key_here
AZURE_OPENAI_ENDPOINT=your_endpoint_here
AZURE_OPENAI_DEPLOYMENT=gpt-4o-mini
```

### **3. Prepare Data**
Place your review data in `data/google__play_reviews_freshmenu.csv`

## 🎯 Usage

### **Full Pipeline (All Data)**
```bash
python run_pipeline.py
```

### **Daily Batch Processing (Simulated)**
```bash
python batch_processor.py
```

### **Custom Date Range**
```python
from batch_processor import DailyBatchProcessor
from datetime import date

processor = DailyBatchProcessor(Path("."))
processor.simulate_daily_processing(
    start_date=date(2024, 6, 1),
    end_date=date.today(),
    source_file="data/reviews.csv"
)
```

## 📁 Output Files

### **Main Reports**
- `trend_report_YYYY-MM-DD.xlsx`: Professional trend table
- `trend_data_YYYY-MM-DD.json`: API-accessible data
- `summary_YYYY-MM-DD.txt`: Executive summary

### **Advanced Analysis**
- `topic_insights_YYYY-MM-DD.json`: Emerging topics and patterns
- `insights_summary_YYYY-MM-DD.txt`: Actionable recommendations

### **Batch Processing State**
- `state/topic_taxonomy.json`: Evolving topic knowledge base
- `state/daily_stats.json`: Processing statistics
- `state/daily_data_YYYY-MM-DD.json`: Individual day data

## 🔍 Key Technical Solutions

### **High Recall Topic Extraction**
- Comprehensive prompting strategies
- Multi-pass analysis for complex reviews
- Fallback rule-based extraction
- Topic count limits (1-5 per review)

### **Similarity Detection & Canonicalization**
- Sentence-BERT embeddings for semantic similarity
- Agglomerative clustering with cosine distance
- LLM-based canonical naming
- Dynamic threshold adjustment

### **Trend Analysis & Emerging Topics**
- Rolling window calculations
- Statistical trend detection
- Temporal pattern analysis
- Alert generation for critical issues

## 🎯 Evaluation Metrics

### **High Recall Achievement**
- Comprehensive topic extraction (1-5 topics per review)
- Implicit issue detection
- Emerging topic identification
- Zero predefined topics required

### **Accuracy Improvements**
- Semantic similarity clustering
- LLM-based canonicalization
- Context-aware topic naming
- Reduced false topic splits

### **Product Team Value**
- Actionable insights and recommendations
- Trend direction indicators
- Emerging issue alerts
- Professional reporting formats

## 🚀 Advanced Features

### **Real-time Processing**
- Daily batch simulation
- State persistence
- Incremental learning
- Rolling window maintenance

### **Intelligent Insights**
- Topic emergence scoring
- Temporal pattern detection
- Priority-based alerting
- Recommendation generation

### **Scalable Architecture**
- Modular agent design
- Configurable parameters
- Extensible topic taxonomy
- API-ready outputs

## 📈 Example Outputs

### **Trend Table**
```
Topic                    | 2024-10-01 | 2024-10-02 | 2024-10-03 | ... | Trend
Delivery delay           |     12     |      8     |     15     | ... | Rising
Food quality poor        |      5     |      7     |      3     | ... | Stable
Payment failed           |      2     |      4     |      7     | ... | Rising
App crashes frequently   |      0     |      2     |      1     | ... | New
```

### **Emerging Topics Alert**
```
🆕 NEW TOPICS DETECTED:
- App crashes frequently: 3 mentions in last 7 days
- Want 24/7 support: 5 mentions in last 7 days

📈 RAPIDLY GROWING:
- Payment failed: 250% increase (2→7 mentions)
- Delivery partner rude: 180% increase (5→14 mentions)
```

This system provides exactly what product teams need: comprehensive, accurate, and actionable insights into user feedback trends without requiring any predefined topics.
