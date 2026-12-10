"""
Test script for Monitoring API with pagination
"""
import asyncio
import httpx
import json
from datetime import datetime

API_BASE = "http://localhost:3001/api/monitoring"
# Update this with your actual token from .env
MONITORING_TOKEN = "your-secure-monitoring-token-here-change-this"

async def test_monitoring_api():
    headers = {
        "Authorization": f"Bearer {MONITORING_TOKEN}",
        "Content-Type": "application/json"
    }
    
    print("=" * 80)
    print("TESTING MONITORING API WITH PAGINATION")
    print("=" * 80)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Test 1: Get stats
        print("\n--- Test 1: Get Dashboard Stats ---")
        try:
            response = await client.get(f"{API_BASE}/stats", headers=headers)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(json.dumps(data, indent=2))
            else:
                print(f"Error: {response.text}")
        except Exception as e:
            print(f"Exception: {e}")
        
        # Test 2: Get conversations with pagination (page 1)
        print("\n--- Test 2: Get Conversations (Page 1, 10 per page) ---")
        try:
            response = await client.get(
                f"{API_BASE}/conversations?page=1&per_page=10",
                headers=headers
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Success: {data.get('success')}")
                print(f"Pagination: {json.dumps(data.get('pagination'), indent=2)}")
                print(f"Conversations count: {len(data.get('conversations', []))}")
                if data.get('conversations'):
                    print(f"\nFirst conversation:")
                    print(json.dumps(data['conversations'][0], indent=2))
            else:
                print(f"Error: {response.text}")
        except Exception as e:
            print(f"Exception: {e}")
        
        # Test 3: Search conversations
        print("\n--- Test 3: Search Conversations ---")
        try:
            response = await client.get(
                f"{API_BASE}/conversations?search=test&page=1",
                headers=headers
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Found: {data['pagination']['total_records']} matching conversations")
            else:
                print(f"Error: {response.text}")
        except Exception as e:
            print(f"Exception: {e}")
        
        # Test 4: Filter by status
        print("\n--- Test 4: Filter Active Conversations ---")
        try:
            response = await client.get(
                f"{API_BASE}/conversations?status=active&page=1",
                headers=headers
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Active conversations: {data['pagination']['total_records']}")
            else:
                print(f"Error: {response.text}")
        except Exception as e:
            print(f"Exception: {e}")
        
        # Test 5: Get conversation detail
        print("\n--- Test 5: Get Conversation Detail (if any exist) ---")
        try:
            # First get a conversation ID
            response = await client.get(
                f"{API_BASE}/conversations?page=1&per_page=1",
                headers=headers
            )
            if response.status_code == 200:
                data = response.json()
                if data.get('conversations'):
                    conversation_id = data['conversations'][0]['conversation_id']
                    print(f"Testing conversation: {conversation_id}")
                    
                    # Get detail
                    detail_response = await client.get(
                        f"{API_BASE}/conversations/{conversation_id}?page=1&per_page=50",
                        headers=headers
                    )
                    print(f"Status: {detail_response.status_code}")
                    if detail_response.status_code == 200:
                        detail_data = detail_response.json()
                        print(f"Success: {detail_data.get('success')}")
                        print(f"Customer: {detail_data.get('customer')}")
                        print(f"Messages pagination: {json.dumps(detail_data.get('pagination'), indent=2)}")
                        print(f"Messages count: {len(detail_data.get('messages', []))}")
                        if detail_data.get('messages'):
                            print(f"\nFirst message:")
                            print(json.dumps(detail_data['messages'][0], indent=2))
                    else:
                        print(f"Error: {detail_response.text}")
                else:
                    print("No conversations found to test detail endpoint")
            else:
                print(f"Error getting conversations: {response.text}")
        except Exception as e:
            print(f"Exception: {e}")
        
        # Test 6: Test without authentication
        print("\n--- Test 6: Test Without Authentication (Should Fail) ---")
        try:
            response = await client.get(f"{API_BASE}/stats")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")
        except Exception as e:
            print(f"Exception: {e}")
        
        # Test 7: Test pagination boundaries
        print("\n--- Test 7: Test Pagination with Different Page Sizes ---")
        for per_page in [10, 20, 50, 100]:
            try:
                response = await client.get(
                    f"{API_BASE}/conversations?page=1&per_page={per_page}",
                    headers=headers
                )
                if response.status_code == 200:
                    data = response.json()
                    print(f"Per page: {per_page}, Got: {len(data.get('conversations', []))} conversations")
            except Exception as e:
                print(f"Exception for per_page={per_page}: {e}")
        
        # Test 8: Test sorting
        print("\n--- Test 8: Test Sorting Options ---")
        for sort_by in ["last_activity_at", "conversation_started_at", "message_count"]:
            for sort_order in ["asc", "desc"]:
                try:
                    response = await client.get(
                        f"{API_BASE}/conversations?page=1&per_page=5&sort_by={sort_by}&sort_order={sort_order}",
                        headers=headers
                    )
                    if response.status_code == 200:
                        data = response.json()
                        print(f"Sort by {sort_by} {sort_order}: {len(data.get('conversations', []))} conversations")
                except Exception as e:
                    print(f"Exception for sort {sort_by} {sort_order}: {e}")
    
    print("\n" + "=" * 80)
    print("TESTING COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(test_monitoring_api())
