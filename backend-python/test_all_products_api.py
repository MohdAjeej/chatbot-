"""
Test API responses for all products to verify images are returned correctly
"""
import asyncio
import httpx
import json

API_URL = "http://localhost:3001/api/chat"

# Test queries for each product
PRODUCT_TESTS = [
    # Honey Products
    ("acacia honey", "Acacia Honey"),
    ("ajwain honey", "Ajwain Honey"),
    ("fennel honey", "Fennel Honey"),
    ("jamun honey", "Jamun Honey"),
    ("kesar honey", "Kesar Honey"),
    ("wild forest honey", "Wild Forest Honey"),
    ("multiflora honey", "Wild Forest Honey"),
    
    # Aromatherapy
    ("breathe pure men", "Aroma Therapy Kit Men"),
    ("aroma therapy kit men", "Aroma Therapy Kit Men"),
    ("breathe pure women", "Aroma Therapy Kit Women"),
    ("aroma therapy kit women", "Aroma Therapy Kit Women"),
    
    # Wellness Products
    ("immunity booster", "OJAS Immunity Booster"),
    ("aloe vera juice", "OJAS Aloe Vera Juice"),
    ("stevia powder", "OJAS Stevia Powder"),
    
    # Gift Packs
    ("honey gift pack", "Honey Gift Pack"),
    ("family pack honey", "Honey Gift Pack"),
    ("premium himalayan collection", "Premium Himalayan Collection"),
    ("wedding gift pack", "Wedding Gift Pack 1"),
]

async def test_product(query: str, expected_product: str):
    """Test a single product query"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                API_URL,
                json={
                    "message": f"Tell me about {query}",
                    "sessionId": "test-session-products"
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                images = data.get("images", [])
                reply = data.get("reply", "")
                matched_topics = data.get("matched_topics", [])
                
                has_image = len(images) > 0
                image_url = images[0].get("url", "") if has_image else "No image"
                
                # Check if expected product is in matched topics or reply
                product_found = (
                    any(expected_product.lower() in topic.lower() for topic in matched_topics)
                    or expected_product.lower() in reply.lower()
                )
                
                status = "✅" if has_image else "❌"
                
                print(f"\n{status} Query: '{query}'")
                print(f"   Expected: {expected_product}")
                print(f"   Product Found: {'Yes' if product_found else 'No'}")
                print(f"   Has Image: {'Yes' if has_image else 'No'}")
                if has_image:
                    print(f"   Image URL: {image_url}")
                print(f"   Matched Topics: {', '.join(matched_topics) if matched_topics else 'None'}")
                
                return {
                    "query": query,
                    "expected": expected_product,
                    "has_image": has_image,
                    "image_url": image_url,
                    "product_found": product_found,
                    "matched_topics": matched_topics
                }
            else:
                print(f"\n❌ Query: '{query}' - API Error {response.status_code}")
                return {
                    "query": query,
                    "expected": expected_product,
                    "has_image": False,
                    "error": f"API Error {response.status_code}"
                }
                
    except Exception as e:
        print(f"\n❌ Query: '{query}' - Exception: {str(e)}")
        return {
            "query": query,
            "expected": expected_product,
            "has_image": False,
            "error": str(e)
        }

async def test_all_products():
    """Test all products"""
    print("=" * 80)
    print("TESTING ALL PRODUCT API RESPONSES")
    print("=" * 80)
    
    results = []
    for query, expected in PRODUCT_TESTS:
        result = await test_product(query, expected)
        results.append(result)
        await asyncio.sleep(0.5)  # Small delay between requests
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    total = len(results)
    with_images = sum(1 for r in results if r.get("has_image"))
    without_images = total - with_images
    
    print(f"\nTotal Queries: {total}")
    print(f"✅ Queries with images: {with_images}")
    print(f"❌ Queries without images: {without_images}")
    
    if without_images > 0:
        print("\n" + "-" * 80)
        print("QUERIES MISSING IMAGES:")
        print("-" * 80)
        for r in results:
            if not r.get("has_image"):
                print(f"  - '{r['query']}' (Expected: {r['expected']})")
                if "error" in r:
                    print(f"    Error: {r['error']}")
    
    # Group by unique products
    print("\n" + "=" * 80)
    print("PRODUCT COVERAGE REPORT")
    print("=" * 80)
    
    unique_products = {}
    for r in results:
        expected = r["expected"]
        if expected not in unique_products:
            unique_products[expected] = {
                "tested": 0,
                "with_images": 0,
                "queries": []
            }
        unique_products[expected]["tested"] += 1
        if r.get("has_image"):
            unique_products[expected]["with_images"] += 1
        unique_products[expected]["queries"].append(r["query"])
    
    for product, stats in sorted(unique_products.items()):
        status = "✅" if stats["with_images"] > 0 else "❌"
        print(f"\n{status} {product}")
        print(f"   Queries tested: {stats['tested']}")
        print(f"   Queries with images: {stats['with_images']}")
        print(f"   Test queries: {', '.join(stats['queries'])}")

if __name__ == "__main__":
    asyncio.run(test_all_products())
