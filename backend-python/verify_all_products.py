"""
Verify all products in knowledge base have correct image URLs
and generate a comprehensive report
"""
import json
from pathlib import Path

# Load the knowledge base
kb_path = Path("app/data/manual_knowledge.json")
with open(kb_path, "r", encoding="utf-8") as f:
    knowledge_base = json.load(f)

print("=" * 80)
print("PRODUCT IMAGE VERIFICATION REPORT")
print("=" * 80)

# Filter product entries
products = [entry for entry in knowledge_base if entry.get("id", "").startswith("product-")]

print(f"\nTotal products found: {len(products)}")
print("-" * 80)

# Track image status
products_with_images = []
products_without_images = []
products_with_placeholder_images = []

for product in products:
    product_id = product.get("id", "")
    product_name = product.get("topic", "")
    image = product.get("image")
    
    if image is None:
        products_without_images.append((product_id, product_name))
        status = "❌ NO IMAGE"
    elif isinstance(image, dict):
        url = image.get("url", "")
        if url.startswith("https://ihp.ind.in/assets/"):
            products_with_images.append((product_id, product_name, url))
            status = f"✅ VALID: {url}"
        elif url.startswith("/images/product-images/"):
            products_with_placeholder_images.append((product_id, product_name, url))
            status = f"⚠️  PLACEHOLDER: {url}"
        else:
            products_with_images.append((product_id, product_name, url))
            status = f"✅ LOCAL: {url}"
    elif isinstance(image, str):
        if image.startswith("https://ihp.ind.in/assets/"):
            products_with_images.append((product_id, product_name, image))
            status = f"✅ VALID: {image}"
        else:
            products_with_placeholder_images.append((product_id, product_name, image))
            status = f"⚠️  PLACEHOLDER: {image}"
    else:
        products_without_images.append((product_id, product_name))
        status = "❌ INVALID IMAGE FORMAT"
    
    print(f"\n{product_id}")
    print(f"  Name: {product_name}")
    print(f"  Status: {status}")

print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)
print(f"✅ Products with valid images: {len(products_with_images)}")
print(f"⚠️  Products with placeholder images: {len(products_with_placeholder_images)}")
print(f"❌ Products without images: {len(products_without_images)}")

if products_with_placeholder_images:
    print("\n" + "-" * 80)
    print("PRODUCTS NEEDING IMAGE URL UPDATES:")
    print("-" * 80)
    for product_id, product_name, url in products_with_placeholder_images:
        print(f"  {product_id}: {product_name}")
        print(f"    Current: {url}")

if products_without_images:
    print("\n" + "-" * 80)
    print("PRODUCTS MISSING IMAGES:")
    print("-" * 80)
    for product_id, product_name in products_without_images:
        print(f"  {product_id}: {product_name}")

print("\n" + "=" * 80)
print("ALL PRODUCT ENTRIES:")
print("=" * 80)
for product in products:
    keywords = ", ".join(product.get("keywords", [])[:5])  # First 5 keywords
    print(f"\nID: {product.get('id')}")
    print(f"Topic: {product.get('topic')}")
    print(f"Keywords: {keywords}...")
    if product.get("image"):
        if isinstance(product["image"], dict):
            print(f"Image URL: {product['image'].get('url', 'N/A')}")
        else:
            print(f"Image URL: {product['image']}")
    else:
        print("Image URL: None")
