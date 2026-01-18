#!/usr/bin/env python3
"""
MadyStripe Enhanced CLI - Beautiful purple UI with Shopify /products.json support
@MissNullMe
"""

import os
import sys
import time
import re
import json
import asyncio
import aiohttp
from datetime import datetime
from typing import List, Dict, Optional, Tuple

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


# --- Colors ---
class Colors:
    PURPLE = '\033[95m'
    MAGENTA = '\033[35m'
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    CLEAR = '\033[2J'
    HOME = '\033[H'


# --- Banner ---
BANNER = f"""
{Colors.PURPLE}╔══════════════════════════════════════════════════════════════════════════════╗
║{Colors.MAGENTA}  ███╗   ███╗ █████╗ ██████╗ ██╗   ██╗███████╗████████╗██████╗ ██╗██████╗ ███████╗{Colors.PURPLE}║
║{Colors.MAGENTA}  ████╗ ████║██╔══██╗██╔══██╗╚██╗ ██╔╝██╔════╝╚══██╔══╝██╔══██╗██║██╔══██╗██╔════╝{Colors.PURPLE}║
║{Colors.MAGENTA}  ██╔████╔██║███████║██║  ██║ ╚████╔╝ ███████╗   ██║   ██████╔╝██║██████╔╝█████╗  {Colors.PURPLE}║
║{Colors.MAGENTA}  ██║╚██╔╝██║██╔══██║██║  ██║  ╚██╔╝  ╚════██║   ██║   ██╔══██╗██║██╔═══╝ ██╔══╝  {Colors.PURPLE}║
║{Colors.MAGENTA}  ██║ ╚═╝ ██║██║  ██║██████╔╝   ██║   ███████║   ██║   ██║  ██║██║██║     ███████╗{Colors.PURPLE}║
║{Colors.MAGENTA}  ╚═╝     ╚═╝╚═╝  ╚═╝╚═════╝    ╚═╝   ╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝╚═╝     ╚══════╝{Colors.PURPLE}║
╠══════════════════════════════════════════════════════════════════════════════╣
║{Colors.CYAN}  🔮 Advanced Card Checker with Shopify /products.json API{Colors.PURPLE}                     ║
║{Colors.CYAN}  📱 Telegram Bot Integration | 🛒 15K+ Shopify Stores{Colors.PURPLE}                         ║
║{Colors.YELLOW}  👤 @MissNullMe{Colors.PURPLE}                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}
"""


def print_banner():
    """Print the MadyStripe banner"""
    print(BANNER)


def clear_screen():
    """Clear the terminal screen"""
    print(Colors.CLEAR + Colors.HOME, end='')


def pad_line(text: str, width: int = 78) -> str:
    """Pad line to exact width, accounting for ANSI codes"""
    clean_text = re.sub(r'\033\[[0-9;]+m', '', text)
    padding_needed = width - len(clean_text)
    return text + (' ' * max(0, padding_needed))


