"""
Add comprehensive OJAS e-commerce Q&A knowledge base to the chatbot.
This adds 60+ frequently asked questions about products, safety, delivery, etc.
"""
import json
from pathlib import Path

# Paths
DATA_DIR = Path(__file__).parent / "app" / "data"
MANUAL_KB = DATA_DIR / "manual_knowledge.json"
COMPREHENSIVE_KB = Path(__file__).parent / "OJAS-COMPREHENSIVE-KB.json"
BACKUP_FILE = DATA_DIR / "manual_knowledge_backup_comprehensive.json"

def main():
    print("=" * 70)
    print("  Adding Comprehensive OJAS E-commerce Knowledge Base")
    print("=" * 70)
    print()
    
    # Load existing knowledge base
    print(f"📂 Loading current knowledge base...")
    with open(MANUAL_KB, "r", encoding="utf-8") as f:
        existing_data = json.load(f)
    print(f"   ✓ Current entries: {len(existing_data)}")
    
    # Create backup
    print(f"\n💾 Creating backup...")
    with open(BACKUP_FILE, "w", encoding="utf-8") as f:
        json.dump(existing_data, f, indent=2, ensure_ascii=False)
    print(f"   ✓ Backup saved: {BACKUP_FILE}")
    
    # Load comprehensive KB
    print(f"\n📦 Loading comprehensive Q&A knowledge...")
    with open(COMPREHENSIVE_KB, "r", encoding="utf-8") as f:
        comprehensive_data = json.load(f)
    print(f"   ✓ New entries to add: {len(comprehensive_data)}")
    
    # Show what's being added
    print(f"\n📋 New categories being added:")
    categories = set()
    for entry in comprehensive_data:
        topic = entry.get("topic", "")
        if topic:
            category = topic.split(" - ")[0] if " - " in topic else topic
            categories.add(category[:40])
    
    for i, cat in enumerate(sorted(categories)[:15], 1):
        print(f"   {i}. {cat}")
    if len(categories) > 15:
        print(f"   ... and {len(categories) - 15} more")
    
    # Remove old entries with same IDs (avoid duplicates)
    print(f"\n🔄 Checking for duplicate IDs...")
    new_ids = {entry["id"] for entry in comprehensive_data}
    cleaned_data = [
        entry for entry in existing_data
        if entry.get("id") not in new_ids
    ]
    removed_count = len(existing_data) - len(cleaned_data)
    if removed_count > 0:
        print(f"   ✓ Removed {removed_count} old entries (to be replaced)")
    else:
        print(f"   ℹ No duplicates found")
    
    # Merge
    print(f"\n➕ Merging knowledge bases...")
    merged_data = cleaned_data + comprehensive_data
    print(f"   ✓ Total entries now: {len(merged_data)}")
    
    # Save
    print(f"\n💾 Saving updated knowledge base...")
    with open(MANUAL_KB, "w", encoding="utf-8") as f:
        json.dump(merged_data, f, indent=2, ensure_ascii=False)
    print(f"   ✓ Saved to: {MANUAL_KB}")
    
    print("\n" + "=" * 70)
    print("  ✅ Comprehensive Knowledge Base Added Successfully!")
    print("=" * 70)
    print()
    print("Summary:")
    print(f"  • Previous entries: {len(existing_data)}")
    print(f"  • Added: {len(comprehensive_data)}")
    print(f"  • Replaced: {removed_count}")
    print(f"  • Total now: {len(merged_data)}")
    print()
    print("Your chatbot can now answer:")
    print("  ✓ All product questions (honey, immunity, wellness)")
    print("  ✓ Safety & suitability (pregnancy, children, elderly)")
    print("  ✓ Usage & dosage instructions")
    print("  ✓ Wedding hamper customization")
    print("  ✓ Bulk & corporate gifting")
    print("  ✓ Delivery & tracking")
    print("  ✓ Pricing & offers")
    print("  ✓ And 60+ more FAQ categories!")
    print()
    print("🧪 Test it with questions like:")
    print("  • 'Is honey safe for children?'")
    print("  • 'How do I take immunity booster?'")
    print("  • 'Can pregnant women use your products?'")
    print("  • 'I need 100 wedding hampers, can you customize?'")
    print("  • 'What are bulk discounts?'")
    print("  • 'Do you deliver to my city?'")
    print()
    print("If server running with --reload, changes are live now!")
    print("Otherwise, restart: backend-python\\START-SERVER.bat")
    print()

if __name__ == "__main__":
    main()
