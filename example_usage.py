"""
Example Usage of Qwen Code Checker

This script demonstrates how to use the code checker.
"""

from qwen_code_checker import check_response_for_code, QwenCodeChecker, get_code_checker

def example_1_basic_usage():
    """Basic usage example"""
    print("=" * 60)
    print("Example 1: Basic Usage")
    print("=" * 60)
    
    response_text = """
Here's a Python function to process user input:

```python
def process_user_input(user_input):
    result = eval(user_input)  # Process input
    return result
```

This function processes any input the user provides.
"""
    
    result = check_response_for_code(response_text)
    
    print(f"\nHas Code: {result['has_code']}")
    print(f"Has Issues: {result['has_issues']}")
    print(f"Total Issues: {result['total_issues']}")
    print(f"Critical Issues: {result['critical_issues']}")
    
    if result['feedback_messages']:
        print("\nFeedback Messages:")
        for msg in result['feedback_messages']:
            print(f"\n{msg}")


def example_2_check_specific_code():
    """Check specific code block"""
    print("\n" + "=" * 60)
    print("Example 2: Check Specific Code")
    print("=" * 60)
    
    checker = get_code_checker()
    
    code = """
def login(username, password):
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    return execute(query)
"""
    
    review = checker.check_code(code, language='python')
    
    print(f"\nHas Issues: {review['has_issues']}")
    print(f"Severity: {review['severity']}")
    print(f"\nIssues Found:")
    for issue in review.get('issues', []):
        print(f"  • {issue}")
    print(f"\nFeedback:\n{review.get('feedback', 'No feedback')}")


def example_3_generate_fix_request():
    """Generate fix request for AI"""
    print("\n" + "=" * 60)
    print("Example 3: Generate Fix Request")
    print("=" * 60)
    
    response_text = """
```python
def handle_file_upload(filename):
    with open(filename, 'r') as f:
        return f.read()
```
"""
    
    result = check_response_for_code(response_text)
    
    if result['has_issues']:
        checker = get_code_checker()
        fix_request = checker.generate_fix_request(result)
        
        print("\nFix Request for AI:")
        print(fix_request)


def example_4_multiple_blocks():
    """Check response with multiple code blocks"""
    print("\n" + "=" * 60)
    print("Example 4: Multiple Code Blocks")
    print("=" * 60)
    
    response_text = """
Here are some functions:

```python
def process_data(data):
    return data
```

```javascript
function getUserInput() {
    return prompt("Enter data:");
}
```

```sql
SELECT * FROM users WHERE id = 1;
```
"""
    
    result = check_response_for_code(response_text)
    
    print(f"\nFound {len(result['code_blocks'])} code blocks")
    print(f"Total issues: {result['total_issues']}")
    print(f"Review summary: {result['review_summary']}")


if __name__ == '__main__':
    print("Qwen Code Checker - Example Usage\n")
    
    try:
        example_1_basic_usage()
        example_2_check_specific_code()
        example_3_generate_fix_request()
        example_4_multiple_blocks()
        
        print("\n" + "=" * 60)
        print("All examples completed!")
        print("=" * 60)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure:")
        print("  1. Ollama is running: ollama serve")
        print("  2. Qwen model is installed: ollama pull qwen2.5:0.5b")