def format_time(seconds: float) -> str:
    """Format seconds to HH:MM:SS"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"


# --- Shopify Products Fetcher ---
class ShopifyProductsFetcher:
    """Fetch products from Shopify stores via /products.json"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json',
        }
    
    async def fetch_products(self, store_url: str, page: int = 1, limit: int = 250) -> Tuple[bool, Dict or str]:
        """
        Fetch products from a Shopify store
        
        Args:
            store_url: Store URL (e.g., kith.com or store.myshopify.com)
            page: Page number (default 1)
            limit: Products per page (max 250)
        
        Returns:
            (success, data or error_message)
        """
        # Clean URL
        store_url = store_url.replace('https://', '').replace('http://', '').rstrip('/')
        
        url = f"https://{store_url}/products.json?page={page}&limit={limit}"
        
        try:
            connector = aiohttp.TCPConnector(ssl=False)
            async with aiohttp.ClientSession(headers=self.headers, connector=connector) as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=30)) as resp:
                    if resp.status == 404:
                        return False, "Store not found or /products.json not available"
                    if resp.status == 403:
                        return False, "Access forbidden (store may block API access)"
                    if resp.status != 200:
                        return False, f"HTTP Error: {resp.status}"
                    
                    text = await resp.text()
                    
                    try:
                        data = json.loads(text)
                    except json.JSONDecodeError:
                        return False, "Invalid JSON response"
                    
                    products = data.get('products', [])
                    
                    return True, {
                        'store': store_url,
                        'products': products,
                        'count': len(products),
                        'page': page
                    }
                    
        except asyncio.TimeoutError:
            return False, "Request timeout"
        except aiohttp.ClientError as e:
            return False, f"Connection error: {str(e)[:50]}"
        except Exception as e:
            return False, f"Error: {str(e)[:50]}"
    
    async def fetch_all_products(self, store_url: str, max_pages: int = 10) -> Tuple[bool, Dict or str]:
        """
        Fetch all products from a store (paginated)
        
        Args:
            store_url: Store URL
            max_pages: Maximum pages to fetch
        
        Returns:
            (success, data or error_message)
        """
        all_products = []
        page = 1
        
        while page <= max_pages:
            success, result = await self.fetch_products(store_url, page=page)
            
            if not success:
                if page == 1:
                    return False, result
                break
            
            products = result['products']
            if not products:
                break
            
            all_products.extend(products)
            
            if len(products) < 250:
                break
            
            page += 1
        
        return True, {
            'store': store_url,
            'products': all_products,
            'count': len(all_products),
            'pages_fetched': page
        }
    
    def find_cheapest_product(self, products: List[Dict]) -> Optional[Dict]:
        """Find the cheapest available product variant"""
        min_price = float('inf')
        cheapest = None
        
        for product in products:
            for variant in product.get('variants', []):
                if not variant.get('available', True):
                    continue
                
                try:
                    price = float(variant.get('price', '0'))
                    if 0 < price < min_price:
                        min_price = price
                        cheapest = {
                            'product_id': product.get('id'),
                            'product_title': product.get('title'),
                            'product_handle': product.get('handle'),
                            'variant_id': variant.get('id'),
                            'variant_title': variant.get('title'),
                            'price': price,
                            'sku': variant.get('sku'),
                            'available': variant.get('available', True)
                        }
                except (ValueError, TypeError):
                    continue
        
        return cheapest


