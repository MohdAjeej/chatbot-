"""
Fix product image URLs to use actual scraped image URLs from scraped_knowledge.json
"""
import json
from pathlib import Path

# Product ID to actual image URL mapping from scraped data
PRODUCT_IMAGE_URLS = {
    "acacia-honey": "https://ihp.ind.in/assets/acacia%20honey%202-xdABbdAu.jpg",
    "ajwain-honey": "https://ihp.ind.in/assets/ajwain%20honey%202-Cd6m65Ct.jpg",
    "fennel-honey": "https://ihp.ind.in/assets/fennel%20honey%202-DRvwLu1Z.jpg",
    "jamun-honey": "https://ihp.ind.in/assets/jamun%20honey%202-B5GlU1zY.jpg",
    "kesar-honey": "https://ihp.ind.in/assets/kesar%20honey%202-DWxA3JAt.jpg",
    "multiflora-honey": "https://ihp.ind.in/assets/mutliflora%20honey-CCt-H1Nv.jpg",
    "breath-pure-lemon": "https://ihp.ind.in/assets/breath%20pure%20lemon-BnhVLv5a.jpg",
    "breath-pure-rose": "https://ihp.ind.in/assets/breath%20pure%20rose-Ok2AXsrP.jpg",
    "immunity-booster": "https://ihp.ind.in/assets/immunity%20booster-vxlLuwRb.jpg",
    "honey-gift-pack": "https://ihp.ind.in/assets/family%20pack-BddwScoU.jpeg",
    "aloe-vera-juice": "https://ihp.ind.in/assets/aloevera%20juice-CCHmSBhF.jpeg",
    "stevia-powder": "https://ihp.ind.in/assets/stevia%20powder-DvGWM5Ps.jpeg",
    "gift-himalayan-collection": "https://ihp.ind.in/assets/family%20pack-BddwScoU.jpeg",
    "wedding-gift-1": "https://ihp.ind.in/assets/wedding%20gift%201-DLnK3hFV.jpeg",
    "wedding-gift-2": "https://ihp.ind.in/assets/wedding%20gift%202-UEWYSqwK.jpeg",
}

# Blog image URLs
BLOG_IMAGE_URLS = {
    "aromatherapy-guide": "https://ihp.ind.in/assets/breath%20pure%20rose-Ok2AXsrP.jpg",
    "himalayan-honey-guide": "https://ihp.ind.in/assets/mutliflora%20honey-CCt-H1Nv.jpg",
    "stevia-vs-sugar": "https://ihp.ind.in/assets/stevia%20powder-DvGWM5Ps.jpeg",
    "aloe-vera-juice-guide": "https://ihp.ind.in/assets/aloevera%20juice-CCHmSBhF.jpeg",
    "plant-based-living-guide": "https://ihp.ind.in/assets/family%20pack-BddwScoU.jpeg",
}

def main():
    data_dir = Path(__file__).parent / "app" / "data"
    manual_kb_path = data_dir / "manual_knowledge.json"
    
    # Load knowledge base
    with open(manual_kb_path, "r", encoding="utf-8") as f:
        knowledge = json.load(f)
    
    # Update image URLs
    updated_count = 0
    for entry in knowledge:
        entry_id = entry["id"]
        
        # Update product images
        if entry_id.startswith("product-"):
            product_id = entry_id.replace("product-", "")
            if product_id in PRODUCT_IMAGE_URLS:
                entry["image"] = {
                    "url": PRODUCT_IMAGE_URLS[product_id],
                    "alt": entry["topic"]
                }
                updated_count += 1
                print(f"✅ Updated image for: {entry['topic']}")
        
        # Update blog images
        elif entry_id.startswith("blog-"):
            blog_id = entry_id.replace("blog-", "")
            if blog_id in BLOG_IMAGE_URLS:
                entry["image"] = {
                    "url": BLOG_IMAGE_URLS[blog_id],
                    "alt": entry["topic"]
                }
                updated_count += 1
                print(f"✅ Updated image for: {entry['topic']}")
    
    # Save updated knowledge base
    with open(manual_kb_path, "w", encoding="utf-8") as f:
        json.dump(knowledge, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Fixed {updated_count} product/blog images!")
    print(f"📝 Knowledge base updated: {manual_kb_path}")
    print(f"\n🔄 Server will auto-reload with correct image URLs")

if __name__ == "__main__":
    main()
