"""
Add OJAS blog posts and product catalog to the chatbot knowledge base.
Run this script to update manual_knowledge.json with OJAS content.
"""
import json
from pathlib import Path

# OJAS Blog Posts Data
BLOGS = [
    {
        "id": "aromatherapy-guide",
        "title": "The Complete Guide to Aromatherapy: Essential Oils, Roll-Ons & Everyday Uses",
        "excerpt": "Discover aromatherapy, essential oils, and convenient roll-on essential oils. Learn about their everyday uses and how OJAS Breath Pure Aromatherapy Roll-Ons can fit into your daily wellness routine.",
        "image": "Aroma.png",
        "category": "Wellness & Lifestyle",
        "tags": ["Aromatherapy", "EssentialOils", "RollOn", "NaturalWellness", "BreathPure", "SelfCare"],
    },
    {
        "id": "himalayan-honey-guide",
        "title": "The Ultimate Guide to Himalayan Honey: How It's Different from Regular Honey",
        "excerpt": "Discover what makes Himalayan Honey unique. Learn about natural honey, raw honey, its varieties, everyday uses, and how to choose premium-quality honey like OJAS Himalayan Honey.",
        "image": "Honey.png",
        "category": "Wellness & Lifestyle",
        "tags": ["HimalayanHoney", "NaturalHoney", "RawHoney", "PureHoney", "Wellness"],
    },
    {
        "id": "stevia-vs-sugar",
        "title": "Stevia vs Sugar: Which Is the Better Choice for Your Daily Lifestyle?",
        "excerpt": "Exploring the differences between stevia and sugar to help you make informed choices for your everyday beverages, recipes, and lifestyle.",
        "image": "stevia.png",
        "category": "Wellness & Lifestyle",
        "tags": ["Stevia", "SteviaVsSugar", "NaturalSweetener", "PlantBased", "ZeroSugar"],
    },
    {
        "id": "aloe-vera-juice-guide",
        "title": "Aloe Vera Juice: Benefits, Uses, How to Drink It & Daily Wellness Tips",
        "excerpt": "Learn about Aloe Vera Juice, including its characteristics, everyday uses, how to drink it, and how OJAS Aloe Vera Juice can fit into a balanced daily wellness routine.",
        "image": "aloevera.png",
        "category": "Wellness & Lifestyle",
        "tags": ["AloeVera", "AloeVeraJuice", "PlantBased", "WellnessDrink"],
    },
    {
        "id": "plant-based-living-guide",
        "title": "Plant-Based Living: A Beginner's Guide to Natural Wellness",
        "excerpt": "Discover what plant-based living means and learn simple ways to bring natural wellness into your everyday routine with plant-based foods, herbal products, and nature-inspired self-care.",
        "image": "plant.png",
        "category": "Wellness & Lifestyle",
        "tags": ["PlantBased", "NaturalWellness", "HealthyLiving", "Wellness"],
    },
]

# OJAS Product Catalog
PRODUCTS = [
    {
        "id": "acacia-honey",
        "name": "Acacia Honey",
        "description": "Light & Delicate | Pure Raw Honey | Naturally Sweet",
        "price": 349,
        "mrp": 599,
        "weight": "250g",
        "category": "Honey",
    },
    {
        "id": "ajwain-honey",
        "name": "Ajwain Honey",
        "description": "Digestive Support | Carom Seed Infused | Warm & Aromatic",
        "price": 349,
        "mrp": 599,
        "weight": "250g",
        "category": "Honey",
    },
    {
        "id": "fennel-honey",
        "name": "Fennel Honey",
        "description": "Mellow Sweetness | Fennel Infused | Aromatic Flavor",
        "price": 349,
        "mrp": 599,
        "weight": "250g",
        "category": "Honey",
    },
    {
        "id": "jamun-honey",
        "name": "Jamun Honey",
        "description": "Deep & Rich | Jamun Blossom | Pure Natural Honey",
        "price": 349,
        "mrp": 599,
        "weight": "250g",
        "category": "Honey",
    },
    {
        "id": "kesar-honey",
        "name": "Kesar Honey",
        "description": "Golden & Fragrant | Saffron Infused | Premium Quality",
        "price": 549,
        "mrp": 699,
        "weight": "250g",
        "category": "Honey",
    },
    {
        "id": "multiflora-honey",
        "name": "Wild Forest Honey",
        "description": "Wildflower Blend | Rounded Flavor | Natural Sweetness",
        "price": 349,
        "mrp": 599,
        "weight": "250g",
        "category": "Honey",
    },
    {
        "id": "breath-pure-lemon",
        "name": "Aroma Therapy Kit Men",
        "description": "Natural Freshness | Lemon Infused | Daily Wellness",
        "price": 1347,
        "mrp": 1925,
        "category": "Aroma Therapy",
    },
    {
        "id": "breath-pure-rose",
        "name": "Aroma Therapy Kit Women",
        "description": "Floral Essence | Rose Infused | Natural Ingredients",
        "price": 1347,
        "mrp": 1925,
        "category": "Aroma Therapy",
    },
    {
        "id": "immunity-booster",
        "name": "OJAS Immunity Booster",
        "description": "Herbal Blend | Strengthens Defense | Daily Vitality",
        "price": 420,
        "mrp": 599,
        "category": "Wellness",
    },
    {
        "id": "aloe-vera-juice",
        "name": "OJAS Aloe Vera Juice",
        "description": "Plant-Based | No Added Sugar | Premium Aloe Vera",
        "price": 299,
        "mrp": 399,
        "weight": "500ml",
        "category": "Wellness",
    },
    {
        "id": "stevia-powder",
        "name": "OJAS Stevia Powder",
        "description": "Zero Sugar | Zero Calories | 100% Plant-Based Sweetener",
        "price": 249,
        "mrp": 349,
        "weight": "50g",
        "category": "Wellness",
    },
]

