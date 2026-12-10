"""
Merge scraped website data with the knowledge base.
This adds the 198 items scraped from https://ihp.ind.in/ to the chatbot.
"""
import json
import re
from pathlib import Path

# Paths
DATA_DIR = Path(__file__).parent / "app" / "data"
MANUAL_KB = DATA_DIR / "manual_knowledge.json"
SCRAPED_KB = DATA_DIR / "scraped_knowledge.json"
BACKUP_FILE = DATA_DIR / "manual_knowledge_backup_scraped.json"

def clean_and_extract_keywords(text):
    """Extract meaningful keywords from text"""
    # Remove common words
    stopwords = {
        'the', 'and', 'for', 'with', 'off', 'add', 'buy', 'now', 'cart',
        'our', 'your', 'this', 'that', 'from', 'are', 'was', 'will',
        'can', 'all', 'you', 'more', 'about', 'have', 'has'
    }
    
    # Extract words
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    
    # Filter and get unique keywords
    keywords = []
    seen = set()
    for word in words:
        if word not in stopwords and word not in seen and len(keywords) < 10:
            keywords.append(word)
            seen.add(word)
    
    return keywords

def convert_scraped_to_knowledge(scraped_items):
    """Convert scraped items to knowledge base format"""
    knowledge_entries = []
    seen_texts = set()
    
    for item in scraped_items:
        text = item.get('text', '').strip()
        
        # Skip if too short or duplicate
        if len(text) < 30 or text in seen_texts:
            continue
        
        seen_texts.add(text)
        
        # Extract keywords
        keywords = clean_and_extract_keywords(text)
        
        # Create title from first few words
        title_words = text.split()[:8]
        title = ' '.join(title_words) + ('...' if len(title_words) >= 8 else '')
        
        # Build entry
        entry = {
            "id": item.get('id'),
            "topic": title,
            "keywords": keywords,
            "content": text[:800],  # Limit content length
            "image": None
        }
        
        # Add image if available
        if item.get('image_url'):
            entry["image"] = {
                "url": item['image_url'],
                "alt": title[:50]
            }
        
        knowledge_entries.append(entry)
    
    return knowledge_entries

def main():
    print("=" * 70)
    print("  Merging Scraped Website Data with Knowledge Base")
    print("=" * 70)
    print()
    
    # Load existing knowledge base
    print(f"📂 Loading current knowledge base...")
    with open(MANUAL_KB, "r", encoding="utf-8") as f:
        existing_data = json.load(f)
    print(f"   ✓ Current entries: {len(existing_data)}")
    
    # Load scraped data
    print(f"\n📦 Loading scraped website data...")
    try:
        with open(SCRAPED_KB, "r", encoding="utf-8") as f:
            scraped_data = json.load(f)
        print(f"   ✓ Scraped items: {len(scraped_data)}")
    except FileNotFoundError:
        print(f"   ✗ No scraped data found at: {SCRAPED_KB}")
        print(f"   Run 'python scrape_website.py' first!")
        return
    
    # Create backup
    print(f"\n💾 Creating backup...")
    with open(BACKUP_FILE, "w", encoding="utf-8") as f:
        json.dump(existing_data, f, indent=2, ensure_ascii=False)
    print(f"   ✓ Backup saved")
    
    # Convert scraped data
    print(f"\n🔄 Converting scraped data to knowledge format...")
    converted_entries = convert_scraped_to_knowledge(scraped_data)
    print(f"   ✓ Converted: {len(converted_entries)} usable entries")
    
    # Remove old scraped entries
    print(f"\n🗑️ Removing old scraped entries (if any)...")
    cleaned_data = [
        entry for entry in existing_data
        if not entry.get("id", "").startswith("scraped-")
    ]
    removed_count = len(existing_data) - len(cleaned_data)
    if removed_count > 0:
        print(f"   ✓ Removed {removed_count} old scraped entries")
    else:
        print(f"   ℹ No old scraped entries found")
    
    # Merge
    print(f"\n➕ Merging all knowledge...")
    merged_data = cleaned_data + converted_entries
    print(f"   ✓ Total entries now: {len(merged_data)}")
    
    # Save
    print(f"\n💾 Saving updated knowledge base...")
    with open(MANUAL_KB, "w", encoding="utf-8") as f:
        json.dump(merged_data, f, indent=2, ensure_ascii=False)
    print(f"   ✓ Saved successfully")
    
    print("\n" + "=" * 70)
    print("  ✅ Scraped Data Merged Successfully!")
    print("=" * 70)
    print()
    print("Summary:")
    print(f"  • Manual entries kept: {len(cleaned_data)}")
    print(f"  • Scraped entries added: {len(converted_entries)}")
    print(f"  • Old scraped removed: {removed_count}")
    print(f"  • Total knowledge base: {len(merged_data)}")
    print()
    print("Your chatbot now has:")
    print("  ✓ Product catalog (manual)")
    print("  ✓ E-commerce FAQs (manual)")
    print("  ✓ Live website content (scraped)")
    print()
    print("This gives the most comprehensive coverage!")
    print()
    print("If server running with --reload, changes are live now!")
    print()

if __name__ == "__main__":
    main()
