"""Convert scraped_knowledge.json to auto_knowledge.json with proper format."""
import json
from pathlib import Path

data_dir = Path(__file__).parent / "app" / "data"
scraped_file = data_dir / "scraped_knowledge.json"
auto_file = data_dir / "auto_knowledge.json"

# Read scraped data
with open(scraped_file, 'r', encoding='utf-8') as f:
    scraped_data = json.load(f)

# Convert to auto format
auto_entries = []
for item in scraped_data:
    # Extract keywords from text
    text = item.get('text', '')
    words = text.lower().split()
    # Simple keyword extraction - take first 8 significant words
    keywords = [w for w in words if len(w) > 3][:8]
    
    # Determine topic from first part of text
    topic = text.split('.')[0][:50] if text else "Product"
    
    # Convert image_url to image object
    image = None
    if item.get('image_url'):
        image = {
            "url": item['image_url'],
            "alt": topic
        }
    
    entry = {
        "id": item.get('id', 'auto-unknown'),
        "topic": topic,
        "keywords": keywords,
        "content": text,
        "image": image,
        "source_url": item.get('source_url')
    }
    auto_entries.append(entry)

# Save as auto_knowledge.json
with open(auto_file, 'w', encoding='utf-8') as f:
    json.dump(auto_entries, f, indent=2, ensure_ascii=False)

print(f"✅ Converted {len(auto_entries)} entries from scraped_knowledge.json to auto_knowledge.json")
