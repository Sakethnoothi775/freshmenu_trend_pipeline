from sentence_transformers import SentenceTransformer
from sklearn.cluster import AgglomerativeClustering
import numpy as np
import os
from typing import Dict, List
from openai import AzureOpenAI


def canonicalize(df):
    # Flatten topics and guard empties
    all_topics: List[str] = [t for sub in df.get('topics_raw', []) for t in (sub or []) if isinstance(t, str) and t.strip()]
    if not all_topics:
        df['topics_final'] = [[] for _ in range(len(df))]
        return df

    # Build embeddings safely
    try:
        model = SentenceTransformer('all-MiniLM-L6-v2')
        emb = model.encode(all_topics, normalize_embeddings=True)
    except Exception as e:
        print(f"⚠️ Embedding error: {e}. Falling back to identity mapping.")
        topic_map = {t: t.title() for t in all_topics}
        df['topics_final'] = df['topics_raw'].apply(lambda lst: [topic_map[t] for t in lst if t in topic_map])
        return df

    # Use more aggressive clustering to catch similar topics with different wording
    # Lower threshold = more clusters (less aggressive merging)
    # Higher threshold = fewer clusters (more aggressive merging)
    try:
        clustering = AgglomerativeClustering(
            n_clusters=None, distance_threshold=0.35, linkage='average', metric='cosine'
        )
    except TypeError:
        clustering = AgglomerativeClustering(
            n_clusters=None, distance_threshold=0.35, linkage='average', affinity='cosine'
        )

    try:
        clustering.fit(emb)
        labels = clustering.labels_
    except Exception as e:
        print(f"⚠️ Clustering error: {e}. Falling back to singletons.")
        labels = np.arange(len(all_topics))

    clusters: Dict[int, List[str]] = {}
    for idx, label in enumerate(labels):
        clusters.setdefault(int(label), []).append(all_topics[idx])

    # Optional Azure canonicalization; fall back gracefully
    api_key = os.getenv("AZURE_OPENAI_KEY")
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    client = None
    if api_key and endpoint:
        try:
            client = AzureOpenAI(api_key=api_key, azure_endpoint=endpoint, api_version="2024-02-01")
        except Exception as e:
            print(f"⚠️ Azure client init failed: {e}. Using first phrase as canonical.")

    canonical: Dict[int, str] = {}
    for cid, phrases in clusters.items():
        if not phrases:
            continue
        if client is None:
            canonical[cid] = phrases[0].title()
            continue
        prompt = (
            "These phrases represent the same underlying issue/topic but are worded differently. "
            "Create ONE concise canonical topic name (2-8 words) that best represents the common theme. "
            "Choose the most descriptive and actionable phrase that product teams would understand.\n\n"
            f"Similar phrases: {', '.join(phrases)}\n\n"
            "Canonical topic name:"
        )
        try:
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
            )
            canonical[cid] = (resp.choices[0].message.content or phrases[0]).strip().title()
        except Exception as e:
            print(f"⚠️ Canonicalization error: {e}. Using first phrase.")
            canonical[cid] = phrases[0].strip().title()

    topic_map = {}
    for phrase, label in zip(all_topics, labels):
        topic_map[phrase] = canonical.get(int(label), phrase.title())

    df['topics_final'] = df['topics_raw'].apply(lambda lst: [topic_map[t] for t in lst if t in topic_map])
    return df
