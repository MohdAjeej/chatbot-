"""
Test API responses for all products with proper onboarding
"""
import asyncio
import httpx
import json
import uuid

API_BASE = "http://localhost:3001/api"

# Test queries for each product
PRODUCT_TESTS = [
    ("Tell me about acacia honey", "Acacia Honey"),
    ("Show me ajwain honey", "Ajwain Honey"),
    ("I want fennel honey", "Fennel Honey"),
    ("What is jamun honey?", "Jamun Honey"),
    ("Tell me about kesar honey with price", "Kesar Honey"),
    ("wild forest honey", "Wild Forest Honey"),
    ("breathe pure for men", "Aroma Therapy Kit Men"),
    ("aroma therapy women", "Aroma Therapy Kit Women"),
    ("immunity booster product", "OJAS Immunity Booster"),
    ("aloe vera juice", "OJAS Aloe Vera Juice"),
    ("stevia sweetener", "OJAS Stevia Powder"),
    ("honey gift pack", "Honey Gift Pack"),
    ("premium himalayan collection", "Premium Himalayan Collection"),
    ("wedding gift", "Wedding Gift Pack 1"),
]

async def complete_onboarding():
    """Complete onboarding and return session_id"""
    session_id = f"test-{uuid.uuid4()}"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Step 1: Start onboarding
        response = await client.post(
            f"{API_BASE}/onboarding/start",
            json={"session_id": session_id}
        )
        print(f"Onboarding started: {response.status_code}")
        
        # Step 2: Submit name
        response = await client.post(
            f"{API_BASE}/onboarding/submit",
            json={
                "session_id": session_id,
                "field": "name",
                "value": "Test User"
            }
        )
        print(f"Name submitted: {response.status_code}")
        
        # Step 3: Submit mobile
        response = await client.post(
            f"{API_BASE}/onboarding/submit",
            json={
                "session_id": session_id,
                "field": "mobile",
                "value": "9999999999"
            }
        )
        print(f"Mobile submitted: {response.status_code}")
        
        # Step 4: Submit email
        response = await client.post(
            f"{API_BASE}/onboarding/submit",
            json={
                "session_id": session_id,
                "field": "email",
                "value": "test@example.com"
            }
        )
        print(f"Email submitted: {response.status_code}")
        
        return session_id

async def test_product(session_id: str, query: str, expected_product: str):
    """Test a single product query"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{API_BASE}/chat",
                json={
                    "message": query,
                    "session_id": session_id
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                images = data.get("images", [])
                reply = data.get("reply", "")
                
                has_image = len(images) > 0
                image_url = images[0].get("url", "") if has_image else "No image"
                
                status = "✅" if has_image else "❌"
                
                print(f"\n{status} Query: '{query[:50]}'")
                print(f"   Expected: {expected_product}")
                print(f"   Has Image: {'Yes' if has_image else 'No'}")
                if has_image:
                    print(f"   Image URL: {image_url[:80]}...")
                
                return {
                    "query": query,
                    "expected": expected_product,
                    "has_image": has_image,
                    "image_url": image_url,
                    "reply_length": len(reply)
                }
            else:
                print(f"\n❌ Query: '{query[:50]}' - API Error {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                return {
                    "query": query,
                    "expected": expected_product,
                    "has_image": False,
                    "error": f"API Error {response.status_code}"
                }
                
    except Exception as e:
        print(f"\n❌ Query: '{query[:50]}' - Exception: {str(e)[:100]}")
        return {
            "query": query,
            "expected": expected_product,
            "has_image": False,
            "error": str(e)[:100]
        }

async def test_all_products():
    """Test all products"""
    print("=" * 80)
    print("TESTING ALL PRODUCT API RESPONSES WITH ONBOARDING")
    print("=" * 80)
    
    # Complete onboarding first
    print("\n--- Completing Onboarding ---")
    session_id = await complete_onboarding()
    print(f"Session ID: {session_id}\n")
    
    # Test all products
    print("--- Testing Products ---")
    results = []
    for query, expected in PRODUCT_TESTS:
        result = await test_product(session_id, query, expected)
        results.append(result)
        await asyncio.sleep(0.3)  # Small delay between requests
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    total = len(results)
    with_images = sum(1 for r in results if r.get("has_image"))
    without_images = total - with_images
    
    print(f"\nTotal Queries: {total}")
    print(f"✅ Queries with images: {with_images} ({with_images/total*100:.1f}%)")
    print(f"❌ Queries without images: {without_images} ({without_images/total*100:.1f}%)")
    
    if without_images > 0:
        print("\n" + "-" * 80)
        print("QUERIES MISSING IMAGES:")
        print("-" * 80)
        for r in results:
            if not r.get("has_image"):
                print(f"  - '{r['query'][:60]}' (Expected: {r['expected']})")
                if "error" in r:
                    print(f"    Error: {r['error']}")

if __name__ == "__main__":
    asyncio.run(test_all_products())
