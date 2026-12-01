import json

# Load existing knowledge base
with open('app/data/manual_knowledge.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Update existing products with detailed catalog info
updates = {
    "product-acacia-honey": {
        "content": "OJAS Acacia Honey - Light & Delicate | Pure Raw Honey | Naturally Sweet. Premium quality raw honey sourced from pristine Himalayan valleys. Known for its light, delicate flavor and slow crystallization properties. Rich in natural antioxidants and nutrients. Perfect for daily consumption, sweetening beverages, or natural remedies. 100% pure, unprocessed honey from acacia blossoms. Price: ₹349 (MRP ₹599) | 250g. Available at https://ihp.ind.in"
    },
    "product-ajwain-honey": {
        "content": "OJAS Ajwain Honey - Digestive Support | Carom Seed Infused | Warm & Aromatic. Pure Himalayan honey infused with carom seeds (ajwain). Aids digestion, relieves gas and bloating, supports respiratory health. Traditional Ayurvedic wisdom meets modern wellness. Perfect for digestive support. Price: ₹349 (MRP ₹599) | 250g. Available at https://ihp.ind.in"
    },
    "product-fennel-honey": {
        "content": "OJAS Fennel Honey - Mellow Sweetness | Fennel Infused | Aromatic Flavor. Pure Himalayan honey infused with aromatic fennel seeds. Soothes digestive system and freshens breath naturally. Fennel's cooling properties complement honey's benefits. Rich in antioxidants. Ideal for after-meal consumption. Price: ₹349 (MRP ₹599) | 250g. Available at https://ihp.ind.in"
    },
    "product-jamun-honey": {
        "content": "OJAS Jamun Honey - Deep & Rich | Jamun Blossom | Pure Natural Honey. Collected from Indian blackberry tree (Jamun) blossoms. Deep, rich honey with distinctive flavor. Valued in Ayurveda for supporting healthy blood sugar levels and metabolic wellness. Dark amber color, robust taste. Packed with minerals and antioxidants. Price: ₹349 (MRP ₹599) | 250g. Available at https://ihp.ind.in"
    },
    "product-kesar-honey": {
        "content": "OJAS Kesar Honey - Golden & Fragrant | Saffron Infused | Premium Quality. Pure Himalayan honey infused with luxurious saffron strands (kesar). Golden elixir with exotic aroma. Known for mood-enhancing and complexion-improving benefits. Perfect for special occasions or daily wellness ritual. Premium offering. Price: ₹549 (MRP ₹699) | 250g. Available at https://ihp.ind.in"
    },
    "product-multi-flora-honey": {
        "content": "OJAS Wild Forest Honey (Multiflora) - Wildflower Blend | Rounded Flavor | Natural Sweetness. Nature's perfect blend collected from multiple wildflower sources across pristine Himalayan forests. Complex, rounded flavor profile. Rich in diverse nutrients, enzymes, and antioxidants. Natural, unprocessed state. Perfect for daily consumption, cooking, or health remedies. Price: ₹349 (MRP ₹599) | 250g. Available at https://ihp.ind.in"
    }
}

# Apply updates to existing products
for entry in data:
    if entry['id'] in updates:
        entry['content'] = updates[entry['id']]['content']
        print(f"✅ Updated: {entry['topic']}")

# Add new products that don't exist yet
new_products = []

# Check if Aloe Vera Juice exists, if not add it
if not any(e['id'] == 'product-aloe-vera-juice' for e in data):
    new_products.append({
        "id": "product-aloe-vera-juice",
        "topic": "OJAS Aloe Vera Juice",
        "keywords": [
            "aloe vera juice",
            "aloe vera",
            "plant based drink",
            "wellness drink",
            "no sugar drink",
            "products",
            "ojas products",
            "show me products"
        ],
        "content": "OJAS Aloe Vera Juice - Plant-Based | No Added Sugar | Premium Aloe Vera. Crafted using Premium Aloe Vera (Aloe barbadensis Miller). 100% plant-based, no added sugar, no artificial flavours, no artificial colours. Developed using CSIR-IHBT Palampur technology. Serving: 30ml once or twice daily, drink directly or mix with water. Refrigerate after opening. Price: ₹299 (MRP ₹399) | 500ml. Available at https://ihp.ind.in",
        "image": None
    })

# Check if Stevia Powder exists, if not add it
if not any(e['id'] == 'product-stevia-powder' for e in data):
    new_products.append({
        "id": "product-stevia-powder",
        "topic": "OJAS Stevia Powder",
        "keywords": [
            "stevia",
            "stevia powder",
            "sugar alternative",
            "zero sugar sweetener",
            "zero calories",
            "plant based sweetener",
            "natural sweetener",
            "products",
            "ojas products",
            "show me products"
        ],
        "content": "OJAS Stevia Powder - Zero Sugar | Zero Calories | 100% Plant-Based Sweetener. Derived from Stevia rebaudiana plant. Natural alternative to regular sugar with zero sugar and zero calories. Much sweeter than sugar, so only small quantity needed. Perfect for tea, coffee, smoothies, yogurt, oatmeal, baking. Developed using CSIR-IHBT Palampur technology. Price: ₹249 (MRP ₹349) | 50g. Available at https://ihp.ind.in",
        "image": None
    })

# Check if Aromatherapy products exist with proper details
aroma_men = next((e for e in data if e['id'] == 'product-breathe-pure-men'), None)
if aroma_men:
    aroma_men['content'] = "OJAS Breathe Pure Aroma Therapy Kit for Men - Natural Freshness | Comprehensive Wellness. Features lemon-infused products designed for men's daily grooming and wellness. Combines refreshing lemon with Himalayan herbal ingredients. Includes: Sandalwood, Oud, Peppermint, Lavender, Citrus essential oils. Supports skin health, respiratory wellness, vitality. Compact, travel-friendly roll-on design. Developed using CSIR-IHBT Palampur technology. Price: ₹1,347 (MRP ₹1,925). Available at https://ihp.ind.in"
    print("✅ Updated: Breathe Pure Men")

aroma_women = next((e for e in data if e['id'] == 'product-breathe-pure-women'), None)
if aroma_women:
    aroma_women['content'] = "OJAS Breathe Pure Aroma Therapy Kit for Women - Floral Essence | Rose Infused | Natural Ingredients. Elegant collection of rose-infused wellness products. Includes: Rose, Eucalyptus, Lemon, Vanilla, Lavender essential oils. Enhances natural beauty, promotes holistic wellness. Skin-nourishing, mood-uplifting properties. Perfect for daily self-care rituals. Developed using CSIR-IHBT Palampur technology. Price: ₹1,347 (MRP ₹1,925). Available at https://ihp.ind.in"
    print("✅ Updated: Breathe Pure Women")

immunity = next((e for e in data if e['id'] == 'product-immunity-booster'), None)
if immunity:
    immunity['content'] = "OJAS Immunity Booster - Herbal Blend | Strengthens Defense | Daily Vitality. Powerful herbal blend formulated to strengthen body's natural defense system. Combines ancient Ayurvedic wisdom with modern nutritional science. Potent Himalayan herbs for immune-supporting properties. Enhances vitality, boosts immunity, promotes overall wellness. Perfect for daily use, especially during seasonal changes. Developed using CSIR-IHBT Palampur technology. Price: ₹420 (MRP ₹599). Available at https://ihp.ind.in"
    print("✅ Updated: Immunity Booster")

# Add all new gift hampers
gift_hampers = [
    {
        "id": "gift-honey-family-pack",
        "topic": "Honey Gift Pack (Family Pack)",
        "keywords": ["honey gift pack", "family pack", "gift hamper", "honey collection", "gift", "gifting", "products"],
        "content": "OJAS Honey Gift Pack - Premium collection featuring six signature varieties of Himalayan honey (125g each): Acacia Honey, Fennel Infused Honey, Kesar Infused Honey, Jamun Honey, Wild Forest Honey, Ajwain Infused Honey. Perfect for families, honey enthusiasts, or elegant gifting. Explore different honey varieties with unique flavors and wellness benefits. Price: ₹799 (MRP ₹1,023). Available at https://ihp.ind.in",
        "image": {"url": "/images/honey-gift-box-4bottle.jpeg", "alt": "OJAS Honey Gift Pack Family Collection"}
    },
    {
        "id": "gift-premium-himalayan-collection",
        "topic": "Premium Himalayan Collection",
        "keywords": ["premium collection", "gift hamper", "himalayan collection", "wellness gift", "corporate gift", "gift"],
        "content": "Premium Himalayan Collection - Comprehensive wellness hamper featuring: Breathe Pure (1), Immunity Booster (1), Premium Honey (250g), Gulaal (1 packet). Perfect for corporate gifting, special occasions, or thoughtful gestures. Represents the best of Himalayan wellness traditions with elegant packaging. Price: ₹1,899 (MRP ₹2,199). Available at https://ihp.ind.in",
        "image": {"url": "/images/deluxe-wellness-hamper.jpeg", "alt": "Premium Himalayan Collection Gift Hamper"}
    },
    {
        "id": "gift-token-of-love-hamper",
        "topic": "Token of Love Gift Hamper",
        "keywords": ["token of love", "gift hamper", "romantic gift", "wellness gift", "gift"],
        "content": "Token of Love - Heartfelt wellness hamper expressing care through health. Includes: Breathe Pure (1), Premium Honey (125g), Immunity Boosters (7 sachets), Gulaal (1 packet). Perfect for expressing love to family, friends, colleagues. Ideal for festivals, celebrations, or showing care. Price: ₹1,199 (MRP ₹1,399). Available at https://ihp.ind.in",
        "image": {"url": "/images/token-of-love-box.jpeg", "alt": "Token of Love Gift Hamper"}
    },
    {
        "id": "gift-sweetness-himalayas",
        "topic": "Sweetness of Himalayas Hamper",
        "keywords": ["sweetness of himalayas", "gift hamper", "festive gift", "holi gift", "dry fruits", "gift"],
        "content": "Sweetness of Himalayas - Deluxe collection celebrating Himalayan sweetness and quality. Includes: Honey (250g), Honey Almonds (250g), Roasted Cashew (250g), Holi Special Gujhiya (250g). Perfect for festival gifting, especially Holi, or premium food gifts. Carefully selected for quality and taste. Price: ₹3,100 (MRP ₹3,600). Available at https://ihp.ind.in",
        "image": {"url": "/images/festive-cashew-honey-caddy.jpeg", "alt": "Sweetness of Himalayas Gift Hamper"}
    },
    {
        "id": "gift-premium-deluxe-collection",
        "topic": "Premium Himalayan Deluxe Collection",
        "keywords": ["premium deluxe", "luxury gift", "corporate gift", "festive hamper", "gift"],
        "content": "Premium Himalayan Deluxe Collection - Most comprehensive wellness and gourmet hamper. Includes: Breathe Pure (2), Premium Honey (500g), Honey Almonds (250g), Roasted Cashew (250g), Holi Special Gujhiya (250g). Designed for discerning clients and special celebrations. Perfect for major festivals, VIP corporate gifting, significant family celebrations. Price: ₹4,500 (MRP ₹4,999). Available at https://ihp.ind.in",
        "image": {"url": "/images/deluxe-wellness-hamper.jpeg", "alt": "Premium Himalayan Deluxe Collection"}
    },
    {
        "id": "gift-wedding-pack-1",
        "topic": "Wedding Gift Pack 1",
        "keywords": ["wedding gift", "wedding hamper", "celebration gift", "wedding", "gift"],
        "content": "Wedding Gift Pack 1 - Elegant collection for wedding celebrations and new beginnings. Premium Himalayan wellness and gourmet products beautifully arranged. Perfect for blessing new couples with health, happiness, prosperity. Ideal for wedding ceremonies, engagement celebrations, anniversary milestones. Symbolizes wishes for sweet, healthy, prosperous life together. Price: ₹2,999 (MRP ₹3,499). Available at https://ihp.ind.in",
        "image": None
    },
    {
        "id": "gift-wedding-pack-2",
        "topic": "Wedding Gift Pack 2",
        "keywords": ["wedding gift", "luxury wedding gift", "premium wedding hamper", "wedding", "gift"],
        "content": "Wedding Gift Pack 2 - Luxurious hamper for memorable wedding celebrations. Exquisite selection of Himalayan wellness products and gourmet delicacies. Represents purity, health, prosperity. Sophisticated presentation with superior quality. Ideal for prestigious wedding gifts, milestone anniversaries, significant celebrations. Price: ₹3,499 (MRP ₹3,999). Available at https://ihp.ind.in",
        "image": None
    }
]

# Add gift hampers if they don't exist
for hamper in gift_hampers:
    if not any(e['id'] == hamper['id'] for e in data):
        new_products.append(hamper)
        print(f"✅ Added: {hamper['topic']}")

# Add new products to data
data.extend(new_products)

# Save updated knowledge base
with open('app/data/manual_knowledge.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"\n✅ Product catalog updated successfully!")
print(f"Total entries in knowledge base: {len(data)}")
print(f"New products added: {len(new_products)}")
