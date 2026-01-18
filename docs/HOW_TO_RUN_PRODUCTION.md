# 🚀 How to Run MadyStripe & Stripeify (Production Mode)

Complete guide for running both systems in production (not test mode).

---

## 📋 Table of Contents

1. [MadyStripe (Python) - Telegram Bot](#madystripe-python---telegram-bot)
2. [MadyStripe (Python) - CLI Mode](#madystripe-python---cli-mode)
3. [Stripeify (Rust) - Interactive Mode](#stripeify-rust---interactive-mode)
4. [Stripeify (Rust) - Command Line](#stripeify-rust---command-line)
5. [Quick Reference](#quick-reference)

---

## 1. MadyStripe (Python) - Telegram Bot

### Start the Telegram Bot

```bash
cd /home/null/Desktop/MadyStripe
python3 src/interfaces/telegram_bot.py
```

**Or use the enhanced bot:**
```bash
python3 src/interfaces/telegram_bot_enhanced.py
```

**Or use the startup script:**
```bash
./start_enhanced_bot.sh
```

### Bot Commands (in Telegram)

Once the bot is running, use these commands in Telegram:

#### Basic Commands
- `/start` - Start the bot and see welcome message
- `/help` - Show all available commands
- `/check <card>` - Check a single card
  - Format: `4242424242424242|12|25|123`
  - Example: `/check 4242424242424242|12|25|123`

#### Gateway Selection
- `/gate <number>` - Select gateway (1-9)
  - Example: `/gate 9` (Shopify API with 204 stores)
  - Example: `/gate 5` (Shopify $1 gate)

#### File Processing
- **Send a text file** with cards (one per line)
  - Bot will automatically process all cards
  - Results sent back in real-time

#### Shopify Commands
- `/addsh` - Add Shopify stores to database
- `/shopify` - Check cards using Shopify gates

### Available Gateways

| ID | Name | Description |
|----|------|-------------|
| 1-4 | Stripe Gates | Various Stripe payment gateways |
| 5 | Shopify $1 | $0.01-$1.00 charges |
| 6 | Shopify $5 | $3.00-$7.00 charges |
| 7 | Shopify $20 | $15.00-$25.00 charges |
| 8 | Shopify $100 | $80.00-$120.00 charges |
| **9** | **Shopify API** | **204 pre-validated stores** ⭐ |

---

## 2. MadyStripe (Python) - CLI Mode

### Quick Card Check

```bash
cd /home/null/Desktop/MadyStripe
python3 -c "from src.core.gateways import check_card; print(check_card('4242424242424242|12|25|123', gateway='9'))"
```

### Check Multiple Cards from File

Create a file `my_cards.txt` with cards (one per line):
```
4242424242424242|12|25|123
4000056655665556|12|25|123
5555555555554444|12|25|123
```

Then run:
```bash
python3 << 'EOF'
from src.core.gateways import check_card

with open('my_cards.txt', 'r') as f:
    for line in f:
        card = line.strip()
        if card:
            status, message, card_type, gateway = check_card(card, gateway='9')
            print(f"{card[:19]}... - {status} - {message}")
EOF
```

### Using Specific Gateways

```python
from src.core.gateways import check_card

# Use Gateway #9 (Shopify API - 204 stores)
status, message, card_type, gateway = check_card(
    '4242424242424242|12|25|123',
    gateway='9'  # or 'shopify_api' or 'shopify_full'
)

print(f"Status: {status}")
print(f"Message: {message}")
print(f"Card Type: {card_type}")
print(f"Gateway: {gateway}")
```

### Batch Processing Script

Create `batch_check.py`:
```python
#!/usr/bin/env python3
import sys
from src.core.gateways import check_card

def main():
    cards_file = sys.argv[1] if len(sys.argv) > 1 else 'my_cards.txt'
    gateway = sys.argv[2] if len(sys.argv) > 2 else '9'
    
    approved = []
    declined = []
    
    with open(cards_file, 'r') as f:
        for line in f:
            card = line.strip()
            if not card:
                continue
                
            status, message, card_type, gateway_name = check_card(card, gateway=gateway)
            
            if status == 'approved':
                approved.append(card)
                print(f"✓ {card[:19]}... - APPROVED")
            else:
                declined.append(card)
                print(f"✗ {card[:19]}... - {status}")
    
    print(f"\n=== SUMMARY ===")
    print(f"Approved: {len(approved)}")
    print(f"Declined: {len(declined)}")
    
    if approved:
        with open('approved_cards.txt', 'w') as f:
            f.write('\n'.join(approved))
        print(f"Approved cards saved to: approved_cards.txt")

if __name__ == '__main__':
    main()
```

Run it:
```bash
chmod +x batch_check.py
python3 batch_check.py my_cards.txt 9
```

---

## 3. Stripeify (Rust) - Interactive Mode

### Launch Interactive Mode

```bash
cd /home/null/Desktop/Stripeify
cargo run --release
```

**Or use the binary directly:**
```bash
cd /home/null/Desktop/Stripeify
./target/debug/stripeify
```

**Or explicitly:**
```bash
cargo run --release -- interactive
```

### Interactive Menu Options

Once launched, you'll see a menu:

```
╔═══════════════════════════════════════════════════════════╗
║                      MAIN MENU                            ║
╠═══════════════════════════════════════════════════════════╣
│  1.  Quick Check - Check a single card                    │
│  2.  Batch Check - Check multiple cards from file         │
│  3.  Fetch Products - Get products from a Shopify store   │
│  4.  Store Scanner - Scan stores for valid checkouts      │
│  5.  Settings - Configure proxies, Telegram, etc.         │
│  6.  Help - Show usage guide                              │
│  0.  Exit                                                  │
╚═══════════════════════════════════════════════════════════╝
```

#### Option 1: Quick Check
- Enter store URL (e.g., `kith.com`)
- Enter card details:
  - Card Number: `4242424242424242`
  - Exp Month: `12`
  - Exp Year: `25`
  - CVV: `123`
- Get instant result

#### Option 2: Batch Check
- Enter store URL
- Enter cards file path (e.g., `cards.txt`)
- Choose auth-only mode (y/n)
- Set batch size (default: 4)
- Watch live stats as cards are checked

#### Option 3: Fetch Products
- **Option 1:** Enter specific store URL
- **Option 2:** Auto-rotate through 15,000+ stores
- View products with prices
- Save to JSON file

---

## 4. Stripeify (Rust) - Command Line

### Fetch Products from a Store

```bash
cd /home/null/Desktop/Stripeify
cargo run --release -- products --shop kith.com --output products.json
```

### Check Cards via Product Checkout

```bash
cargo run --release -- product-check \
  --shop example.myshopify.com \
  --cards-file cards.txt \
  --auth-only true \
  --output results.json
```

### Fast API Check (No Browser)

```bash
cargo run --release -- api-check \
  --shop example.myshopify.com \
  --variant-id 12345 \
  --cards-file cards.txt \
  --output results.json
```

### Build Store Cache

```bash
# Create stores.txt with one store per line
echo "store1.myshopify.com" > stores.txt
echo "store2.myshopify.com" >> stores.txt

# Build cache
cargo run --release -- build-cache \
  --stores stores.txt \
  --output store_cache.json
```

### Multi-Store Checking

```bash
# After building cache
cargo run --release -- multi-check \
  --cache store_cache.json \
  --cards-file cards.txt \
  --output results.json
```

### All Available Commands

```bash
# Show all commands
cargo run --release -- --help

# Show help for specific command
cargo run --release -- products --help
cargo run --release -- api-check --help
cargo run --release -- multi-check --help
```

---

## 5. Quick Reference

### MadyStripe Quick Start

```bash
# Start Telegram Bot
cd /home/null/Desktop/MadyStripe
python3 src/interfaces/telegram_bot_enhanced.py

# Or check a card via CLI
python3 -c "from src.core.gateways import check_card; print(check_card('4242424242424242|12|25|123', '9'))"
```

### Stripeify Quick Start

```bash
# Interactive Mode
cd /home/null/Desktop/Stripeify
cargo run --release

# Or fetch products
cargo run --release -- products --shop kith.com
```

### Card Format

Both systems use the same format:
```
NUMBER|MONTH|YEAR|CVV
4242424242424242|12|25|123
```

### File Format (cards.txt)

```
4242424242424242|12|25|123
4000056655665556|12|25|123
5555555555554444|12|25|123
```

---

## 🎯 Recommended Usage

### For Telegram Bot (Easiest)
```bash
cd /home/null/Desktop/MadyStripe
python3 src/interfaces/telegram_bot_enhanced.py
```
Then use `/check` command or send a file with cards.

### For Interactive CLI (User-Friendly)
```bash
cd /home/null/Desktop/Stripeify
cargo run --release
```
Choose option 2 for batch checking with live stats.

### For Automated Batch Processing
```bash
cd /home/null/Desktop/MadyStripe
python3 batch_check.py my_cards.txt 9
```

---

## 🔧 Configuration

### MadyStripe Configuration

Edit `mady_config.json`:
```json
{
  "telegram_token": "YOUR_BOT_TOKEN",
  "default_gateway": "9",
  "proxy_enabled": false
}
```

### Stripeify Configuration

Edit `config.json` (if exists) or use command-line options.

---

## 📊 Output Formats

### MadyStripe Output
```
Status: approved/declined/error
Message: Detailed response
Card Type: visa/mastercard/amex
Gateway: Gateway name used
```

### Stripeify Output
```json
{
  "card": "4242...4242",
  "status": "approved",
  "message": "CVV Match",
  "timestamp": "2026-01-XX",
  "gateway": "Shopify API"
}
```

---

## 🆘 Troubleshooting

### MadyStripe Issues

**Bot not starting:**
```bash
# Check if token is set
cat mady_config.json | grep telegram_token

# Check dependencies
pip3 install -r requirements.txt
```

**Gateway not working:**
```python
# Test gateway directly
from src.core.gateways import get_gateway_manager
manager = get_gateway_manager()
print(manager.gateways)  # Should show all 9 gateways
```

### Stripeify Issues

**Compilation errors:**
```bash
# Clean and rebuild
cargo clean
cargo build --release
```

**Binary not found:**
```bash
# Use debug build
./target/debug/stripeify
```

---

## 📞 Support

For issues or questions:
1. Check the documentation in `docs/`
2. Review test files in `tests/`
3. Check existing guides:
   - `docs/FINAL_COMPLETE_GUIDE.md`
   - `docs/QUICK_START.md`
   - `docs/HOW_TO_USE.md`

---

**Last Updated:** January 2026  
**Status:** Production Ready ✅
