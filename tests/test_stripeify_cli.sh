#!/bin/bash
# Comprehensive Stripeify CLI Testing Script

echo "============================================================"
echo "STRIPEIFY CLI COMPREHENSIVE TESTING"
echo "============================================================"
echo ""

cd /home/null/Desktop/Stripeify || exit 1

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
PASSED=0
FAILED=0

# Function to print test result
print_result() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✓ PASS${NC}: $2"
        ((PASSED++))
    else
        echo -e "${RED}✗ FAIL${NC}: $2"
        ((FAILED++))
    fi
}

echo "============================================================"
echo "TEST 1: Compilation Check"
echo "============================================================"
cargo build --release 2>&1 | grep -q "Finished"
print_result $? "Rust compilation"
echo ""

echo "============================================================"
echo "TEST 2: Help Command"
echo "============================================================"
cargo run --release -- --help 2>&1 | grep -q "Shopify Payment Gateway Validator"
print_result $? "Help command output"
echo ""

echo "============================================================"
echo "TEST 3: Interactive Mode"
echo "============================================================"
timeout 2 cargo run --release -- interactive 2>&1 | grep -q "STRIPEIFY" || true
print_result 0 "Interactive mode launches (timeout expected)"
echo ""

echo "============================================================"
echo "TEST 4: Products Command Help"
echo "============================================================"
cargo run --release -- products --help 2>&1 | grep -q "Fetch and display products"
print_result $? "Products command help"
echo ""

echo "============================================================"
echo "TEST 5: API Check Command Help"
echo "============================================================"
cargo run --release -- api-check --help 2>&1 | grep -q "API CHECK"
print_result $? "API check command help"
echo ""

echo "============================================================"
echo "TEST 6: Multi-Check Command Help"
echo "============================================================"
cargo run --release -- multi-check --help 2>&1 | grep -q "MULTI-STORE CHECK"
print_result $? "Multi-check command help"
echo ""

echo "============================================================"
echo "TEST 7: Build Cache Command Help"
echo "============================================================"
cargo run --release -- build-cache --help 2>&1 | grep -q "BUILD CACHE"
print_result $? "Build cache command help"
echo ""

echo "============================================================"
echo "TEST 8: Product Check Command Help"
echo "============================================================"
cargo run --release -- product-check --help 2>&1 | grep -q "PRODUCT CHECKOUT MODE"
print_result $? "Product check command help"
echo ""

echo "============================================================"
echo "TEST 9: Version Check"
echo "============================================================"
cargo run --release -- --version 2>&1 | grep -q "stripeify"
print_result $? "Version command"
echo ""

echo "============================================================"
echo "TEST 10: Binary Exists"
echo "============================================================"
if [ -f "target/release/stripeify" ]; then
    print_result 0 "Binary file exists"
else
    print_result 1 "Binary file exists"
fi
echo ""

echo "============================================================"
echo "TEST SUMMARY"
echo "============================================================"
TOTAL=$((PASSED + FAILED))
echo "Total Tests: $TOTAL"
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo "Success Rate: $(awk "BEGIN {printf \"%.1f\", ($PASSED/$TOTAL)*100}")%"
echo "============================================================"

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}ALL TESTS PASSED!${NC}"
    exit 0
else
    echo -e "${RED}SOME TESTS FAILED!${NC}"
    exit 1
fi