# Gift Hampers
GIFT_HAMPERS = [
    {
        "id": "honey-gift-pack",
        "name": "Honey Gift Pack",
        "description": "Family Pack with 6 varieties: Acacia, Fennel, Kesar, Jamun, Wild Forest, Ajwain",
        "price": 799,
        "mrp": 1023,
        "category": "Gift",
    },
    {
        "id": "gift-himalayan-collection",
        "name": "Premium Himalayan Collection",
        "description": "Breathe Pure, Immunity Booster, Honey 250g, Gulaal - perfect wellness hamper",
        "price": 1899,
        "mrp": 2199,
        "category": "Gift",
    },
    {
        "id": "wedding-gift-1",
        "name": "Wedding Gift Pack 1",
        "description": "Elegant wedding collection with premium Himalayan products",
        "price": 2999,
        "mrp": 3499,
        "category": "Wedding",
    },
]


def convert_to_knowledge_entries():
    """Convert blogs and products to knowledge base entries."""
    entries = []
    
    # Add blog entries
    for blog in BLOGS:
        entry = {
            "id": f"blog-{blog['id']}",
            "topic": blog["title"],
            "keywords": blog["tags"] + ["blog", "article", blog["category"].lower()],
            "content": f"{blog['title']}. {blog['excerpt']} Category: {blog['category']}. Website: https://ihp.ind.in Contact: +91 95600 35488",
            "image": {
                "url": f"https://ihp.ind.in/assets/{blog['image']}",
                "alt": blog["title"]
            }
        }
        entries.append(entry)
    
    # Add product entries
    for product in PRODUCTS + GIFT_HAMPERS:
        keywords = [
            product["name"].lower(),
            product["category"].lower(),
            "product",
            "price",
            "buy"
        ]
        if "honey" in product["name"].lower():
            keywords.extend(["honey", "himalayan", "natural", "pure"])
        if "aroma" in product["name"].lower():
            keywords.extend(["aromatherapy", "essential oil", "roll-on"])
        if "wellness" in product["category"].lower() or "wellness" in product["description"].lower():
            keywords.extend(["wellness", "health", "natural"])
        
        content = f"{product['name']}. {product['description']}. Price: ₹{product['price']} (Regular: ₹{product['mrp']})"
        if "weight" in product:
            content += f" Weight: {product['weight']}"
        content += f" Category: {product['category']}. Available at https://ihp.ind.in Contact: +91 95600 35488"
        
        entry = {
            "id": f"product-{product['id']}",
            "topic": product["name"],
            "keywords": keywords,
            "content": content,
            "image": {
                "url": f"https://ihp.ind.in/assets/product-images/{product['id']}.jpg",
                "alt": product["name"]
            }
        }
        entries.append(entry)
    
    return entries


def main():
    # Paths
    data_dir = Path(__file__).parent / "app" / "data"
    manual_kb_path = data_dir / "manual_knowledge.json"
    backup_path = data_dir / "manual_knowledge_backup_ojas.json"
    
    # Load existing knowledge
    with open(manual_kb_path, "r", encoding="utf-8") as f:
        existing_knowledge = json.load(f)
    
    # Backup existing knowledge
    with open(backup_path, "w", encoding="utf-8") as f:
        json.dump(existing_knowledge, f, indent=2, ensure_ascii=False)
    print(f"✅ Backed up existing knowledge to {backup_path}")
    
    # Remove old OJAS entries (if any)
    existing_knowledge = [
        entry for entry in existing_knowledge
        if not entry["id"].startswith(("blog-", "product-"))
    ]
    
    # Add new OJAS entries
    ojas_entries = convert_to_knowledge_entries()
    combined_knowledge = existing_knowledge + ojas_entries
    
    # Save updated knowledge base
    with open(manual_kb_path, "w", encoding="utf-8") as f:
        json.dump(combined_knowledge, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Successfully added OJAS content to knowledge base!")
    print(f"   - Added {len(BLOGS)} blog posts")
    print(f"   - Added {len(PRODUCTS) + len(GIFT_HAMPERS)} products")
    print(f"   - Total entries in knowledge base: {len(combined_knowledge)}")
    print(f"\n📝 Knowledge base updated: {manual_kb_path}")
    print(f"\n🔄 Restart the server to load new knowledge:")
    print(f"   The server should auto-reload if running with --reload flag")


if __name__ == "__main__":
    main()
