import requests
import sys
import uuid
import time
from datetime import datetime
import json

class ChatbotAPITester:
    def __init__(self, base_url="https://chat-ia-inteligente.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.session_id = None
        self.test_results = []

    def log_test(self, name, passed, details=""):
        """Log test result"""
        self.tests_run += 1
        if passed:
            self.tests_passed += 1
            status = "✅ PASSED"
        else:
            status = "❌ FAILED"
        
        result = f"{status} - {name}"
        if details:
            result += f" | {details}"
        print(result)
        self.test_results.append({"test": name, "passed": passed, "details": details})

    def run_test(self, name, method, endpoint, expected_status, data=None, timeout=10):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        if data:
            print(f"   Data: {json.dumps(data, indent=2)}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=timeout)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=timeout)

            success = response.status_code == expected_status
            
            if success:
                self.log_test(name, True, f"Status: {response.status_code}")
                try:
                    return True, response.json()
                except:
                    return True, response.text
            else:
                self.log_test(name, False, f"Expected {expected_status}, got {response.status_code}")
                try:
                    print(f"   Response: {response.json()}")
                except:
                    print(f"   Response: {response.text}")
                return False, {}

        except requests.exceptions.Timeout:
            self.log_test(name, False, f"Request timeout after {timeout}s")
            return False, {}
        except Exception as e:
            self.log_test(name, False, f"Error: {str(e)}")
            return False, {}

    def test_health_check(self):
        """Test health endpoint"""
        success, response = self.run_test(
            "Health Check",
            "GET",
            "api/health",
            200
        )
        if success:
            print(f"   Health Status: {response.get('status', 'unknown')}")
        return success

    def test_chat_message(self, message="Olá, como você está?"):
        """Test sending a chat message"""
        test_session = str(uuid.uuid4())
        
        success, response = self.run_test(
            "Send Chat Message",
            "POST",
            "api/chat",
            200,
            data={"message": message, "session_id": test_session},
            timeout=15  # Longer timeout for AI response
        )
        
        if success:
            self.session_id = response.get('session_id', test_session)
            print(f"   Session ID: {self.session_id}")
            print(f"   AI Response: {response.get('response', 'No response')[:100]}...")
            return True, self.session_id
        return False, None

    def test_chat_history(self, session_id):
        """Test getting chat history"""
        if not session_id:
            self.log_test("Get Chat History", False, "No session ID provided")
            return False
            
        success, response = self.run_test(
            "Get Chat History",
            "GET",
            f"api/chat/history/{session_id}",
            200
        )
        
        if success:
            messages = response.get('messages', [])
            print(f"   Messages count: {len(messages)}")
            if messages:
                print(f"   Last message: {messages[-1].get('content', '')[:50]}...")
        return success

    def test_clear_history(self, session_id):
        """Test clearing chat history"""
        if not session_id:
            self.log_test("Clear Chat History", False, "No session ID provided")
            return False
            
        success, response = self.run_test(
            "Clear Chat History",
            "DELETE",
            f"api/chat/history/{session_id}",
            200
        )
        
        if success:
            print(f"   Status: {response.get('status', 'unknown')}")
        return success

    def test_chat_without_session(self):
        """Test chat message without providing session ID"""
        success, response = self.run_test(
            "Chat Without Session ID",
            "POST", 
            "api/chat",
            200,
            data={"message": "Teste sem session ID"},
            timeout=15
        )
        
        if success:
            generated_session = response.get('session_id')
            print(f"   Auto-generated session: {generated_session}")
            return True, generated_session
        return False, None

    def test_invalid_endpoints(self):
        """Test invalid endpoints"""
        # Test non-existent endpoint
        success, _ = self.run_test(
            "Invalid Endpoint",
            "GET",
            "api/nonexistent",
            404
        )
        
        # Test invalid session ID format
        success2, _ = self.run_test(
            "Invalid Session ID",
            "GET",
            "api/chat/history/invalid-id",
            200  # Should still return 200 with empty messages
        )
        
        return success and success2

    def test_empty_message(self):
        """Test sending empty message"""
        success, response = self.run_test(
            "Empty Message",
            "POST",
            "api/chat", 
            422,  # Should return validation error
            data={"message": ""}
        )
        return success

def main():
    print("🤖 Starting Chatbot API Tests")
    print("=" * 50)
    
    tester = ChatbotAPITester()
    session_id = None
    
    # Test 1: Health Check
    health_ok = tester.test_health_check()
    
    if not health_ok:
        print("\n❌ Health check failed. Backend may not be running.")
        print("📊 Final Results:")
        print(f"   Tests passed: {tester.tests_passed}/{tester.tests_run}")
        return 1
    
    # Test 2: Chat Message with session
    chat_ok, session_id = tester.test_chat_message("Olá! Como você está hoje?")
    
    # Test 3: Get Chat History
    if session_id:
        history_ok = tester.test_chat_history(session_id)
    else:
        tester.log_test("Get Chat History", False, "No session ID from previous test")
        history_ok = False
    
    # Test 4: Send another message to same session
    if session_id:
        chat2_ok, _ = tester.test_chat_message("Qual é o seu nome?")
    else:
        chat2_ok = False
    
    # Test 5: Chat without session ID
    chat_no_session_ok, auto_session = tester.test_chat_without_session()
    
    # Test 6: Clear chat history
    if session_id:
        clear_ok = tester.test_clear_history(session_id)
    else:
        clear_ok = False
    
    # Test 7: Test invalid scenarios  
    invalid_ok = tester.test_invalid_endpoints()
    
    # Print final results
    print("\n" + "=" * 50)
    print("📊 Final Results:")
    print(f"   Tests passed: {tester.tests_passed}/{tester.tests_run}")
    print(f"   Success rate: {(tester.tests_passed/tester.tests_run*100):.1f}%")
    
    # Summary of critical issues
    critical_failures = []
    if not health_ok:
        critical_failures.append("Health check failed")
    if not chat_ok:
        critical_failures.append("Chat functionality broken")
    if session_id and not history_ok:
        critical_failures.append("History retrieval failed")
    
    if critical_failures:
        print(f"\n🚨 Critical Issues:")
        for issue in critical_failures:
            print(f"   - {issue}")
        return 1
    else:
        print(f"\n✅ Core functionality working correctly!")
        return 0

if __name__ == "__main__":
    sys.exit(main())