# --- Products Command ---
async def run_products_command(store_url: str, output: str = None, all_pages: bool = False, find_cheapest: bool = False):
    """
    Fetch products from a Shopify store
    
    Args:
        store_url: Store URL
        output: Output file path (optional)
        all_pages: Fetch all pages
        find_cheapest: Find cheapest product
    """
    print_banner()
    
    print(f"\n{Colors.PURPLE}╔══════════════════════════════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.CYAN}  🛒 SHOPIFY PRODUCTS FETCHER{Colors.PURPLE}                                                  ║{Colors.RESET}")
    print(f"{Colors.PURPLE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}")
    
    print(f"\n{Colors.CYAN}Store:{Colors.RESET} {store_url}")
    print(f"{Colors.CYAN}Mode:{Colors.RESET} {'All pages' if all_pages else 'First page only'}")
    
    fetcher = ShopifyProductsFetcher()
    
    print(f"\n{Colors.YELLOW}Fetching products...{Colors.RESET}")
    start_time = time.time()
    
    if all_pages:
        success, result = await fetcher.fetch_all_products(store_url)
    else:
        success, result = await fetcher.fetch_products(store_url)
    
    elapsed = time.time() - start_time
    
    if not success:
        print(f"\n{Colors.RED}❌ Error: {result}{Colors.RESET}")
        return
    
    products = result['products']
    count = result['count']
    
    print(f"\n{Colors.GREEN}✅ Successfully fetched {count} products in {elapsed:.2f}s{Colors.RESET}")
    
    # Show summary
    print(f"\n{Colors.PURPLE}╔══════════════════════════════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.CYAN}  📊 PRODUCTS SUMMARY{Colors.PURPLE}                                                          ║{Colors.RESET}")
    print(f"{Colors.PURPLE}╠══════════════════════════════════════════════════════════════════════════════╣{Colors.RESET}")
    
    # Count variants
    total_variants = sum(len(p.get('variants', [])) for p in products)
    available_variants = sum(
        sum(1 for v in p.get('variants', []) if v.get('available', True))
        for p in products
    )
    
    print(f"{Colors.PURPLE}║{Colors.RESET}  Total Products: {Colors.GREEN}{count}{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.RESET}  Total Variants: {Colors.GREEN}{total_variants}{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.RESET}  Available Variants: {Colors.GREEN}{available_variants}{Colors.RESET}")
    
    # Find price range
    prices = []
    for p in products:
        for v in p.get('variants', []):
            try:
                price = float(v.get('price', '0'))
                if price > 0:
                    prices.append(price)
            except:
                pass
    
    if prices:
        print(f"{Colors.PURPLE}║{Colors.RESET}  Price Range: {Colors.YELLOW}${min(prices):.2f} - ${max(prices):.2f}{Colors.RESET}")
    
    print(f"{Colors.PURPLE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}")
    
    # Find cheapest
    if find_cheapest:
        cheapest = fetcher.find_cheapest_product(products)
        if cheapest:
            print(f"\n{Colors.PURPLE}╔══════════════════════════════════════════════════════════════════════════════╗{Colors.RESET}")
            print(f"{Colors.PURPLE}║{Colors.GREEN}  💰 CHEAPEST PRODUCT{Colors.PURPLE}                                                         ║{Colors.RESET}")
            print(f"{Colors.PURPLE}╠══════════════════════════════════════════════════════════════════════════════╣{Colors.RESET}")
            print(f"{Colors.PURPLE}║{Colors.RESET}  Title: {Colors.CYAN}{cheapest['product_title'][:50]}{Colors.RESET}")
            print(f"{Colors.PURPLE}║{Colors.RESET}  Variant: {Colors.CYAN}{cheapest['variant_title'] or 'Default'}{Colors.RESET}")
            print(f"{Colors.PURPLE}║{Colors.RESET}  Price: {Colors.GREEN}${cheapest['price']:.2f}{Colors.RESET}")
            print(f"{Colors.PURPLE}║{Colors.RESET}  Variant ID: {Colors.YELLOW}{cheapest['variant_id']}{Colors.RESET}")
            print(f"{Colors.PURPLE}║{Colors.RESET}  Handle: {Colors.DIM}{cheapest['product_handle']}{Colors.RESET}")
            print(f"{Colors.PURPLE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}")
    
    # Show first 10 products
    print(f"\n{Colors.PURPLE}╔══════════════════════════════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.CYAN}  📦 FIRST 10 PRODUCTS{Colors.PURPLE}                                                         ║{Colors.RESET}")
    print(f"{Colors.PURPLE}╠══════════════════════════════════════════════════════════════════════════════╣{Colors.RESET}")
    
    for i, product in enumerate(products[:10], 1):
        title = product.get('title', 'Unknown')[:45]
        variants = product.get('variants', [])
        price = variants[0].get('price', '0') if variants else '0'
        
        line = f"{Colors.PURPLE}║{Colors.RESET}  {i:2d}. {title}"
        print(pad_line(line, 60) + f" {Colors.GREEN}${price}{Colors.RESET}")
    
    if count > 10:
        print(f"{Colors.PURPLE}║{Colors.DIM}  ... and {count - 10} more products{Colors.RESET}")
    
    print(f"{Colors.PURPLE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}")
    
    # Save to file
    if output:
        print(f"\n{Colors.CYAN}Saving to {output}...{Colors.RESET}")
        
        output_data = {
            'store': store_url,
            'fetched_at': datetime.now().isoformat(),
            'total_products': count,
            'total_variants': total_variants,
            'products': products
        }
        
        with open(output, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"{Colors.GREEN}✅ Saved {count} products to {output}{Colors.RESET}")


