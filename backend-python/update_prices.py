import json

# Load the JSON file
with open('app/data/manual_knowledge.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Find and update pricing entries
for entry in data:
    # Root Canal Treatment
    if entry['id'] == 'services-rootcanal':
        entry['content'] = "Our root canal treatment is a painless procedure to treat infections and preserve your natural tooth. Pricing: Root Canal (single canal) ₹8,000-₹15,000 (AUD 1,800-3,500 | GBP 400-900 | USD 700-1,500), Root Canal (molar) ₹15,000-₹25,000 (AUD 2,500-4,500 | GBP 700-1,500 | USD 1,200-2,500). Significantly lower than international rates."
        entry['keywords'].extend(['single canal', 'molar', 'molar root canal'])
    
    # Single Tooth Implant
    elif entry['id'] == 'services-implants':
        entry['content'] = "We provide permanent, natural-looking dental implants to replace missing teeth. Single Tooth Implant costs ₹35,000-₹65,000 (AUD 4,500-7,000 | GBP 2,000-3,500 | USD 3,000-5,000) — up to 80% cheaper than in the USA, UK, Australia, Canada, or other countries."
    
    # Zirconia Crown
    elif entry['id'] == 'pricing-crowns':
        entry['content'] = "Zirconia Crown at our clinic costs ₹12,000-₹20,000 (AUD 1,800-3,000 | GBP 500-1,200 | USD 1,000-2,000), compared to much higher prices internationally — a significant saving without compromising on quality."
        entry['keywords'].extend(['zirconia', 'zirconia crown'])
    
    # Full Mouth Rehabilitation
    elif entry['id'] == 'pricing-full-mouth':
        entry['content'] = "Complete smile reconstruction / Full Mouth Rehabilitation costs ₹3L-₹8L (varies) (AUD 40,000-80,000 | GBP 15,000-40,000 | USD 25,000-60,000) at our clinic, compared to much higher prices internationally."

# Save the updated JSON
with open('app/data/manual_knowledge.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("✅ Prices updated successfully!")
print("\nUpdated entries:")
print("1. Root Canal Treatment - Single canal & Molar pricing")
print("2. Single Tooth Implant - Updated pricing")
print("3. Zirconia Crown - New pricing")
print("4. Full Mouth Rehabilitation - Updated pricing")
