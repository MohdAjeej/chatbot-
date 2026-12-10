import json

# Load existing knowledge base
with open('app/data/manual_knowledge.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Product ID to image mapping (based on productImages.js)
product_images = {
    "product-acacia-honey": {
        "url": "/images/acacia-honey.jpeg",
        "alt": "OJAS Acacia Honey jar"
    },
    "product-ajwain-honey": {
        "url": "/images/ajwain-honey.jpeg",
        "alt": "OJAS Ajwain Honey jar"
    },
    "product-fennel-honey": {
        "url": "/images/fennel-honey.jpeg",
        "alt": "OJAS Fennel Honey jar"
    },
    "product-jamun-honey": {
        "url": "/images/jamun-honey.jpeg",
        "alt": "OJAS Jamun Honey jar"
    },
    "product-kesar-honey": {
        "url": "/images/kesar-honey.jpeg",
        "alt": "OJAS Kesar (Saffron) Honey jar"
    },
    "product-multi-flora-honey": {
        "url": "/images/multiflora-honey.jpeg",
        "alt": "OJAS Multiflora Honey jar"
    },
    "product-breathe-pure-men": {
        "url": "/images/breathe-pure-men.jpeg",
        "alt": "OJAS Breathe Pure Aromatherapy Kit for Men"
    },
    "product-breathe-pure-women": {
        "url": "/images/breathe-pure-women.jpeg",
        "alt": "OJAS Breathe Pure Aromatherapy Kit for Women"
    },
    "product-immunity-booster": {
        "url": "/images/immunity-booster.jpeg",
        "alt": "OJAS Immunity Booster box"
    },
    "product-aloe-vera-juice": {
        "url": "/images/aloe-vera-juice.jpeg",
        "alt": "OJAS Aloe Vera Juice bottle"
    },
    "product-stevia-powder": {
        "url": "/images/stevia-powder.jpeg",
        "alt": "OJAS Stevia Powder container"
    },
    "gift-honey-family-pack": {
        "url": "/images/honey-gift-box-4bottle.jpeg",
        "alt": "OJAS Honey Gift Pack Family Collection"
    },
    "gift-premium-himalayan-collection": {
        "url": "/images/deluxe-wellness-hamper.jpeg",
        "alt": "Premium Himalayan Collection Gift Hamper"
    },
    "gift-token-of-love-hamper": {
        "url": "/images/token-of-love-box.jpeg",
        "alt": "Token of Love Gift Hamper"
    },
    "gift-sweetness-himalayas": {
        "url": "/images/sweetness-of-himalayas.jpeg",
        "alt": "Sweetness of Himalayas Gift Hamper"
    },
    "gift-premium-deluxe-collection": {
        "url": "/images/deluxe-wellness-hamper.jpeg",
        "alt": "Premium Himalayan Deluxe Collection"
    },
    "gift-wedding-pack-1": {
        "url": "/images/wellness-gift-hamper.jpeg",
        "alt": "Wedding Gift Pack 1"
    },
    "gift-wedding-pack-2": {
        "url": "/images/wellness-gift-hamper.jpeg",
        "alt": "Wedding Gift Pack 2"
    }
}

# Update products with images
updated_count = 0
for entry in data:
    if entry['id'] in product_images:
        entry['image'] = product_images[entry['id']]
        updated_count += 1
        print(f"✅ Added image: {entry['topic']}")

# Save updated knowledge base
with open('app/data/manual_knowledge.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"\n✅ Product images added successfully!")
print(f"Total products with images: {updated_count}")