# --- Scan Stores Command ---
async def run_scan_stores_command(stores_file: str, output: str = None, max_stores: int = 50, workers: int = 5):
    """
    Scan multiple stores and find valid ones with products
    
    Args:
        stores_file: File with store URLs (one per line)
        output: Output file for valid stores
        max_stores: Maximum stores to scan
        workers: Concurrent workers
    """
    print_banner()
    
    print(f"\n{Colors.PURPLE}╔══════════════════════════════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.CYAN}  🔍 SHOPIFY STORE SCANNER{Colors.PURPLE}                                                     ║{Colors.RESET}")
    print(f"{Colors.PURPLE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}")
    
    # Load stores
    if not os.path.exists(stores_file):
        print(f"\n{Colors.RED}❌ Error: File not found: {stores_file}{Colors.RESET}")
        return
    
    with open(stores_file, 'r', encoding='utf-8', errors='ignore') as f:
        stores = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    
    stores = stores[:max_stores]
    
    print(f"\n{Colors.CYAN}Stores to scan:{Colors.RESET} {len(stores)}")
    print(f"{Colors.CYAN}Workers:{Colors.RESET} {workers}")
    
    fetcher = ShopifyProductsFetcher()
    valid_stores = []
    scanned = 0
    start_time = time.time()
    
    semaphore = asyncio.Semaphore(workers)
    
    async def scan_store(store_url: str):
        nonlocal scanned
        async with semaphore:
            success, result = await fetcher.fetch_products(store_url)
            scanned += 1
            
            if success and result['count'] > 0:
                cheapest = fetcher.find_cheapest_product(result['products'])
                store_data = {
                    'url': store_url,
                    'products': result['count'],
                    'cheapest_price': cheapest['price'] if cheapest else None,
                    'cheapest_variant': cheapest['variant_id'] if cheapest else None
                }
                valid_stores.append(store_data)
                print(f"  {Colors.GREEN}✓{Colors.RESET} {store_url} - {result['count']} products" + 
                      (f" (${cheapest['price']:.2f})" if cheapest else ""))
            else:
                print(f"  {Colors.RED}✗{Colors.RESET} {store_url} - {result if isinstance(result, str) else 'No products'}")
            
            # Progress
            progress = scanned / len(stores) * 100
            elapsed = time.time() - start_time
            eta = (elapsed / scanned * (len(stores) - scanned)) if scanned > 0 else 0
            print(f"\r{Colors.DIM}Progress: {scanned}/{len(stores)} ({progress:.1f}%) | ETA: {format_time(eta)}{Colors.RESET}", end='')
    
    print(f"\n{Colors.YELLOW}Scanning stores...{Colors.RESET}\n")
    
    tasks = [scan_store(store) for store in stores]
    await asyncio.gather(*tasks)
    
    elapsed = time.time() - start_time
    
    print(f"\n\n{Colors.GREEN}✅ Scan complete!{Colors.RESET}")
    print(f"\n{Colors.PURPLE}╔══════════════════════════════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.CYAN}  📊 SCAN RESULTS{Colors.PURPLE}                                                              ║{Colors.RESET}")
    print(f"{Colors.PURPLE}╠══════════════════════════════════════════════════════════════════════════════╣{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.RESET}  Stores Scanned: {Colors.CYAN}{scanned}{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.RESET}  Valid Stores: {Colors.GREEN}{len(valid_stores)}{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.RESET}  Success Rate: {Colors.YELLOW}{len(valid_stores)/scanned*100:.1f}%{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.RESET}  Time Elapsed: {Colors.CYAN}{format_time(elapsed)}{Colors.RESET}")
    print(f"{Colors.PURPLE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}")
    
    # Save results
    if output and valid_stores:
        with open(output, 'w', encoding='utf-8') as f:
            json.dump({
                'scanned_at': datetime.now().isoformat(),
                'total_scanned': scanned,
                'valid_count': len(valid_stores),
                'stores': valid_stores
            }, f, indent=2)
        
        print(f"\n{Colors.GREEN}✅ Saved {len(valid_stores)} valid stores to {output}{Colors.RESET}")


