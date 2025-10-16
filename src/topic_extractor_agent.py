from openai import AzureOpenAI
import os, json, re
from typing import List
from dotenv import load_dotenv

load_dotenv()

SYSTEM_INSTRUCTIONS = (
    "You are an expert at analyzing app reviews to identify emerging topics and trends. "
    "Your goal is to discover and extract ALL relevant topics from reviews without missing any important issues, requests, or feedback. "
    
    "Instructions:"
    "1. Extract 1-5 distinct topics per review (more if the review covers multiple issues)"
    "2. Each topic should be 2-8 words describing the specific issue/request/feedback"
    "3. Be comprehensive - don't miss subtle complaints or requests"
    "4. Include both explicit and implicit topics"
    "5. Focus on actionable insights that product teams would care about"
    "6. Examples: 'Delivery delay', 'Food quality poor', 'App crashes frequently', 'Want 24/7 support', 'Payment failed'"
    
    "Return ONLY a valid JSON array of topic strings."
)


def _safe_parse_topics(text: str) -> List[str]:
    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            # keep only short non-empty strings
            cleaned = [t.strip() for t in parsed if isinstance(t, str) and t.strip()]
            # cap to 5 items for comprehensive coverage
            return cleaned[:5]
    except Exception:
        pass
    return []


def extract_topics(df):
    api_key = os.getenv("AZURE_OPENAI_KEY")
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    if not api_key or not endpoint:
        print("⚠️ AZURE_OPENAI_KEY or AZURE_OPENAI_ENDPOINT not set. Using enhanced rule-based topic extraction.")
        # Don't return empty topics - use enhanced fallback instead

    client = None
    if api_key and endpoint:
        try:
            client = AzureOpenAI(
                api_key=api_key,
                azure_endpoint=endpoint,
                api_version="2024-02-01",
            )
        except Exception as e:
            print(f"⚠️ Failed to initialize AzureOpenAI client: {e}. Using rule-based extraction.")
            client = None

    topics_all: List[List[str]] = []
    for _, row in df.iterrows():
        review_text = str(row.get('clean_text', '') or '')
        if not review_text:
            topics_all.append([])
            continue

        user_prompt = (
            "Analyze this app review comprehensively and extract ALL relevant topics covering issues, requests, complaints, suggestions, and feedback. "
            "Be thorough - don't miss any important points the user is making. "
            "Each topic should be a concise phrase (2-8 words) that captures the essence of the issue or request.\n\n"
            f"Review: \"{review_text}\"\n\n"
            "Extract topics and return ONLY a JSON array of strings."
        )

        topics: List[str] = []
        if client is not None:
            try:
                response = client.chat.completions.create(
                    model=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini"),
                    messages=[
                        {"role": "system", "content": SYSTEM_INSTRUCTIONS},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0,
                )
                content = response.choices[0].message.content if response and response.choices else "[]"
                topics = _safe_parse_topics(content)
            except Exception as e:
                print(f"⚠️ Topic extraction error: {e}")
                # Fall through to rule-based extraction
        
        # Use rule-based extraction if no client or if AI extraction failed
        if not topics:
            review_lower = review_text.lower()
            fallback: List[str] = []
            
            # Delivery issues
            if any(w in review_lower for w in ["not delivered", "not receive", "didn't receive", "not arrived", "delivery boy not available"]):
                fallback.append("Order not delivered")
            elif any(w in review_lower for w in ["late", "delay", "delayed", "hours", "time", "hour late", "beyond estimated"]):
                fallback.append("Delivery delay")
            elif any(w in review_lower for w in ["wrong location", "wrong address", "delivered to wrong"]):
                fallback.append("Wrong delivery location")
            
            # Order issues
            if any(w in review_lower for w in ["cancel", "canceled", "cancelled", "cancelled last min", "order got cancelled"]):
                fallback.append("Order cancelled")
            elif any(w in review_lower for w in ["out of stock", "shows out of stock", "unable to order"]):
                fallback.append("Items out of stock")
            
            # Payment and refund issues
            if any(w in review_lower for w in ["refund", "money", "freshmoney", "waiting for refund", "no refund"]):
                fallback.append("Refund issues")
            elif any(w in review_lower for w in ["took money", "fraud", "payment", "paid"]):
                fallback.append("Payment problems")
            
            # Delivery partner issues
            if any(w in review_lower for w in ["rude", "impolite", "behaved", "badly", "refused", "delivery boy", "delivery partner"]):
                fallback.append("Delivery partner issues")
            elif any(w in review_lower for w in ["not respond", "no response", "tried calling", "multiple times"]):
                fallback.append("Delivery partner unresponsive")
            
            # Food quality
            if any(w in review_lower for w in ["cold", "stale", "spoiled", "bad food", "food quality", "disappointing"]):
                fallback.append("Food quality poor")
            
            # Customer support
            if any(w in review_lower for w in ["support", "helpline", "call", "email", "contact", "customer care", "customer service", "no reply"]):
                fallback.append("Customer support poor")
            elif any(w in review_lower for w in ["no communication", "no update", "don't know whom to contact"]):
                fallback.append("No communication")
            
            # App functionality
            if any(w in review_lower for w in ["app", "interface", "application", "platform"]):
                if any(w in review_lower for w in ["lacks", "not provide", "no direct", "feature"]):
                    fallback.append("App missing features")
                elif any(w in review_lower for w in ["crashes", "not working", "bugs"]):
                    fallback.append("App technical issues")
            
            # Service quality
            if any(w in review_lower for w in ["bad service", "waste service", "disappointing service", "bad experience"]):
                fallback.append("Poor service quality")
            elif any(w in review_lower for w in ["first time", "never order", "don't order"]):
                fallback.append("First-time user issues")
            
            # General complaints
            if any(w in review_lower for w in ["not good", "very bad", "worst", "terrible", "horrible"]):
                fallback.append("General dissatisfaction")
            
            topics = list(dict.fromkeys(fallback))[:5]  # Allow up to 5 topics

        topics_all.append(topics)

    df['topics_raw'] = topics_all
    # Ensure at least one topic per review to keep downstream aggregation non-empty
    df['topics_raw'] = df['topics_raw'].apply(lambda lst: lst if (isinstance(lst, list) and len(lst) > 0) else ["General Feedback"])
    return df
