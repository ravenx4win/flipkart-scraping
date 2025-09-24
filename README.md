# Flipkart Product Scraper

A comprehensive web scraper for extracting product information from Flipkart using Python, Playwright, and BeautifulSoup.

## Features

- 🔍 **Multiple Scraping Modes**: Search, Category, Trending, and Bulk scraping
- 📄 **Enhanced Data Extraction**: Extract comprehensive product information
- 🎭 **Playwright Integration**: Handle JavaScript-rendered content
- 📊 **Smart Data Export**: Save data with timestamps in JSON format
- 🔄 **Rate Limiting**: Respectful scraping with configurable delays
- 📝 **Advanced Logging**: Comprehensive logging with loguru and colored output
- 🛡️ **Error Handling**: Robust error handling and retry mechanisms
- 🎯 **Command-Line Interface**: Easy-to-use CLI with multiple options
- 📂 **Category Support**: Pre-defined categories for different product types
- 🔥 **Trending Products**: Scrape trending products across categories
- 📦 **Bulk Operations**: Scrape multiple queries simultaneously

## Installation

1. **Clone or download the project**
2. **Create virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Playwright browsers**:
   ```bash
   playwright install
   ```

## Usage

### Command Line Usage (Recommended)

```bash
# Basic search for laptops
python main.py --mode search --query laptop --pages 2

# Scrape electronics category
python main.py --mode category --category electronics --pages 1

# Scrape trending products
python main.py --mode trending

# Bulk scraping multiple product types
python main.py --mode bulk

# iPhone automation (searches all iPhone models)
python main.py --mode iphone --pages 2

# Interactive search automation (visual browser control)
python main.py --mode interactive --query "iPhone 17 Pro Max"

# Market analysis with comprehensive reports
python main.py --mode analyze --query "laptop" --pages 3

# Full automation with interactive browser + analysis
python main.py --mode auto --query "iPhone 15 Pro" --pages 2

# Custom search with more pages
python main.py --mode search --query "mobile phone" --pages 3

# Schedule iPhone automation every 6 hours
python main.py --mode iphone --schedule 6

# See all available options
python main.py --help
```

## 📋 Quick Reference Files

### 1. **search_instructions.md** - Complete Search Guide
Contains all search queries, commands, and detailed instructions:
```bash
# View the complete search guide
cat search_instructions.md
```

### 2. **commands.txt** - Quick Commands Reference
Simple text file with all the most commonly used commands:
```bash
# View quick commands
cat commands.txt
```

### 3. **quick_commands.sh** - Interactive Menu
Interactive script with menu-driven commands:
```bash
# Run the interactive menu
./quick_commands.sh
```

## 🎯 Most Popular Search Queries

### Electronics
- `laptop` - General laptop search
- `iPhone` - iPhone models
- `Samsung Galaxy` - Samsung phones
- `MacBook` - Apple laptops
- `headphones` - Audio devices
- `smart watch` - Wearable devices

### Fashion
- `men's t-shirt` - Men's clothing
- `women's dress` - Women's clothing
- `jeans` - Denim wear
- `shoes` - Footwear

### Home & Kitchen
- `microwave oven` - Kitchen appliances
- `air fryer` - Cooking devices
- `blender` - Food processors

### Interactive Examples

```bash
# Run the example script for guided usage
python run_examples.py
```

### Programmatic Usage

```python
from main import FlipkartScraper
import asyncio

async def scrape_products():
    scraper = FlipkartScraper(headless=True, max_pages=2, delay=1.0)
    
    # Different scraping modes
    products = scraper.scrape_search_results("laptop", max_pages=2)
    # products = scraper.scrape_category("electronics", max_products=50)
    # products = scraper.get_trending_products()
    
    # Save to JSON file with timestamp
    scraper.save_to_json(products, "laptops.json")

# Run the scraper
asyncio.run(scrape_products())
```

## Configuration

Edit `config.py` to customize:

- **Scraping settings**: Headless mode, delays, timeouts
- **Rate limiting**: Requests per minute/hour
- **File paths**: Data and logs directories
- **Database settings**: If using database storage

## Project Structure

```
flipkart_scrapping/
├── main.py              # Main scraper script
├── config.py            # Configuration settings
├── requirements.txt     # Python dependencies
├── env_example.txt      # Environment variables template
├── README.md           # This file
├── data/               # Scraped data files
├── logs/               # Log files
└── venv/               # Virtual environment
```

## Data Output

The enhanced scraper extracts comprehensive product information:

### Basic Information
- **Product Name**: Full product title
- **Current Price**: Current selling price
- **Original Price**: Original price (if on discount)
- **Discount**: Discount percentage
- **Brand**: Product brand
- **Rating**: Customer rating
- **Reviews Count**: Number of reviews
- **Availability**: Stock status

### Additional Details
- **Key Features**: Product key features and specifications
- **Description**: Product description
- **Seller**: Seller information
- **Images Count**: Number of product images
- **URL**: Product page URL
- **Scraped At**: Timestamp of scraping

### Scraping Modes
- **Search Mode**: Search for specific products
- **Category Mode**: Scrape entire product categories
- **Trending Mode**: Get trending products across categories
- **Bulk Mode**: Scrape multiple product types simultaneously

### Output Format
- **JSON Files**: All data is saved in structured JSON format with timestamps
- **No CSV**: CSV export is disabled to eliminate pandas dependency
- **Easy Integration**: JSON format works seamlessly with web APIs and databases

## Rate Limiting & Ethics

- Built-in delays between requests
- Configurable rate limiting
- Respectful scraping practices
- User-agent rotation
- Error handling and retries

## Legal Notice

⚠️ **Important**: This scraper is for educational purposes only. Please ensure you comply with Flipkart's Terms of Service and robots.txt file. Always respect rate limits and use responsibly.

## Troubleshooting

### Common Issues

1. **Import Errors**: Make sure virtual environment is activated
2. **Playwright Issues**: Run `playwright install` to install browsers
3. **Rate Limiting**: Increase delays in config.py if getting blocked
4. **Memory Issues**: Reduce max_pages for large scraping jobs

### Getting Help

- Check the logs in the `logs/` directory
- Verify your internet connection
- Ensure all dependencies are installed correctly

## License

This project is for educational purposes only. Use responsibly and in compliance with applicable laws and website terms of service.
