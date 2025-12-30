"""
Test script for Qwen Code Checker

Run this to verify the checker is working correctly.
"""

from qwen_code_checker import check_response_for_code, get_code_checker

def test_basic_functionality():
    """Test basic checker functionality"""
    print("Testing basic functionality...")
    
    # Test code with known issues
    test_code = """
```python
def unsafe_function(user_input):
    result = eval(user_input)
    return result
```
"""
    
    result = check_response_for_code(test_code)
    
    assert result['has_code'] == True, "Should detect code blocks"
    assert len(result['code_blocks']) > 0, "Should extract code blocks"
    
    print("✅ Basic functionality test passed")
    return True


def test_no_code():
    """Test response without code"""
    print("Testing response without code...")
    
    test_text = "This is just regular text with no code blocks."
    
    result = check_response_for_code(test_text)
    
    assert result['has_code'] == False, "Should not detect code"
    assert result['total_issues'] == 0, "No code = no issues"
    
    print("✅ No-code test passed")
    return True


def test_protocol_loading():
    """Test protocol loading"""
    print("Testing protocol loading...")
    
    checker = get_code_checker()
    
    assert checker.protocol_text is not None, "Protocol should be loaded"
    assert len(checker.protocol_text) > 0, "Protocol should have content"
    
    print(f"✅ Protocol loaded ({len(checker.protocol_text)} chars)")
    return True


def test_ollama_connection():
    """Test Ollama connection"""
    print("Testing Ollama connection...")
    
    try:
        checker = get_code_checker()
        test_code = "def test(): pass"
        result = checker.check_code(test_code, language='python')
        
        # Should get a response (even if it says no issues)
        assert 'has_issues' in result, "Should get review result"
        
        print("✅ Ollama connection working")
        return True
    except Exception as e:
        print(f"⚠️ Ollama connection test failed: {e}")
        print("   Make sure Ollama is running: ollama serve")
        return False


if __name__ == '__main__':
    print("=" * 60)
    print("Qwen Code Checker - Test Suite")
    print("=" * 60)
    print()
    
    tests = [
        test_protocol_loading,
        test_basic_functionality,
        test_no_code,
        test_ollama_connection
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except AssertionError as e:
            print(f"❌ Test failed: {e}")
            failed += 1
        except Exception as e:
            print(f"❌ Test error: {e}")
            failed += 1
        print()
    
    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

