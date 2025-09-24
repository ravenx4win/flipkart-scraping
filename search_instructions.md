# 🔍 Flipkart Scraper - Search Instructions & Commands

This file contains all the search queries and commands you can use with the Flipkart scraper.

## 🚀 Quick Start Commands

### Basic Search Commands
```bash
# Search for laptops
python3 main.py --mode auto --query "laptop" --pages 1

# Search for mobile phones
python3 main.py --mode auto --query "mobile phone" --pages 2

# Search for headphones
python3 main.py --mode auto --query "headphones" --pages 1

# Search for watches
python3 main.py --mode auto --query "smart watch" --pages 1
```

### iPhone Specific Searches
```bash
# Search for iPhone models
python3 main.py --mode auto --query "iPhone" --pages 2

# Search for specific iPhone models
python3 main.py --mode auto --query "iPhone 15 Pro Max" --pages 1
python3 main.py --mode auto --query "iPhone 14" --pages 1
python3 main.py --mode auto --query "iPhone 13" --pages 1

# iPhone automation mode
python3 main.py --mode iphone --pages 2

# iPhone 17 models search (comprehensive automation)
python3 main.py --mode auto --query "iPhone 17" --pages 2

# iPhone 17 Pro Max search
python3 main.py --mode auto --query "iPhone 17 Pro Max" --pages 1

# iPhone 17 Pro search
python3 main.py --mode auto --query "iPhone 17 Pro" --pages 1

# iPhone 17 Plus search
python3 main.py --mode auto --query "iPhone 17 Plus" --pages 1
```

### Electronics Searches
```bash
# Laptops
python3 main.py --mode auto --query "Dell laptop" --pages 1
python3 main.py --mode auto --query "HP laptop" --pages 1
python3 main.py --mode auto --query "MacBook" --pages 1
python3 main.py --mode auto --query "gaming laptop" --pages 1

# Mobile Phones
python3 main.py --mode auto --query "Samsung Galaxy" --pages 1
python3 main.py --mode auto --query "OnePlus" --pages 1
python3 main.py --mode auto --query "Xiaomi" --pages 1
python3 main.py --mode auto --query "Realme" --pages 1

# Accessories
python3 main.py --mode auto --query "Bluetooth headphones" --pages 1
python3 main.py --mode auto --query "wireless earbuds" --pages 1
python3 main.py --mode auto --query "power bank" --pages 1
python3 main.py --mode auto --query "phone case" --pages 1
```

### Fashion & Lifestyle
```bash
# Clothing
python3 main.py --mode auto --query "men's t-shirt" --pages 1
python3 main.py --mode auto --query "women's dress" --pages 1
python3 main.py --mode auto --query "jeans" --pages 1
python3 main.py --mode auto --query "shoes" --pages 1

# Watches
python3 main.py --mode auto --query "smart watch" --pages 1
python3 main.py --mode auto --query "analog watch" --pages 1
python3 main.py --mode auto --query "fitness tracker" --pages 1
```

### Home & Kitchen
```bash
# Kitchen Appliances
python3 main.py --mode auto --query "microwave oven" --pages 1
python3 main.py --mode auto --query "air fryer" --pages 1
python3 main.py --mode auto --query "blender" --pages 1
python3 main.py --mode auto --query "coffee maker" --pages 1

# Home Decor
python3 main.py --mode auto --query "wall clock" --pages 1
python3 main.py --mode auto --query "LED lights" --pages 1
python3 main.py --mode auto --query "cushions" --pages 1
```

### Books & Media
```bash
# Books
python3 main.py --mode auto --query "programming books" --pages 1
python3 main.py --mode auto --query "fiction novels" --pages 1
python3 main.py --mode auto --query "self help books" --pages 1

# Gaming
python3 main.py --mode auto --query "gaming console" --pages 1
python3 main.py --mode auto --query "gaming mouse" --pages 1
python3 main.py --mode auto --query "gaming keyboard" --pages 1
```

## 🎯 Mode-Specific Commands

