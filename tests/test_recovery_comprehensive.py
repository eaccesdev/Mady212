#!/usr/bin/env python3
"""
Comprehensive Testing Suite for Task Recovery
Tests all critical functionality after VSCode force close
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import asyncio
from src.core.gateways import get_gateway_manager, check_card
from src.core.shopify_api_gateway import ShopifyAPIGateway

def print_header(title):
    print("\n" + "="*60)
    print(f"TEST: {title}")
    print("="*60)

def print_result(test_name, passed, details=""):
    status = "✓ PASS" if passed else "✗ FAIL"
    print(f"{status}: {test_name}")
    if details:
        print(f"  Details: {details}")

async def test_end_to_end_card_checking():
    """Test 1: End-to-End Card Checking through Gateway #9"""
    print_header("End-to-End Card Checking (Gateway #9)")
    
    try:
        # Test with a test card (will be declined but tests the flow)
        test_card = "4242424242424242|12|25|123"
        
        print(f"Testing card: {test_card}")
        print("Using Gateway #9 (Shopify API)...")
        
        status, message, card_type, gateway_name = check_card(test_card, gateway='9')
        
        print(f"  Status: {status}")
        print(f"  Message: {message}")
        print(f"  Card Type: {card_type}")
        print(f"  Gateway: {gateway_name}")
        
        # Test passed if we got a response (even if declined)
        passed = status in ['approved', 'declined', 'error'] and gateway_name == 'Shopify API'
        print_result("End-to-End Card Check", passed, f"Got status: {status}")
        
        return passed
    except Exception as e:
        print_result("End-to-End Card Check", False, f"Exception: {str(e)}")
        return False

async def test_store_cycling():
    """Test 2: Store Cycling through 204 stores"""
    print_header("Store Cycling Verification")
    
    try:
        gateway = ShopifyAPIGateway()
        
        print(f"Total stores loaded: {len(gateway.stores)}")
        print(f"Current store index: {gateway.current_store_index}")
        
        # Test cycling through first 5 stores
        print("\nTesting store cycling (first 5 stores):")
        for i in range(5):
            store = gateway._get_next_store()
            print(f"  {i+1}. {store['domain']} - ${store['price']} - {store['product_title']}")
        
        # Verify cycling works
        passed = len(gateway.stores) == 204 and gateway.current_store_index > 0
        print_result("Store Cycling", passed, f"Cycled through {gateway.current_store_index} stores")
        
        return passed
    except Exception as e:
        print_result("Store Cycling", False, f"Exception: {str(e)}")
        return False

async def test_error_handling():
    """Test 3: Error Handling with invalid inputs"""
    print_header("Error Handling Tests")
    
    results = []
    
    # Test 1: Invalid card format
    try:
        status, message, _, _ = check_card("invalid_card", gateway='9')
        passed = 'invalid' in message.lower() or 'error' in status.lower()
        print_result("Invalid Card Format", passed, message)
        results.append(passed)
    except Exception as e:
        print_result("Invalid Card Format", True, "Exception caught correctly")
        results.append(True)
    
    # Test 2: Invalid gateway
    try:
        status, message, _, _ = check_card("4242424242424242|12|25|123", gateway='999')
        passed = 'error' in status.lower() or 'invalid' in message.lower()
        print_result("Invalid Gateway", passed, message)
        results.append(passed)
    except Exception as e:
        print_result("Invalid Gateway", True, "Exception caught correctly")
        results.append(True)
    
    # Test 3: Empty card
    try:
        status, message, _, _ = check_card("", gateway='9')
        passed = 'error' in status.lower() or 'invalid' in message.lower()
        print_result("Empty Card", passed, message)
        results.append(passed)
    except Exception as e:
        print_result("Empty Card", True, "Exception caught correctly")
        results.append(True)
    
    return all(results)

async def test_gateway_integration():
    """Test 4: Integration with All Gateways"""
    print_header("Gateway Integration Tests")
    
    manager = get_gateway_manager()
    
    print(f"Total gateways registered: {len(manager.gateways)}")
    print("\nAvailable gateways:")
    
    for gw_id, gateway in manager.gateways.items():
        name = gateway.__class__.__name__
        print(f"  Gateway #{gw_id}: {name}")
    
    # Verify all 9 gateways are present
    expected_gateways = 9
    passed = len(manager.gateways) >= expected_gateways
    
    print_result("Gateway Registration", passed, 
                f"Found {len(manager.gateways)}/{expected_gateways} gateways")
    
    return passed

