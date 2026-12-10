"""
Script to add OJAS product catalog to the chatbot's knowledge base.
This will merge the new products with existing dental clinic information.
"""
import json
from pathlib import Path

# Paths
DATA_DIR = Path(__file__).parent / "app" / "data"
MANUAL_KB = DATA_DIR / "manual_knowledge.json"
UPDATE_FILE = Path(__file__).parent / "UPDATE-PRODUCTS.json"
BACKUP_FILE = DATA_DIR / "manual_knowledge_backup.json"

def main():
    print("=" * 60)
    print("  OJAS Product Catalog Updater")
    print("=" * 60)
    print()
    
    # Load existing knowledge base
    print(f"📂 Loading existing knowledge base from: {MANUAL_KB}")
    with open(MANUAL_KB, "r", encoding="utf-8") as f:
        existing_data = json.load(f)
    print(f"   ✓ Found {len(existing_data)} existing entries")
    
    # Create backup
    print(f"\n💾 Creating backup at: {BACKUP_FILE}")
    with open(BACKUP_FILE, "w", encoding="utf-8") as f:
        json.dump(existing_data, f, indent=2, ensure_ascii=False)
    print("   ✓ Backup created")
    
    # Load new products
    print(f"\n📦 Loading new product data from: {UPDATE_FILE}")
    with open(UPDATE_FILE, "r", encoding="utf-8") as f:
        new_products = json.load(f)
    print(f"   ✓ Found {len(new_products)} new product entries")
    
    # Remove old product entries (if any exist)
    print("\n🔄 Removing old product entries (if any)...")
    cleaned_data = [
        entry for entry in existing_data
        if not entry.get("id", "").startswith("product-") and
           not entry.get("id", "").startswith("gift-") and
           not entry.get("id", "").startswith("wedding-") and
           entry.get("id") not in ["ojas-overview", "honey-varieties", "product-prices"]
    ]
    removed_count = len(existing_data) - len(cleaned_data)
    if removed_count > 0:
        print(f"   ✓ Removed {removed_count} old product entries")
    else:
        print("   ℹ No old product entries found")
    
    # Merge with new products
    print("\n➕ Merging new products...")
    merged_data = cleaned_data + new_products
    print(f"   ✓ Total entries: {len(merged_data)}")
    
    # Save updated knowledge base
    print(f"\n💾 Saving updated knowledge base to: {MANUAL_KB}")
    with open(MANUAL_KB, "w", encoding="utf-8") as f:
        json.dump(merged_data, f, indent=2, ensure_ascii=False)
    print("   ✓ Knowledge base updated successfully!")
    
    print("\n" + "=" * 60)
    print("  ✅ Update Complete!")
    print("=" * 60)
    print()
    print("Summary:")
    print(f"  • Old entries: {len(existing_data)}")
    print(f"  • Removed: {removed_count}")
    print(f"  • Added: {len(new_products)}")
    print(f"  • Total now: {len(merged_data)}")
    print()
    print("The chatbot will now answer questions about OJAS products!")
    print()
    print("Try asking:")
    print("  - What honey varieties do you have?")
    print("  - Tell me about Kesar Honey")
    print("  - Do you have gift hampers?")
    print("  - What is the price of Immunity Booster?")
    print("  - Show me wedding gifts")
    print()
    print("If server is running with --reload, changes are automatic!")
    print("Otherwise, restart the server to see the changes.")
    print()

if __name__ == "__main__":
    main()