### Interactive Mode (Visual Browser)
```bash
# Interactive search with visual browser
python3 main.py --mode interactive --query "laptop" --pages 1
python3 main.py --mode interactive --query "iPhone 15" --pages 1
python3 main.py --mode interactive --query "Samsung Galaxy" --pages 1
```

### Analysis Mode (Market Intelligence)
```bash
# Market analysis for laptops
python3 main.py --mode analyze --query "laptop" --pages 2

# Market analysis for mobile phones
python3 main.py --mode analyze --query "mobile phone" --pages 2

# Market analysis for headphones
python3 main.py --mode analyze --query "headphones" --pages 1
```

### Category Mode
```bash
# Electronics category
python3 main.py --mode category --category electronics

# Fashion category
python3 main.py --mode category --category fashion

# Home category
python3 main.py --mode category --category home
```

### Trending Products
```bash
# Get trending products
python3 main.py --mode trending
```

### Bulk Scraping
```bash
# Bulk scrape multiple product types
python3 main.py --mode bulk
```

## ⏰ Scheduled Automation

### Schedule iPhone Automation
```bash
# Run iPhone automation every 6 hours
python3 main.py --mode iphone --schedule 6

# Run iPhone automation every 12 hours
python3 main.py --mode iphone --schedule 12

# Run iPhone automation every 24 hours
python3 main.py --mode iphone --schedule 24
```

### Schedule General Automation
```bash
# Schedule laptop search every 4 hours
python3 main.py --mode auto --query "laptop" --schedule 4

# Schedule mobile phone search every 8 hours
python3 main.py --mode auto --query "mobile phone" --schedule 8
```

## 🔧 Advanced Commands

### Multiple Pages
```bash
# Search with more pages
python3 main.py --mode auto --query "laptop" --pages 3
python3 main.py --mode auto --query "iPhone" --pages 5
```

### Headless Mode
```bash
# Run in background (headless)
python3 main.py --mode auto --query "laptop" --headless
```

### Custom Queries
```bash
# Your custom search queries
python3 main.py --mode auto --query "your custom search term" --pages 1
python3 main.py --mode auto --query "specific product name" --pages 2
```

## 📊 Popular Search Queries

### Electronics
- `laptop`
- `mobile phone`
- `iPhone`
- `Samsung Galaxy`
- `headphones`
- `smart watch`
- `power bank`
- `bluetooth speaker`
- `tablet`
- `camera`

### Fashion
- `men's t-shirt`
- `women's dress`
- `jeans`
- `shoes`
- `handbag`
- `sunglasses`
- `jewelry`
- `perfume`

### Home & Kitchen
- `microwave oven`
- `air fryer`
- `blender`
- `coffee maker`
- `wall clock`
- `LED lights`
- `cushions`
- `bed sheets`

### Books & Media
- `programming books`
- `fiction novels`
- `self help books`
- `gaming console`
- `gaming mouse`
- `gaming keyboard`

## 🎯 Quick Reference

### Most Used Commands
```bash
# Quick laptop search
python3 main.py --mode auto --query "laptop" --pages 1

# Quick iPhone search
python3 main.py --mode auto --query "iPhone" --pages 1

# Quick mobile search
python3 main.py --mode auto --query "mobile phone" --pages 1

# Market analysis
python3 main.py --mode analyze --query "laptop" --pages 2

# Interactive mode
python3 main.py --mode interactive --query "laptop" --pages 1
```

### Help Commands
```bash
# See all available options
python3 main.py --help

# See available modes
python3 main.py --mode help
```

## 📝 Notes

1. **Pages**: Use `--pages 1` for quick search, `--pages 2-3` for more comprehensive results
2. **Modes**: 
   - `auto` = Full automation with analysis
   - `interactive` = Visual browser automation
   - `analyze` = Market analysis only
   - `iphone` = iPhone-specific automation
3. **Scheduling**: Use `--schedule N` to run every N hours
4. **Headless**: Use `--headless` to run in background

## 🚀 Pro Tips

1. **Start with 1 page** for quick results
2. **Use specific queries** for better results
3. **Try different modes** for different use cases
4. **Schedule automation** for regular monitoring
5. **Use analysis mode** for market intelligence

---

**Happy Scraping! 🎉**
