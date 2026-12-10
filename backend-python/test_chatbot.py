"""
Simple test script to verify the chatbot is working correctly.
Run this while the server is running to test the API.

Usage: python test_chatbot.py
"""
import requests
import json
import secrets
from colorama import init, Fore, Style

init(autoreset=True)

BASE_URL = "http://localhost:3001"
API_URL = f"{BASE_URL}/api"

def test_health():
    """Test the health endpoint"""
    print(f"\n{Fore.CYAN}Testing /health endpoint...{Style.RESET_ALL}")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print(f"{Fore.GREEN}✓ Health check passed!{Style.RESET_ALL}")
            print(f"  Response: {response.json()}")
            return True
        else:
            print(f"{Fore.RED}✗ Health check failed! Status: {response.status_code}{Style.RESET_ALL}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}✗ Could not connect to server!{Style.RESET_ALL}")
        print(f"  Error: {e}")
        print(f"\n  Make sure the server is running:")
        print(f"  cd backend-python")
        print(f"  python -m uvicorn app.main:app --reload --port 3001")
        return False

def create_test_session():
    """Create and complete a disposable onboarding session for the smoke test."""
    session_id = secrets.token_hex(32)
    try:
        response = requests.post(
            f"{API_URL}/onboarding/start",
            json={"session_id": session_id},
            timeout=10,
        )
        response.raise_for_status()
        for value in ("Test Visitor", "+1 202 555 0100", "test@example.com"):
            response = requests.post(
                f"{API_URL}/onboarding/step",
                json={"session_id": session_id, "value": value},
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
            if not data.get("accepted"):
                print(f"{Fore.RED}✗ Test onboarding was rejected.{Style.RESET_ALL}")
                return None
        return session_id
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}✗ Could not complete test onboarding: {e}{Style.RESET_ALL}")
        return None


def test_chat(message, session_id):
    """Test the chat endpoint with a message"""
    print(f"\n{Fore.CYAN}Testing chat with: {Fore.YELLOW}\"{message}\"{Style.RESET_ALL}")
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={"message": message, "session_id": session_id},
            timeout=30
        )
        if response.status_code == 200:
            data = response.json()
            print(f"{Fore.GREEN}✓ Chat response received!{Style.RESET_ALL}")
            print(f"\n{Fore.WHITE}Reply:{Style.RESET_ALL}")
            print(f"  {data.get('reply', 'No reply')}")
            
            if data.get('images'):
                print(f"\n{Fore.WHITE}Images:{Style.RESET_ALL}")
                for img in data['images']:
                    print(f"  • {img.get('url')} - {img.get('alt', 'No description')}")
            
            return True
        else:
            print(f"{Fore.RED}✗ Chat failed! Status: {response.status_code}{Style.RESET_ALL}")
            print(f"  Response: {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"{Fore.RED}✗ Chat request failed!{Style.RESET_ALL}")
        print(f"  Error: {e}")
        return False

def main():
    print(f"\n{Fore.MAGENTA}{'='*60}")
    print(f"  Dental Chatbot API Test")
    print(f"{'='*60}{Style.RESET_ALL}\n")
    
    # Test 1: Health Check
    if not test_health():
        return

    print(f"\n{Fore.CYAN}Creating a test lead for chat requests...{Style.RESET_ALL}")
    session_id = create_test_session()
    if not session_id:
        return
    
    # Test 2: Chat about dental services
    test_questions = [
        "What services do you offer?",
        "Tell me about OJAS honey products",
        "What are your prices?",
        "Do you have any special offers?",
    ]
    
    passed = 0
    total = len(test_questions)
    
    for question in test_questions:
        if test_chat(question, session_id):
            passed += 1
    
    # Summary
    print(f"\n{Fore.MAGENTA}{'='*60}")
    print(f"  Test Summary")
    print(f"{'='*60}{Style.RESET_ALL}")
    print(f"\n{Fore.WHITE}Passed: {Fore.GREEN}{passed}/{total}{Style.RESET_ALL}")
    
    if passed == total:
        print(f"\n{Fore.GREEN}✓ All tests passed! Your chatbot is working perfectly! 🎉{Style.RESET_ALL}\n")
    else:
        print(f"\n{Fore.YELLOW}⚠ Some tests failed. Check the server logs for details.{Style.RESET_ALL}\n")

if __name__ == "__main__":
    main()
