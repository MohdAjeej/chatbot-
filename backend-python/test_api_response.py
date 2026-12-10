"""
Test actual API response to see what's being returned
"""
import asyncio
import httpx
import json
import uuid

API_BASE = "http://localhost:3001/api"

async def test_chat_response():
    # Create session and complete onboarding
    session_id = f"test-{uuid.uuid4()}"
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Start onboarding
        await client.post(f"{API_BASE}/onboarding/start", json={"session_id": session_id})
        
        # Complete onboarding steps
        await client.post(f"{API_BASE}/onboarding/step", json={"session_id": session_id, "value": "Test User"})
        await client.post(f"{API_BASE}/onboarding/step", json={"session_id": session_id, "value": "9999999999"})
        await client.post(f"{API_BASE}/onboarding/step", json={"session_id": session_id, "value": "test@example.com"})
        
        print("=" * 80)
        print("TESTING: Tell me about kesar honey")
        print("=" * 80)
        
        # Test kesar honey query
        response = await client.post(
            f"{API_BASE}/chat",
            json={
                "message": "Tell me about kesar honey",
                "session_id": session_id
            }
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\nResponse Keys: {list(data.keys())}")
            print(f"\nReply: {data.get('reply', '')[:200]}...")
            print(f"\nImages: {data.get('images', [])}")
            print(f"\nMatched Topics: {data.get('matched_topics', [])}")
            
            # Pretty print full response
            print("\n" + "=" * 80)
            print("FULL JSON RESPONSE:")
            print("=" * 80)
            print(json.dumps(data, indent=2))
        else:
            print(f"\nError: {response.text}")

if __name__ == "__main__":
    asyncio.run(test_chat_response())
