"""
Test script to simulate Omi webhook call.
Run this after starting the server to test Phase 1.
"""
import requests
import json

# Test with a sample memory_id
# Replace with actual memory_id from your Omi app
test_payload = {
    "memory_id": "test_memory_123"
}

print("🧪 Testing webhook endpoint...")
print(f"Payload: {json.dumps(test_payload, indent=2)}")

try:
    response = requests.post(
        "http://localhost:8000/omi-webhook",
        json=test_payload,
        timeout=30
    )
    
    print(f"\n✅ Status Code: {response.status_code}")
    print(f"📦 Response: {json.dumps(response.json(), indent=2)}")
    
except Exception as e:
    print(f"\n❌ Error: {str(e)}")
