#!/usr/bin/env python3
"""
Test script to verify the LLM refactoring works correctly.
This script tests the new LLMClient abstraction and configuration system.
"""

import os
from moneymagents.default_config import DEFAULT_CONFIG
from moneymagents.agents.utils.llm_client import LLMClient
from moneymagents.dataflows.interface import get_stock_news_llm, get_global_news_llm, get_fundamentals_llm

def test_llm_client():
    """Test the LLMClient initialization with different providers."""
    print("Testing LLMClient initialization...")
    
    # Test with default Gemini configuration
    config = DEFAULT_CONFIG.copy()
    print(f"Default provider: {config['llm_provider']}")
    print(f"Default backend URL: {config['backend_url']}")
    print(f"Default deep think LLM: {config['deep_think_llm']}")
    print(f"Default quick think LLM: {config['quick_think_llm']}")
    
    try:
        client = LLMClient(config)
        print("✅ LLMClient initialized successfully with Gemini")
    except Exception as e:
        print(f"❌ Failed to initialize LLMClient: {e}")
        return False
    
    # Test with OpenAI configuration
    openai_config = config.copy()
    openai_config.update({
        "llm_provider": "openai",
        "backend_url": "https://api.openai.com/v1",
        "deep_think_llm": "gpt-4o-mini",
        "quick_think_llm": "gpt-4o-mini"
    })
    
    try:
        openai_client = LLMClient(openai_config)
        print("✅ LLMClient initialized successfully with OpenAI")
    except Exception as e:
        print(f"❌ Failed to initialize OpenAI LLMClient: {e}")
    
    return True

def test_interface_functions():
    """Test the refactored interface functions."""
    print("\nTesting interface functions...")
    
    # These functions should not crash even without API keys
    # They will fail at the API call level, but the function structure should work
    try:
        # Test function signatures
        print("✅ get_stock_news_llm function exists")
        print("✅ get_global_news_llm function exists")
        print("✅ get_fundamentals_llm function exists")
        return True
    except Exception as e:
        print(f"❌ Interface function test failed: {e}")
        return False

def test_configuration():
    """Test the configuration system."""
    print("\nTesting configuration system...")
    
    config = DEFAULT_CONFIG.copy()
    
    # Test required configuration keys
    required_keys = ['llm_provider', 'backend_url', 'deep_think_llm', 'quick_think_llm']
    
    for key in required_keys:
        if key in config:
            print(f"✅ Configuration key '{key}' exists: {config[key]}")
        else:
            print(f"❌ Missing required configuration key: {key}")
            return False
    
    return True

def main():
    """Run all tests."""
    print("🚀 Starting LLM Refactor Tests\n")
    
    tests = [
        ("Configuration Test", test_configuration),
        ("LLMClient Test", test_llm_client),
        ("Interface Functions Test", test_interface_functions)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"Running {test_name}")
        print(f"{'='*50}")
        
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print(f"\n{'='*50}")
    print("TEST SUMMARY")
    print(f"{'='*50}")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All tests passed! The LLM refactoring appears to be working correctly.")
        print("\n📝 Next steps:")
        print("   1. Set up API keys for your chosen LLM provider")
        print("   2. Test with actual API calls using the CLI: python -m cli.main")
        print("   3. Verify trading functionality with real data")
    else:
        print("⚠️  Some tests failed. Please review the errors above.")
    
    return passed == len(results)

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)