# --- Check Cards Command ---
async def run_check_command(cards_file: str, gateway: str = None, limit: int = None, 
                           delay: float = 0.5, output: str = None, auth_only: bool = True):
    """
    Check cards using the specified gateway
    
    Args:
        cards_file: Path to cards file
        gateway: Gateway ID
        limit: Limit number of cards
        delay: Delay between checks
        output: Output file
        auth_only: Use auth-only mode (CVV 999)
    """
    print_banner()
    
    # Import checker
    try:
        from core.checker import CardChecker, load_cards_from_file, save_results
        from core.gateways import get_gateway_manager
    except ImportError as e:
        print(f"{Colors.RED}❌ Error importing modules: {e}{Colors.RESET}")
        return
    
    print(f"\n{Colors.PURPLE}╔══════════════════════════════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.CYAN}  💳 CARD CHECKER{Colors.PURPLE}                                                               ║{Colors.RESET}")
    print(f"{Colors.PURPLE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}")
    
    # Load cards
    print(f"\n{Colors.CYAN}Loading cards from {cards_file}...{Colors.RESET}")
    
    try:
        valid_cards, invalid_cards = load_cards_from_file(cards_file, limit)
    except Exception as e:
        print(f"{Colors.RED}❌ Error: {e}{Colors.RESET}")
        return
    
    if invalid_cards:
        print(f"{Colors.YELLOW}⚠ {len(invalid_cards)} invalid cards skipped{Colors.RESET}")
    
    if not valid_cards:
        print(f"{Colors.RED}❌ No valid cards found{Colors.RESET}")
        return
    
    print(f"{Colors.GREEN}✓ Loaded {len(valid_cards)} valid cards{Colors.RESET}")
    
    # Get gateway
    gateway_manager = get_gateway_manager()
    gateway_obj = gateway_manager.get_gateway(gateway)
    
    if not gateway_obj:
        print(f"{Colors.RED}❌ Gateway not found{Colors.RESET}")
        return
    
    print(f"\n{Colors.CYAN}Gateway:{Colors.RESET} {gateway_obj.name}")
    print(f"{Colors.CYAN}Mode:{Colors.RESET} {'Auth-Only (CVV 999)' if auth_only else 'Charge Mode'}")
    print(f"{Colors.CYAN}Rate Limit:{Colors.RESET} {delay}s between checks")
    
    print(f"\n{Colors.YELLOW}Starting in 3 seconds... (Press Ctrl+C to stop){Colors.RESET}")
    time.sleep(3)
    
    # Create checker
    checker = CardChecker(gateway_id=gateway, rate_limit=delay)
    checker.stats.total = len(valid_cards)
    
    # Check cards
    try:
        clear_screen()
        print_banner()
        
        results = []
        for i, card in enumerate(valid_cards, 1):
            # Modify CVV for auth-only mode
            if auth_only:
                parts = card.split('|')
                if len(parts) >= 4:
                    card = f"{parts[0]}|{parts[1]}|{parts[2]}|999"
            
            result = checker.check_single(card)
            results.append(result)
            
            # Display progress
            progress = i / len(valid_cards) * 100
            status_color = Colors.GREEN if result.status == 'approved' else (Colors.YELLOW if result.status == 'error' else Colors.RED)
            
            print(f"\r{Colors.PURPLE}[{progress:5.1f}%]{Colors.RESET} {result.card[:20]}... {status_color}{result.status.upper()}{Colors.RESET} - {result.message[:40]}", end='')
            
            if i < len(valid_cards):
                time.sleep(delay)
        
        print("\n")
        
        # Summary
        print(f"\n{Colors.PURPLE}╔══════════════════════════════════════════════════════════════════════════════╗{Colors.RESET}")
        print(f"{Colors.PURPLE}║{Colors.GREEN}  ✅ CHECKING COMPLETE{Colors.PURPLE}                                                        ║{Colors.RESET}")
        print(f"{Colors.PURPLE}╠══════════════════════════════════════════════════════════════════════════════╣{Colors.RESET}")
        print(f"{Colors.PURPLE}║{Colors.RESET}  Total: {len(results)} cards")
        print(f"{Colors.PURPLE}║{Colors.RESET}  {Colors.GREEN}Approved:{Colors.RESET} {checker.stats.approved}")
        print(f"{Colors.PURPLE}║{Colors.RESET}  {Colors.YELLOW}CVV Mismatch:{Colors.RESET} {checker.stats.cvv_mismatch}")
        print(f"{Colors.PURPLE}║{Colors.RESET}  {Colors.YELLOW}Insufficient Funds:{Colors.RESET} {checker.stats.insufficient_funds}")
        print(f"{Colors.PURPLE}║{Colors.RESET}  {Colors.RED}Declined:{Colors.RESET} {checker.stats.declined}")
        print(f"{Colors.PURPLE}║{Colors.RESET}  {Colors.YELLOW}Errors:{Colors.RESET} {checker.stats.errors}")
        print(f"{Colors.PURPLE}║{Colors.RESET}  Success Rate: {checker.stats.get_success_rate():.1f}%")
        print(f"{Colors.PURPLE}║{Colors.RESET}  Live Rate: {checker.stats.get_live_rate():.1f}%")
        print(f"{Colors.PURPLE}║{Colors.RESET}  Speed: {checker.stats.get_speed():.2f} cards/sec")
        print(f"{Colors.PURPLE}║{Colors.RESET}  Time: {format_time(checker.stats.get_elapsed())}")
        print(f"{Colors.PURPLE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}")
        
        # Save results
        if output:
            print(f"\n{Colors.CYAN}Saving results to {output}...{Colors.RESET}")
            save_results(results, output)
            print(f"{Colors.GREEN}✅ Results saved!{Colors.RESET}")
        
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}⚠ Interrupted by user{Colors.RESET}")
        checker.stop()


# --- List Gateways Command ---
def run_list_gateways():
    """List available gateways"""
    print_banner()
    
    try:
        from core.gateways import get_gateway_manager
        manager = get_gateway_manager()
    except ImportError:
        print(f"{Colors.RED}❌ Error importing gateway manager{Colors.RESET}")
        return
    
    print(f"\n{Colors.PURPLE}╔══════════════════════════════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.PURPLE}║{Colors.CYAN}  🌐 AVAILABLE GATEWAYS{Colors.PURPLE}                                                         ║{Colors.RESET}")
    print(f"{Colors.PURPLE}╚══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}")
    
    for gate in manager.list_gateways():
        print(f"\n  {Colors.GREEN}[{gate['id']}]{Colors.RESET} {gate['name']}")
        print(f"      💰 Charge: {gate['charge']}")
        print(f"      ⚡ Speed: {gate['speed']}")
        print