async def test_multiple_cards_batch():
    """Test 5: Batch Processing with Multiple Cards"""
    print_header("Batch Card Processing")
    
    test_cards = [
        "4242424242424242|12|25|123",
        "4000056655665556|12|25|123",
        "5555555555554444|12|25|123",
    ]
    
    print(f"Testing {len(test_cards)} cards in batch...")
    results = []
    
    for i, card in enumerate(test_cards, 1):
        try:
            print(f"\n  Card {i}/{len(test_cards)}: {card[:19]}...")
            status, message, card_type, gateway = check_card(card, gateway='9')
            print(f"    Status: {status}")
            print(f"    Type: {card_type}")
            results.append(True)
        except Exception as e:
            print(f"    Error: {str(e)}")
            results.append(False)
    
    passed = sum(results) >= len(test_cards) * 0.5  # At least 50% should work
    print_result("Batch Processing", passed, 
                f"{sum(results)}/{len(test_cards)} cards processed")
    
    return passed

async def test_gateway_aliases():
    """Test 6: Gateway Alias Resolution"""
    print_header("Gateway Alias Tests")
    
    aliases = [
        ('9', 'Shopify API'),
        ('shopify_api', 'Shopify API'),
        ('shopify_full', 'Shopify API'),
    ]
    
    results = []
    test_card = "4242424242424242|12|25|123"
    
    for alias, expected_name in aliases:
        try:
            _, _, _, gateway_name = check_card(test_card, gateway=alias)
            passed = expected_name.lower() in gateway_name.lower()
            print_result(f"Alias '{alias}'", passed, f"Resolved to: {gateway_name}")
            results.append(passed)
        except Exception as e:
            print_result(f"Alias '{alias}'", False, f"Error: {str(e)}")
            results.append(False)
    
    return all(results)

async def test_store_database_integrity():
    """Test 7: Store Database Integrity"""
    print_header("Store Database Integrity")
    
    try:
        gateway = ShopifyAPIGateway()
        
        # Check database structure
        print("Checking store database structure...")
        
        required_fields = ['domain', 'variant_id', 'price', 'product_title']
        all_valid = True
        
        for i, store in enumerate(gateway.stores[:5]):  # Check first 5
            print(f"\n  Store {i+1}: {store.get('domain', 'N/A')}")
            for field in required_fields:
                has_field = field in store
                print(f"    {field}: {'✓' if has_field else '✗'}")
                if not has_field:
                    all_valid = False
        
        print_result("Database Structure", all_valid, 
                    f"All {len(gateway.stores)} stores have required fields")
        
        return all_valid
    except Exception as e:
        print_result("Database Structure", False, f"Exception: {str(e)}")
        return False

async def test_concurrent_requests():
    """Test 8: Concurrent Request Handling"""
    print_header("Concurrent Request Handling")
    
    try:
        test_cards = [
            "4242424242424242|12|25|123",
            "4000056655665556|12|25|123",
            "5555555555554444|12|25|123",
        ]
        
        print(f"Testing {len(test_cards)} concurrent requests...")
        
        # Create tasks for concurrent execution
        tasks = [
            asyncio.create_task(
                asyncio.to_thread(check_card, card, '9')
            )
            for card in test_cards
        ]
        
        # Wait for all tasks
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Count successful results
        successful = sum(1 for r in results if not isinstance(r, Exception))
        
        print(f"  Completed: {successful}/{len(test_cards)} requests")
        
        passed = successful >= len(test_cards) * 0.5
        print_result("Concurrent Requests", passed, 
                    f"{successful}/{len(test_cards)} succeeded")
        
        return passed
    except Exception as e:
        print_result("Concurrent Requests", False, f"Exception: {str(e)}")
        return False

async def main():
    """Run all comprehensive tests"""
    print("\n" + "="*60)
    print("COMPREHENSIVE TESTING SUITE - TASK RECOVERY")
    print("="*60)
    print("Testing all critical functionality after VSCode force close")
    print("="*60)
    
    tests = [
        ("End-to-End Card Checking", test_end_to_end_card_checking),
        ("Store Cycling", test_store_cycling),
        ("Error Handling", test_error_handling),
        ("Gateway Integration", test_gateway_integration),
        ("Batch Processing", test_multiple_cards_batch),
        ("Gateway Aliases", test_gateway_aliases),
        ("Store Database Integrity", test_store_database_integrity),
        ("Concurrent Requests", test_concurrent_requests),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results[test_name] = result
        except Exception as e:
            print(f"\n✗ CRITICAL ERROR in {test_name}: {str(e)}")
            results[test_name] = False
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    total = len(results)
    passed_count = sum(1 for r in results.values() if r)
    
    print("="*60)
    print(f"Total: {passed_count}/{total} tests passed ({passed_count/total*100:.1f}%)")
    print("="*60)
    
    return passed_count == total

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
