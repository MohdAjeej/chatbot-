"""
Test search functionality directly without API
"""
import sys
sys.path.insert(0, '.')

from app.retrieval.search import search_with_scores
import json

print("=" * 80)
print("TESTING SEARCH FUNCTIONALITY DIRECTLY")
print("=" * 80)

test_queries = [
    "kesar honey",
    "Tell me about kesar honey",
    "acacia honey",
    "honey products",
    "immunity booster",
    "aloe vera juice",
]

for query in test_queries:
    print(f"\nQuery: '{query}'")
    print("-" * 80)
    
    results = search_with_scores(query, top_n=3, min_score=2)
    
    if not results:
        print("❌ No results found")
        continue
    
    for entry, score in results:
        print(f"\nScore: {score}")
        print(f"ID: {entry.get('id', 'N/A')}")
        print(f"Topic: {entry.get('topic', 'N/A')}")
        print(f"Has Image: {'Yes' if entry.get('image') else 'No'}")
        
        if entry.get('image'):
            img = entry['image']
            if isinstance(img, dict):
                print(f"Image URL: {img.get('url', 'N/A')}")
                print(f"Image Alt: {img.get('alt', 'N/A')}")
            else:
                print(f"Image URL: {img}")

print("\n" + "=" * 80)
