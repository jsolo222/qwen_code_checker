"""
Qwen Code Checker - Real-time code review for AI-generated code
Uses Qwen2.5-0.5B to review code against Universal Code Criticality Protocol

This is a standalone package that can be used independently or integrated into other systems.
"""

import os
import json
import re
import urllib.request
from typing import Dict, List, Optional, Tuple
from pathlib import Path

# Configuration
OLLAMA_HOST = 'http://localhost:11434'
QWEN_MODEL = 'qwen2.5:0.5b'

# Get the directory where this script is located
PACKAGE_DIR = Path(__file__).parent.absolute()


class QwenCodeChecker:
    """
    Code checker using Qwen to review code against UCCP.
    Acts as a reviewer, NOT an editor - returns feedback for the AI to fix.
    """
    
    def __init__(self, protocol_path: Optional[str] = None):
        """
        Initialize code checker.
        
        Args:
            protocol_path: Path to UCCP protocol file. If None, uses default in package.
        """
        if protocol_path is None:
            protocol_path = PACKAGE_DIR / 'UNIVERSAL_CODE_CRITICALITY_PROTOCOL.txt'
        
        self.protocol_path = protocol_path
        self.protocol_text = self._load_protocol()
        self.max_code_length = 8000  # Truncate very long code blocks
        
    def _load_protocol(self) -> str:
        """Load UCCP protocol document into memory"""
        try:
            protocol_file = Path(self.protocol_path)
            if protocol_file.exists():
                with open(protocol_file, 'r', encoding='utf-8') as f:
                    protocol = f.read()
                print(f"[Code Checker] ✅ Loaded UCCP protocol ({len(protocol)} chars)")
                return protocol
            else:
                print(f"[Code Checker] ⚠️ WARNING: Protocol file not found: {protocol_file}")
                return "No protocol loaded. Code reviews will be generic."
        except Exception as e:
            print(f"[Code Checker] ❌ Error loading protocol: {e}")
            return "Protocol load failed. Code reviews will be generic."
    
    def extract_code_blocks(self, text: str) -> List[Dict[str, str]]:
        """
        Extract code blocks from response text.
        Returns list of dicts with 'language', 'code', 'index'
        """
        code_blocks = []
        
        # Pattern for markdown code blocks: ```language\ncode\n```
        pattern = r'```(\w+)?\n(.*?)```'
        matches = re.finditer(pattern, text, re.DOTALL)
        
        for idx, match in enumerate(matches):
            language = match.group(1) or 'unknown'
            code = match.group(2).strip()
            
            if code:  # Only add non-empty blocks
                code_blocks.append({
                    'index': idx,
                    'language': language,
                    'code': code
                })
        
        return code_blocks
    
    def check_code(self, code: str, language: str = 'unknown') -> Dict[str, any]:
        """
        Use Qwen to check code against UCCP protocol.
        
        Args:
            code: The code to check
            language: Programming language (python, javascript, etc.)
        
        Returns:
        {
            'has_issues': bool,
            'issues': List[str],
            'feedback': str,
            'severity': 'critical'|'high'|'medium'|'low'|'none'
        }
        """
        # Truncate very long code (Qwen has context limits)
        code_to_check = code[:self.max_code_length]
        if len(code) > self.max_code_length:
            code_to_check += "\n[... code truncated for review ...]"
        
        # Use first 4000 chars of protocol (enough for principles)
        protocol_summary = self.protocol_text[:4000] if len(self.protocol_text) > 4000 else self.protocol_text
        
        # Build prompt for Qwen
        prompt = f"""You are a code reviewer following the Universal Code Criticality Protocol (UCCP).

PROTOCOL PRINCIPLES:
{protocol_summary}

Review the following {language} code for critical security, safety, and reliability issues:

```{language}
{code_to_check}
```

Review the code against these UCCP principles:
1. Assume Hostile Environment - Are inputs validated? Dependencies trusted?
2. Fail Safely - Does failure preserve safety and data integrity?
3. Defense in Depth - Are multiple security layers present?
4. Least Privilege - Are permissions minimal?
5. Complete Mediation - Is authorization checked every time?
6. Input Validation - Are all inputs validated and sanitized?
7. Output Encoding - Is output properly encoded to prevent injection?

Respond in JSON format:
{{
  "has_issues": true/false,
  "severity": "critical"/"high"/"medium"/"low"/"none",
  "issues": ["issue 1", "issue 2", ...],
  "feedback": "Summary feedback for the developer to fix these issues"
}}

If code is good, set has_issues: false, severity: "none"."""
        
        try:
            # Call Qwen via Ollama
            data = json.dumps({
                "model": QWEN_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {
                    "temperature": 0.2,  # Low temperature for consistent review
                    "num_predict": 500   # Enough for detailed feedback
                }
            }).encode('utf-8')
            
            req = urllib.request.Request(
                f"{OLLAMA_HOST}/api/generate",
                data=data,
                headers={'Content-Type': 'application/json'}
            )
            
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                response_text = result.get('response', '{}')
                
                # Parse JSON response
                try:
                    review = json.loads(response_text)
                    return review
                except json.JSONDecodeError:
                    # Fallback: try to extract JSON from text
                    json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                    if json_match:
                        review = json.loads(json_match.group(0))
                        return review
                    else:
                        # Last resort: create structured response from text
                        return {
                            'has_issues': 'issue' in response_text.lower() or 'error' in response_text.lower(),
                            'severity': 'medium',
                            'issues': [response_text],
                            'feedback': response_text
                        }
        
        except urllib.error.URLError as e:
            print(f"[Code Checker] ❌ Ollama connection error: {e}")
            return {
                'has_issues': False,
                'severity': 'none',
                'issues': [],
                'feedback': f'Code checker unavailable: Ollama not running or Qwen model not installed. Error: {e}'
            }
        except Exception as e:
            print(f"[Code Checker] ❌ Error checking code: {e}")
            return {
                'has_issues': False,
                'severity': 'none',
                'issues': [],
                'feedback': f'Code checker error: {e}'
            }
    
    def review_response(self, response_text: str) -> Dict[str, any]:
        """
        Review entire response for code blocks.
        
        Args:
            response_text: The full response text containing code blocks
        
        Returns:
        {
            'has_code': bool,
            'code_blocks': List[Dict],
            'has_issues': bool,
            'total_issues': int,
            'critical_issues': int,
            'feedback_messages': List[str]
        }
        """
        code_blocks = self.extract_code_blocks(response_text)
        
        if not code_blocks:
            return {
                'has_code': False,
                'code_blocks': [],
                'has_issues': False,
                'total_issues': 0,
                'critical_issues': 0,
                'feedback_messages': []
            }
        
        all_issues = []
        feedback_messages = []
        critical_count = 0
        high_count = 0
        
        print(f"[Code Checker] 🔍 Reviewing {len(code_blocks)} code block(s)...")
        
        # Check each code block
        for block in code_blocks:
            print(f"[Code Checker]   Checking {block['language']} block #{block['index']+1}...")
            review = self.check_code(block['code'], block['language'])
            
            if review.get('has_issues'):
                issues = review.get('issues', [])
                severity = review.get('severity', 'medium')
                
                all_issues.extend(issues)
                if severity == 'critical':
                    critical_count += len(issues)
                elif severity == 'high':
                    high_count += len(issues)
                
                # Create feedback message
                feedback = f"[CODE REVIEW - {block['language']} Block #{block['index']+1} - {severity.upper()}]: "
                feedback += review.get('feedback', 'Issues found. Please review.')
                
                if issues:
                    feedback += "\nSpecific issues:\n" + "\n".join(f"  • {issue}" for issue in issues[:5])  # Limit to 5 issues
                
                feedback_messages.append(feedback)
                print(f"[Code Checker]   ⚠️ Found {len(issues)} issue(s) ({severity})")
            else:
                print(f"[Code Checker]   ✅ No issues found")
        
        summary = f"Found {len(all_issues)} total issues ({critical_count} critical, {high_count} high) across {len(code_blocks)} code block(s)."
        
        return {
            'has_code': True,
            'code_blocks': code_blocks,
            'has_issues': len(all_issues) > 0,
            'total_issues': len(all_issues),
            'critical_issues': critical_count,
            'high_issues': high_count,
            'feedback_messages': feedback_messages,
            'review_summary': summary
        }
    
    def generate_fix_request(self, review_result: Dict) -> str:
        """
        Generate a message to send back to the AI requesting fixes.
        Qwen does NOT edit - it tells the AI what to fix.
        
        Args:
            review_result: Result from review_response()
        
        Returns:
            Formatted feedback message for the AI
        """
        if not review_result.get('has_issues'):
            return ""  # No issues, no fix needed
        
        feedback = review_result.get('feedback_messages', [])
        
        fix_request = "\n\n[CODE REVIEW FEEDBACK - ACTION REQUIRED]:\n"
        fix_request += f"A code review has identified {review_result.get('total_issues', 0)} issue(s) "
        fix_request += f"({review_result.get('critical_issues', 0)} critical) in the generated code.\n"
        fix_request += "Please revise the code to address the following:\n\n"
        
        for msg in feedback:
            fix_request += msg + "\n\n"
        
        fix_request += "Please provide corrected code that addresses all identified issues.\n"
        fix_request += "Do not explain the changes in detail - just provide the fixed code."
        
        return fix_request


# Global instance (singleton pattern)
_code_checker_instance = None

def get_code_checker(protocol_path: Optional[str] = None) -> QwenCodeChecker:
    """
    Get global code checker instance (singleton).
    
    Args:
        protocol_path: Optional path to protocol file (only used on first call)
    
    Returns:
        QwenCodeChecker instance
    """
    global _code_checker_instance
    if _code_checker_instance is None:
        _code_checker_instance = QwenCodeChecker(protocol_path)
    return _code_checker_instance

def check_response_for_code(response_text: str, protocol_path: Optional[str] = None) -> Dict[str, any]:
    """
    Main entry point: Check response for code issues.
    
    Args:
        response_text: The response text to check for code blocks
        protocol_path: Optional path to UCCP protocol file
    
    Returns:
        Review result dictionary
    """
    checker = get_code_checker(protocol_path)
    return checker.review_response(response_text)

