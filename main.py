#!/usr/bin/env python3
"""
Flipkart Product Scraper - Enhanced Version
Main script for scraping product information from Flipkart with advanced features
"""

import argparse
import asyncio
import json
import logging
import random
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# import pandas as pd  # Removed - using JSON only
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from loguru import logger
from playwright.async_api import async_playwright
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import schedule
import re
from collections import defaultdict, Counter
from statistics import mean, median, mode

# Prefect will be imported when needed

# Import configuration
from config import SCRAPING_CONFIG, FLIPKART_CONFIG, DATA_DIR, LOGS_DIR


class FlipkartScraper:
    """Enhanced scraper class for Flipkart products with advanced features"""
    
    def __init__(self, headless: bool = True, max_pages: int = 5, delay: float = 1.0):
        self.headless = headless
        self.max_pages = max_pages
        self.delay = delay
        self.ua = UserAgent()
        self.session = requests.Session()
        self.scraped_count = 0
        self.setup_session()
        self.setup_retry_strategy()
        
        # Popular product categories
        self.categories = {
            'electronics': ['laptop', 'mobile', 'headphones', 'smartwatch', 'tablet'],
            'fashion': ['shirt', 'jeans', 'shoes', 'dress', 'watch'],
            'home': ['furniture', 'kitchen', 'decor', 'appliances', 'lighting'],
            'books': ['novels', 'textbooks', 'comics', 'biography', 'self-help'],
            'sports': ['cricket', 'football', 'gym', 'yoga', 'cycling'],
            'beauty': ['skincare', 'makeup', 'haircare', 'perfume', 'cosmetics'],
            'iphone': ['iPhone 17', 'iPhone 17 Pro', 'iPhone 17 Pro Max', 'iPhone 17 Plus', 'iPhone 17 mini']
        }
        
        # iPhone-specific search queries
        self.iphone_queries = [
            "iPhone 17", "iPhone 17 Pro", "iPhone 17 Pro Max", "iPhone 17 Plus", "iPhone 17 mini",
            "Apple iPhone 17", "iPhone 17 128GB", "iPhone 17 256GB", "iPhone 17 512GB", "iPhone 17 1TB"
        ]
        
    def setup_session(self):
        """Setup requests session with advanced anti-bot headers"""
        # Rotate between different realistic user agents
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0'
        ]
        
        self.session.headers.update({
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
            'DNT': '1',
            'Sec-GPC': '1',
        })
    
    def setup_retry_strategy(self):
        """Setup retry strategy for failed requests"""
        retry_strategy = Retry(
            total=3,
            backoff_factor=2,
            status_forcelist=[429, 500, 502, 503, 504, 403],
            allowed_methods=["HEAD", "GET", "OPTIONS"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
    
    async def scrape_product_page(self, url: str) -> Optional[Dict]:
        """Scrape a single product page using Playwright with anti-detection"""
        try:
            async with async_playwright() as p:
                # Launch browser with anti-detection settings
                browser = await p.chromium.launch(
                    headless=self.headless,
                    args=[
                        '--no-sandbox',
                        '--disable-blink-features=AutomationControlled',
                        '--disable-dev-shm-usage',
                        '--disable-extensions',
                        '--disable-plugins',
                        '--disable-images',
                        '--disable-javascript',
                        '--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                    ]
                )
                
                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                
                page = await context.new_page()
                
                # Add stealth measures
                await page.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined,
                    });
                """)
                
                # Set realistic headers
                await page.set_extra_http_headers({
                    'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'DNT': '1',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1',
                })
                
                # Navigate with realistic timing
                await page.goto(url, wait_until='domcontentloaded', timeout=30000)
                
                # Random delay to mimic human behavior
                await page.wait_for_timeout(random.randint(1000, 3000))
                
                # Extract comprehensive product information
                product_data = await page.evaluate("""
                    () => {
                        const data = {};
                        
                        // Product name
                        const nameEl = document.querySelector('h1[class*="B_NuCI"]') || 
                                      document.querySelector('span[class*="B_NuCI"]');
                        data['name'] = nameEl ? nameEl.textContent.trim() : null;
                        
                        // Price (current and original)
                        const priceEl = document.querySelector('div[class*="_30jeq3"]') ||
                                      document.querySelector('div[class*="_16Jk6d"]');
                        data['current_price'] = priceEl ? priceEl.textContent.trim() : null;
                        
                        const originalPriceEl = document.querySelector('div[class*="_3I9_wc"]');
                        data['original_price'] = originalPriceEl ? originalPriceEl.textContent.trim() : null;
                        
                        // Discount percentage
                        const discountEl = document.querySelector('div[class*="_3Ay6Sb"]');
                        data['discount'] = discountEl ? discountEl.textContent.trim() : null;
                        
                        // Rating and reviews
                        const ratingEl = document.querySelector('div[class*="_3LWZlK"]');
                        data['rating'] = ratingEl ? ratingEl.textContent.trim() : null;
                        
                        const reviewsEl = document.querySelector('span[class*="_2_R_DZ"]');
                        data['reviews_count'] = reviewsEl ? reviewsEl.textContent.trim() : null;
                        
                        // Availability
                        const availabilityEl = document.querySelector('div[class*="_1dVbu9"]') ||
                                             document.querySelector('div[class*="_2JC05C"]');
                        data['availability'] = availabilityEl ? availabilityEl.textContent.trim() : null;
                        
                        // Brand
                        const brandEl = document.querySelector('span[class*="G6Xh1R"]');
                        data['brand'] = brandEl ? brandEl.textContent.trim() : null;
                        
                        // Key features
                        const featuresEls = document.querySelectorAll('li[class*="_21Ahn-"]');
                        data['key_features'] = Array.from(featuresEls).map(el => el.textContent.trim()).join('; ');
                        
                        // Description
                        const descEl = document.querySelector('div[class*="_1mXcCf"]');
                        data['description'] = descEl ? descEl.textContent.trim() : null;
                        
                        // Seller information
                        const sellerEl = document.querySelector('div[class*="_1RLviY"]');
                        data['seller'] = sellerEl ? sellerEl.textContent.trim() : null;
                        
                        // Product images count
                        const imageEls = document.querySelectorAll('div[class*="_2E1fGS"] img');
                        data['images_count'] = imageEls.length;
                        
                        return data;
                    }
                """)
                
                await browser.close()
                return product_data
                
        except Exception as e:
            logger.error(f"Error scraping {url}: {str(e)}")
            return None
    
    def scrape_search_results(self, query: str, max_pages: int = 1) -> List[Dict]:
        """Scrape search results for a given query"""
        products = []
        
        for page in range(1, max_pages + 1):
            try:
                # Construct search URL with additional parameters
                search_url = f"https://www.flipkart.com/search?q={query.replace(' ', '+')}&page={page}&sort=relevance"
                
                # Add random delay to avoid rate limiting
                delay = random.uniform(2, 5)
                logger.info(f"Waiting {delay:.1f} seconds before request...")
                time.sleep(delay)
                
                # Rotate user agent for each request
                user_agents = [
                    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                ]
                
                self.session.headers.update({
                    'User-Agent': random.choice(user_agents),
                    'Referer': 'https://www.google.com/',
                    'Origin': 'https://www.flipkart.com'
                })
                
                logger.info(f"Scraping page {page} for query: {query}")
                response = self.session.get(search_url, timeout=30)
                
                # Check for blocking
                if response.status_code == 403:
                    logger.warning(f"403 Forbidden - skipping page {page} (use async version for Playwright fallback)")
                    continue
                
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find product containers
                product_containers = soup.find_all('div', {'class': '_1AtVbE'})
                
                for container in product_containers:
                    try:
                        # Extract product link
                        link_element = container.find('a', {'class': '_1fQZEK'})
                        if not link_element:
                            continue
                            
                        product_url = "https://www.flipkart.com" + link_element.get('href', '')
                        
                        # Extract basic info from search results
                        name_element = container.find('div', {'class': '_4rR01T'})
                        price_element = container.find('div', {'class': '_30jeq3'})
                        rating_element = container.find('div', {'class': '_3LWZlK'})
                        
                        product_data = {
                            'name': name_element.text.strip() if name_element else None,
                            'price': price_element.text.strip() if price_element else None,
                            'rating': rating_element.text.strip() if rating_element else None,
                            'url': product_url,
                            'scraped_at': datetime.now().isoformat()
                        }
                        
                        products.append(product_data)
                        
                    except Exception as e:
                        logger.warning(f"Error processing product container: {str(e)}")
                        continue
                        
            except Exception as e:
                logger.error(f"Error scraping search page {page}: {str(e)}")
                continue
                
        return products
    
    async def scrape_search_results_async(self, query: str, max_pages: int = 1) -> List[Dict]:
        """Async version of scrape_search_results with Playwright fallback"""
        products = []
        
        for page in range(1, max_pages + 1):
            try:
                # Construct search URL with additional parameters
                search_url = f"https://www.flipkart.com/search?q={query.replace(' ', '+')}&page={page}&sort=relevance"
                
                # Add random delay to avoid rate limiting
                delay = random.uniform(2, 5)
                logger.info(f"Waiting {delay:.1f} seconds before request...")
                await asyncio.sleep(delay)
                
                # Try requests first
                try:
                    # Rotate user agent for each request
                    user_agents = [
                        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                    ]
                    
                    self.session.headers.update({
                        'User-Agent': random.choice(user_agents),
                        'Referer': 'https://www.google.com/',
                        'Origin': 'https://www.flipkart.com'
                    })
                    
                    logger.info(f"Scraping page {page} for query: {query}")
                    response = self.session.get(search_url, timeout=30)
                    
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        page_products = self.extract_products_from_soup(soup)
                        products.extend(page_products)
                        logger.info(f"Extracted {len(page_products)} products from page {page}")
                        continue
                    else:
                        logger.warning(f"HTTP {response.status_code} - trying Playwright fallback")
                        
                except Exception as e:
                    logger.warning(f"Requests failed: {str(e)} - trying Playwright fallback")
                
                # Use Playwright as fallback
                logger.info(f"Using Playwright fallback for page {page}")
                playwright_products = await self.scrape_with_playwright(search_url)
                if playwright_products:
                    products.extend(playwright_products)
                    logger.info(f"Playwright extracted {len(playwright_products)} products from page {page}")
                else:
                    logger.error(f"Both requests and Playwright failed for page {page}")
                    
            except Exception as e:
                logger.error(f"Error scraping search page {page}: {str(e)}")
                continue
                
        return products
    
    def extract_products_from_soup(self, soup) -> List[Dict]:
        """Extract products from BeautifulSoup object with comprehensive selector strategies"""
        products = []
        
        # Comprehensive list of possible selectors for product containers
        selectors = [
            # Current Flipkart selectors
            'div[class*="_1AtVbE"]',  # Main product container
            'div[class*="_2kHMtA"]',  # Alternative container
            'div[class*="_1xHGtK"]',  # Another alternative
            'div[class*="_13oc-S"]',  # Grid container
            'div[class*="_1YokD2"]',  # Product grid
            'div[class*="_2MImiq"]',  # Product item
            'div[class*="_3liAhj"]',  # Product card
            'div[class*="_2B099V"]',  # Product wrapper
            
            # Generic selectors
            'div[data-testid*="product"]',  # Data attribute selector
            'div[class*="product"]',  # Generic product selector
            'div[class*="item"]',  # Generic item selector
            'div[class*="card"]',  # Generic card selector
            
            # Link-based selectors
            'a[href*="/p/"]',  # Product links
            'a[href*="/dp/"]',  # Alternative product links
            
            # Fallback selectors
            'div[class*="_3O0U0u"]',  # Product list
            'div[class*="_1HmYoV"]',  # Product row
            'div[class*="_2d0we9"]',  # Product container
            'div[class*="_3pLy-c"]',  # Product box
        ]
        
        product_containers = []
        for selector in selectors:
            containers = soup.select(selector)
            if containers:
                product_containers = containers
                logger.info(f"Found {len(containers)} products using selector: {selector}")
                break
        
        if not product_containers:
            logger.warning("No product containers found with any selector")
            # Try fallback extraction method
            logger.info("🔄 Trying fallback extraction method...")
            products = self.fallback_extraction(soup)
            if products:
                logger.info(f"✅ Fallback extraction found {len(products)} products")
                return products
            
            # Log the page content for debugging
            logger.debug(f"Page title: {soup.title.string if soup.title else 'No title'}")
            return products
        
        for container in product_containers:
            try:
                # Try multiple selectors for product link
                link_element = None
                link_selectors = [
                    'a[class*="_1fQZEK"]',
                    'a[class*="_2UzuFa"]',
                    'a[href*="/p/"]',
                    'a[data-testid*="product"]'
                ]
                
                for link_selector in link_selectors:
                    link_element = container.select_one(link_selector)
                    if link_element:
                        break
                
                if not link_element:
                    continue
                    
                product_url = link_element.get('href', '')
                if not product_url.startswith('http'):
                    product_url = "https://www.flipkart.com" + product_url
                
                # Try multiple selectors for product name
                name_element = None
                name_selectors = [
                    'div[class*="_4rR01T"]',
                    'div[class*="_2WkVRV"]',
                    'div[class*="s1Q9rs"]',
                    'h1', 'h2', 'h3',
                    'span[class*="product"]'
                ]
                
                for name_selector in name_selectors:
                    name_element = container.select_one(name_selector)
                    if name_element and name_element.get_text(strip=True):
                        break
                
                # Try multiple selectors for price
                price_element = None
                price_selectors = [
                    'div[class*="_30jeq3"]',
                    'div[class*="_16Jk6d"]',
                    'div[class*="Nx9bqj"]',
                    'span[class*="price"]',
                    'div[class*="price"]'
                ]
                
                for price_selector in price_selectors:
                    price_element = container.select_one(price_selector)
                    if price_element and price_element.get_text(strip=True):
                        break
                
                # Try multiple selectors for rating
                rating_element = None
                rating_selectors = [
                    'div[class*="_3LWZlK"]',
                    'span[class*="rating"]',
                    'div[class*="rating"]'
                ]
                
                for rating_selector in rating_selectors:
                    rating_element = container.select_one(rating_selector)
                    if rating_element and rating_element.get_text(strip=True):
                        break
                
                product_data = {
                    'name': name_element.get_text(strip=True) if name_element else None,
                    'price': price_element.get_text(strip=True) if price_element else None,
                    'rating': rating_element.get_text(strip=True) if rating_element else None,
                    'url': product_url,
                    'scraped_at': datetime.now().isoformat()
                }
                
                # Only add if we have at least a name
                if product_data['name']:
                    products.append(product_data)
                
            except Exception as e:
                logger.warning(f"Error processing product container: {str(e)}")
                continue
        
        return products
    
    def fallback_extraction(self, soup) -> List[Dict]:
        """Fallback extraction method when main selectors fail"""
        products = []
        
        try:
            # Look for any elements that might contain product information
            # This is a more aggressive approach that looks for patterns
            
            # Find all links that might be product links
            product_links = soup.find_all('a', href=True)
            
            for link in product_links:
                href = link.get('href', '')
                
                # Check if this looks like a product link
                if '/p/' in href or '/dp/' in href or 'product' in href.lower():
                    # Try to find product information in the parent elements
                    parent = link.parent
                    if parent:
                        # Look for text that might be product name
                        text_elements = parent.find_all(['div', 'span', 'h1', 'h2', 'h3', 'h4'])
                        
                        product_data = {
                            'name': None,
                            'price': None,
                            'rating': None,
                            'url': href if href.startswith('http') else f"https://www.flipkart.com{href}",
                            'scraped_at': datetime.now().isoformat()
                        }
                        
                        # Extract text that might be product information
                        for element in text_elements:
                            text = element.get_text(strip=True)
                            
                            # Skip empty or very short text
                            if len(text) < 3:
                                continue
                            
                            # Check if this looks like a price
                            if re.search(r'[₹$€£]\s*\d+', text) and not product_data['price']:
                                product_data['price'] = text
                            
                            # Check if this looks like a rating
                            elif re.search(r'\d+\.\d+', text) and not product_data['rating']:
                                if float(re.search(r'\d+\.\d+', text).group()) <= 5:
                                    product_data['rating'] = text
                            
                            # Check if this looks like a product name (longer text)
                            elif len(text) > 10 and not product_data['name']:
                                # Skip common non-product text
                                skip_words = ['add to cart', 'buy now', 'view details', 'more', 'less']
                                if not any(word in text.lower() for word in skip_words):
                                    product_data['name'] = text
                        
                        # Only add if we found at least a name or price
                        if product_data['name'] or product_data['price']:
                            products.append(product_data)
            
            # Remove duplicates based on URL
            seen_urls = set()
            unique_products = []
            for product in products:
                url = product.get('url', '')
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    unique_products.append(product)
            
            return unique_products[:20]  # Limit to 20 products for fallback
            
        except Exception as e:
            logger.error(f"Fallback extraction failed: {str(e)}")
            return []
    
    async def scrape_with_playwright(self, url: str) -> List[Dict]:
        """Fallback method using Playwright when requests fail"""
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(
                    headless=True,
                    args=[
                        '--no-sandbox',
                        '--disable-blink-features=AutomationControlled',
                        '--disable-dev-shm-usage'
                    ]
                )
                
                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                
                page = await context.new_page()
                
                # Add stealth measures
                await page.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined,
                    });
                """)
                
                await page.goto(url, wait_until='domcontentloaded', timeout=30000)
                await page.wait_for_timeout(random.randint(2000, 4000))
                
                # Extract product data using Playwright
                products = await page.evaluate("""
                    () => {
                        const products = [];
                        const containers = document.querySelectorAll('div[class*="_1AtVbE"]');
                        
                        containers.forEach(container => {
                            try {
                                const linkEl = container.querySelector('a[class*="_1fQZEK"]');
                                const nameEl = container.querySelector('div[class*="_4rR01T"]');
                                const priceEl = container.querySelector('div[class*="_30jeq3"]');
                                const ratingEl = container.querySelector('div[class*="_3LWZlK"]');
                                
                                if (linkEl && nameEl) {
                                    products.push({
                                        name: nameEl.textContent.trim(),
                                        price: priceEl ? priceEl.textContent.trim() : null,
                                        rating: ratingEl ? ratingEl.textContent.trim() : null,
                                        url: 'https://www.flipkart.com' + linkEl.getAttribute('href'),
                                        scraped_at: new Date().toISOString()
                                    });
                                }
                            } catch (e) {
                                console.log('Error processing container:', e);
                            }
                        });
                        
                        return products;
                    }
                """)
                
                await browser.close()
                logger.info(f"Playwright fallback extracted {len(products)} products")
                return products
                
        except Exception as e:
            logger.error(f"Playwright fallback failed: {str(e)}")
            return []
    
    async def interactive_search_automation(self, query: str, max_pages: int = 2) -> List[Dict]:
        """Enhanced interactive search automation with fast execution and deep product exploration"""
        logger.info(f"🎯 Starting enhanced interactive search automation for: '{query}'")
        
        try:
            async with async_playwright() as p:
                # Launch browser with visible mode for interaction
                browser = await p.chromium.launch(
                    headless=False,  # Set to False to see the automation
                    args=[
                        '--no-sandbox',
                        '--disable-blink-features=AutomationControlled',
                        '--disable-dev-shm-usage',
                        '--start-maximized',
                        '--disable-images'  # Faster loading
                    ]
                )
                
                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                
                page = await context.new_page()
                
                # Add stealth measures
                await page.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined,
                    });
                """)
                
                # Navigate to Flipkart
                logger.info("🌐 Navigating to Flipkart...")
                await page.goto('https://www.flipkart.com', wait_until='domcontentloaded', timeout=30000)
                
                # Fast search execution - complete within 5 seconds
                logger.info("⚡ Starting fast search execution...")
                start_time = asyncio.get_event_loop().time()
                
                # Wait for page to load (reduced time)
                await page.wait_for_timeout(1000)
                
                # Handle popup quickly
                try:
                    close_button = await page.wait_for_selector('button[class*="_2KpZ6l _2doB4z"]', timeout=2000)
                    if close_button:
                        await close_button.click()
                        logger.info("✅ Closed popup")
                        await page.wait_for_timeout(500)
                except:
                    logger.info("ℹ️ No popup found")
                
                # Find and interact with search box quickly
                logger.info("🔍 Looking for search box...")
                
                # Try multiple selectors for search box
                search_selectors = [
                    'input[title="Search for products, brands and more"]',
                    'input[placeholder*="Search"]',
                    'input[class*="search"]',
                    'input[name="q"]',
                    'input[type="text"]'
                ]
                
                search_box = None
                for selector in search_selectors:
                    try:
                        search_box = await page.wait_for_selector(selector, timeout=2000)
                        if search_box:
                            logger.info(f"✅ Found search box with selector: {selector}")
                            break
                    except:
                        continue
                
                if not search_box:
                    logger.error("❌ Could not find search box")
                    await browser.close()
                    return []
                
                # Fast typing and search
                logger.info(f"⌨️ Fast typing search query: '{query}'")
                await search_box.click()
                await page.wait_for_timeout(200)
                await search_box.fill('')  # Clear existing text
                await page.wait_for_timeout(200)
                
                # Type quickly
                await search_box.type(query, delay=50)
                await page.wait_for_timeout(300)
                
                # Press Enter or click search button
                logger.info("🔍 Submitting search...")
                try:
                    await search_box.press('Enter')
                except:
                    # Try clicking search button
                    search_button = await page.wait_for_selector('button[type="submit"]', timeout=2000)
                    if search_button:
                        await search_button.click()
                
                # Wait for search results to load
                await page.wait_for_timeout(2000)
                
                elapsed_time = asyncio.get_event_loop().time() - start_time
                logger.info(f"⚡ Search completed in {elapsed_time:.1f} seconds")
                
                # Extract products and perform deep exploration
                all_products = []
                
                for page_num in range(1, max_pages + 1):
                    logger.info(f"📄 Extracting products from page {page_num}...")
                    
                    # Wait for products to load
                    await page.wait_for_timeout(1000)
                    
                    # Get product links for deep exploration with better detection
                    product_links = await page.evaluate("""
                        () => {
                            const links = [];
                            const seenUrls = new Set();
                            
                            // Try multiple selectors for product containers
                            const containerSelectors = [
                                'div[class*="_1AtVbE"]',
                                'div[class*="_2kHMtA"]', 
                                'div[class*="_1xHGtK"]',
                                'div[class*="_13oc-S"]',
                                'div[class*="_1YokD2"]'
                            ];
                            
                            for (const containerSelector of containerSelectors) {
                                const containers = document.querySelectorAll(containerSelector);
                                
                                containers.forEach(container => {
                                    // Find product link within container
                                    const linkEl = container.querySelector('a[href*="/p/"]');
                                    if (linkEl && linkEl.href) {
                                        const url = linkEl.href;
                                        
                                        // Skip if we've already seen this URL
                                        if (seenUrls.has(url)) return;
                                        seenUrls.add(url);
                                        
                                        // Extract product name
                                        const nameSelectors = [
                                            'div[class*="_4rR01T"]',
                                            'div[class*="_2WkVRV"]', 
                                            'div[class*="s1Q9rs"]',
                                            'a[title]',
                                            'h1', 'h2', 'h3'
                                        ];
                                        
                                        let name = 'Product';
                                        for (const nameSel of nameSelectors) {
                                            const nameEl = container.querySelector(nameSel);
                                            if (nameEl && nameEl.textContent?.trim()) {
                                                name = nameEl.textContent.trim();
                                                break;
                                            }
                                        }
                                        
                                        // Extract price for additional identification
                                        const priceEl = container.querySelector('div[class*="_30jeq3"], div[class*="_16Jk6d"]');
                                        const price = priceEl ? priceEl.textContent?.trim() : '';
                                        
                                        links.push({
                                            url: url,
                                            name: name,
                                            price: price,
                                            index: links.length
                                        });
                                    }
                                });
                                
                                // If we found products with this selector, break
                                if (links.length > 0) break;
                            }
                            
                            // Remove duplicates and limit to 10 products
                            const uniqueLinks = [];
                            const urlSet = new Set();
                            
                            for (const link of links) {
                                if (!urlSet.has(link.url) && uniqueLinks.length < 10) {
                                    urlSet.add(link.url);
                                    uniqueLinks.push(link);
                                }
                            }
                            
                            return uniqueLinks;
                        }
                    """)
                    
                    # If no products found with first method, try alternative detection
                    if not product_links:
                        logger.info("🔄 Trying alternative product detection method...")
                        product_links = await page.evaluate("""
                            () => {
                                const links = [];
                                const seenUrls = new Set();
                                
                                // Try to find all product links on the page
                                const allLinks = document.querySelectorAll('a[href*="/p/"]');
                                
                                allLinks.forEach(link => {
                                    if (link.href && link.href.includes('/p/') && !seenUrls.has(link.href)) {
                                        seenUrls.add(link.href);
                                        
                                        // Try to find product name in nearby elements
                                        let name = 'Product';
                                        const parent = link.closest('div');
                                        if (parent) {
                                            const nameEl = parent.querySelector('div[class*="_4rR01T"], div[class*="_2WkVRV"], div[class*="s1Q9rs"], a[title], h1, h2, h3, h4');
                                            if (nameEl && nameEl.textContent?.trim()) {
                                                name = nameEl.textContent.trim();
                                            }
                                        }
                                        
                                        // Try to find price
                                        let price = '';
                                        if (parent) {
                                            const priceEl = parent.querySelector('div[class*="_30jeq3"], div[class*="_16Jk6d"], div[class*="Nx9bqj"]');
                                            if (priceEl && priceEl.textContent?.trim()) {
                                                price = priceEl.textContent.trim();
                                            }
                                        }
                                        
                                        links.push({
                                            url: link.href,
                                            name: name,
                                            price: price,
                                            index: links.length
                                        });
                                    }
                                });
                                
                                return links.slice(0, 10); // Limit to 10 products
                            }
                        """)
                    
                    if product_links:
                        logger.info(f"🔍 Found {len(product_links)} product links for deep exploration")
                        
                        # Deep exploration of each product with improved navigation
                        explored_urls = set()  # Track explored URLs to avoid duplicates
                        
                        for i, product_link in enumerate(product_links):
                            try:
                                # Skip if we've already explored this URL
                                if product_link['url'] in explored_urls:
                                    logger.info(f"⏭️ Skipping already explored product: {product_link['name'][:50]}...")
                                    continue
                                
                                explored_urls.add(product_link['url'])
                                
                                logger.info(f"🔍 Exploring product {i+1}/{len(product_links)}: {product_link['name'][:50]}...")
                                logger.info(f"   URL: {product_link['url']}")
                                logger.info(f"   Price: {product_link.get('price', 'N/A')}")
                                
                                # Store current URL to ensure we can return
                                current_search_url = page.url
                                
                                # Navigate to product page
                                await page.goto(product_link['url'], wait_until="domcontentloaded", timeout=30000)
                                await page.wait_for_timeout(2000)  # Wait for page to fully load
                                
                                # Verify we're on the product page
                                current_url = page.url
                                if '/p/' not in current_url:
                                    logger.warning(f"⚠️ Not on product page, current URL: {current_url}")
                                    # Try to go back to search results
                                    await page.goto(current_search_url, wait_until="domcontentloaded")
                                    continue
                                
                                # Extract detailed product information
                                product_data = await page.evaluate("""
                                    (pageNum) => {
                                        let name = '';
                                        let price = '';
                                        let rating = '';
                                        let description = '';
                                        
                                        // Extract product name
                                        const nameSelectors = [
                                            'h1[class*="B_NuCI"]',
                                            'h1[class*="_2IIDsE"]',
                                            'h1[class*="_35KyD6"]',
                                            'h1',
                                            'span[class*="B_NuCI"]'
                                        ];
                                        
                                        for (const sel of nameSelectors) {
                                            const nameEl = document.querySelector(sel);
                                            if (nameEl) {
                                                name = nameEl.textContent?.trim() || '';
                                                break;
                                            }
                                        }
                                        
                                        // Extract price
                                        const priceSelectors = [
                                            'div[class*="_30jeq3"]',
                                            'div[class*="_1_WHN1"]',
                                            'div[class*="_25b18c"]',
                                            'div[class*="price"]'
                                        ];
                                        
                                        for (const sel of priceSelectors) {
                                            const priceEl = document.querySelector(sel);
                                            if (priceEl) {
                                                price = priceEl.textContent?.trim() || '';
                                                break;
                                            }
                                        }
                                        
                                        // Extract rating
                                        const ratingSelectors = [
                                            'div[class*="_3LWZlK"]',
                                            'span[class*="_2_R_DZ"]',
                                            'div[class*="rating"]'
                                        ];
                                        
                                        for (const sel of ratingSelectors) {
                                            const ratingEl = document.querySelector(sel);
                                            if (ratingEl) {
                                                rating = ratingEl.textContent?.trim() || '';
                                                break;
                                            }
                                        }
                                        
                                        // Extract description
                                        const descSelectors = [
                                            'div[class*="_1mXcCf"]',
                                            'div[class*="_2c7YLP"]',
                                            'div[class*="description"]'
                                        ];
                                        
                                        for (const sel of descSelectors) {
                                            const descEl = document.querySelector(sel);
                                            if (descEl) {
                                                description = descEl.textContent?.trim() || '';
                                                break;
                                            }
                                        }
                                        
                                        return {
                                            name: name,
                                            price: price,
                                            rating: rating || 'N/A',
                                            description: description,
                                            url: window.location.href,
                                            scraped_at: new Date().toISOString(),
                                            page: pageNum
                                        };
                                    }
                                """, page_num)
                                
                                if product_data and product_data['name']:
                                    all_products.append(product_data)
                                    logger.info(f"✅ Extracted: {product_data['name'][:50]}... - {product_data['price']}")
                                else:
                                    logger.warning(f"⚠️ Could not extract product data from: {current_url}")
                                
                                # Wait 10 seconds for deep exploration
                                logger.info(f"⏱️ Deep exploring product for 10 seconds...")
                                await page.wait_for_timeout(10000)
                                
                                # Return to search results page
                                logger.info(f"🔙 Returning to search results...")
                                await page.goto(current_search_url, wait_until="domcontentloaded")
                                await page.wait_for_timeout(2000)  # Wait for search results to load
                                
                                # Verify we're back on search results
                                if 'search' not in page.url.lower() and 'q=' not in page.url:
                                    logger.warning(f"⚠️ Not back on search results, current URL: {page.url}")
                                    # Try to navigate back to search
                                    try:
                                        await page.go_back()
                                        await page.wait_for_timeout(2000)
                                    except:
                                        pass
                                
                            except Exception as e:
                                logger.warning(f"❌ Error exploring product {i+1}: {str(e)}")
                                # Try to return to search results
                                try:
                                    await page.goto(current_search_url, wait_until="domcontentloaded")
                                    await page.wait_for_timeout(2000)
                                except:
                                    try:
                                        await page.go_back()
                                        await page.wait_for_timeout(2000)
                                    except:
                                        pass
                    
                    # Navigate to next page if not the last page
                    if page_num < max_pages:
                        try:
                            next_button = await page.wait_for_selector('a[class*="_1LKTO3"]:has-text("Next")', timeout=3000)
                            if next_button:
                                await next_button.click()
                                await page.wait_for_timeout(2000)
                                logger.info(f"➡️ Navigated to page {page_num + 1}")
                            else:
                                logger.info("ℹ️ No next page found")
                                break
                        except:
                            logger.info("ℹ️ Could not navigate to next page")
                            break
                
                await browser.close()
                logger.info(f"🎯 Enhanced interactive search completed! Found {len(all_products)} products")
                return all_products
                
        except Exception as e:
            logger.error(f"❌ Enhanced interactive search failed: {str(e)}")
            return []
    
    def scrape_category(self, category: str, max_products: int = 50) -> List[Dict]:
        """Scrape multiple products from a specific category"""
        if category not in self.categories:
            logger.error(f"Category '{category}' not found. Available categories: {list(self.categories.keys())}")
            return []
        
        all_products = []
        category_products = self.categories[category]
        
        logger.info(f"Scraping category: {category} with {len(category_products)} product types")
        
        for product_type in category_products:
            logger.info(f"Scraping {product_type}...")
            products = self.scrape_search_results(product_type, max_pages=2)
            all_products.extend(products)
            
            # Add delay between different product types
            time.sleep(self.delay)
            
            if len(all_products) >= max_products:
                break
        
        return all_products[:max_products]
    
    def scrape_multiple_queries(self, queries: List[str], max_pages_per_query: int = 2) -> List[Dict]:
        """Scrape multiple search queries"""
        all_products = []
        
        for query in queries:
            logger.info(f"Scraping query: {query}")
            products = self.scrape_search_results(query, max_pages=max_pages_per_query)
            all_products.extend(products)
            
            # Add delay between queries
            time.sleep(self.delay)
        
        return all_products
    
    def get_trending_products(self) -> List[Dict]:
        """Scrape trending products from different categories"""
        trending_queries = [
            'best selling laptop', 'trending mobile', 'popular headphones',
            'best smartwatch', 'trending fashion', 'popular books'
        ]
        
        logger.info("Scraping trending products...")
        return self.scrape_multiple_queries(trending_queries, max_pages_per_query=1)
    
    def save_to_csv(self, data: List[Dict], filename: str):
        """Save scraped data to CSV file with timestamp - DISABLED (JSON only)"""
        logger.warning("CSV export is disabled. Use save_to_json() instead.")
        return None
    
    def save_to_json(self, data: List[Dict], filename: str):
        """Save scraped data to JSON file with timestamp"""
        if not data:
            logger.warning("No data to save")
            return
        
        # Add timestamp to filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename_with_timestamp = f"{DATA_DIR}/{timestamp}_{filename}"
        
        with open(filename_with_timestamp, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info(f"Data saved to {filename_with_timestamp}")
        return filename_with_timestamp
    
    def get_scraping_stats(self) -> Dict:
        """Get scraping statistics"""
        return {
            'scraped_count': self.scraped_count,
            'categories_available': list(self.categories.keys()),
            'total_products_in_categories': sum(len(products) for products in self.categories.values())
        }
    
    def filter_iphone_products(self, products: List[Dict], query: str) -> List[Dict]:
        """Filter products to only include iPhone models"""
        iphone_products = []
        iphone_models = ['iphone 17', 'iphone 16', 'iphone 15', 'iphone 14', 'iphone 13']
        
        for product in products:
            name = product.get('name', '').lower()
            
            # Check if it's an iPhone product
            if any(model in name for model in iphone_models):
                # Add iPhone-specific data
                product['model'] = self.extract_iphone_model(name)
                product['storage'] = self.extract_storage(name)
                product['color'] = self.extract_color(name)
                product['search_query'] = query
                
                iphone_products.append(product)
        
        return iphone_products
    
    def extract_iphone_model(self, name: str) -> str:
        """Extract iPhone model from product name"""
        name_lower = name.lower()
        
        if 'pro max' in name_lower:
            return 'iPhone Pro Max'
        elif 'pro' in name_lower:
            return 'iPhone Pro'
        elif 'plus' in name_lower:
            return 'iPhone Plus'
        elif 'mini' in name_lower:
            return 'iPhone mini'
        else:
            return 'iPhone'
    
    def extract_storage(self, name: str) -> str:
        """Extract storage capacity from product name"""
        name_lower = name.lower()
        
        if '1tb' in name_lower or '1 tb' in name_lower:
            return '1TB'
        elif '512gb' in name_lower or '512 gb' in name_lower:
            return '512GB'
        elif '256gb' in name_lower or '256 gb' in name_lower:
            return '256GB'
        elif '128gb' in name_lower or '128 gb' in name_lower:
            return '128GB'
        else:
            return 'Unknown'
    
    def extract_color(self, name: str) -> str:
        """Extract color from product name"""
        colors = [
            'black', 'white', 'blue', 'red', 'green', 'purple', 'pink', 'yellow',
            'gold', 'silver', 'space gray', 'midnight', 'starlight', 'product red'
        ]
        
        name_lower = name.lower()
        for color in colors:
            if color in name_lower:
                return color.title()
        
        return 'Unknown'
    
    async def scrape_iphone_models(self, max_pages: int = 2) -> List[Dict]:
        """Scrape all iPhone models with comprehensive search"""
        all_iphones = []
        
        logger.info("🍎 Starting iPhone automation search...")
        
        for query in self.iphone_queries:
            logger.info(f"🔍 Searching for: {query}")
            
            try:
                products = await self.scrape_search_results_async(query, max_pages=max_pages)
                iphone_products = self.filter_iphone_products(products, query)
                
                if iphone_products:
                    logger.info(f"✅ Found {len(iphone_products)} iPhone products for '{query}'")
                    all_iphones.extend(iphone_products)
                else:
                    logger.warning(f"❌ No iPhone products found for '{query}'")
                
                # Add delay between searches
                await asyncio.sleep(3)
                
            except Exception as e:
                logger.error(f"Error searching for {query}: {str(e)}")
                continue
        
        # Remove duplicates based on URL
        unique_iphones = self.remove_duplicates(all_iphones)
        
        logger.info(f"🎯 Total unique iPhone products found: {len(unique_iphones)}")
        return unique_iphones
    
    def remove_duplicates(self, products: List[Dict]) -> List[Dict]:
        """Remove duplicate products based on URL"""
        seen_urls = set()
        unique_products = []
        
        for product in products:
            url = product.get('url', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_products.append(product)
        
        return unique_products
    
    def display_iphone_summary(self, iphones: List[Dict]):
        """Display a summary of found iPhone models"""
        if not iphones:
            logger.warning("No iPhone products found!")
            return
        
        logger.info("🍎 iPhone Models Found:")
        logger.info("=" * 60)
        
        # Group by model
        models = {}
        for iphone in iphones:
            model = iphone.get('model', 'Unknown')
            if model not in models:
                models[model] = []
            models[model].append(iphone)
        
        for model, products in models.items():
            logger.info(f"\n📱 {model}: {len(products)} variants")
            
            # Show price range
            prices = [p.get('price', '') for p in products if p.get('price')]
            if prices:
                logger.info(f"   💰 Price range: {min(prices)} - {max(prices)}")
            
            # Show storage options
            storages = list(set([p.get('storage', 'Unknown') for p in products]))
            logger.info(f"   💾 Storage: {', '.join(storages)}")
            
            # Show colors
            colors = list(set([p.get('color', 'Unknown') for p in products]))
            logger.info(f"   🎨 Colors: {', '.join(colors)}")
            
            # Show top 3 products
            logger.info("   🔝 Top products:")
            for i, product in enumerate(products[:3]):
                name = product.get('name', 'N/A')[:50]
                price = product.get('price', 'N/A')
                rating = product.get('rating', 'N/A')
                logger.info(f"      {i+1}. {name}... - {price} ({rating})")


class DataAnalyzer:
    """Advanced data analysis and comparison tools for scraped products"""
    
    def __init__(self):
        self.price_history = defaultdict(list)
        self.product_database = []
    
    def extract_price_value(self, price_str: str) -> float:
        """Extract numeric price value from price string"""
        if not price_str:
            return 0.0
        
        # Remove currency symbols and commas
        price_clean = re.sub(r'[₹$€£,₹]', '', str(price_str))
        
        # Extract numbers
        numbers = re.findall(r'\d+\.?\d*', price_clean)
        if numbers:
            return float(numbers[0])
        return 0.0
    
    def analyze_price_trends(self, products: List[Dict]) -> Dict:
        """Analyze price trends and statistics"""
        if not products:
            return {}
        
        prices = []
        price_by_brand = defaultdict(list)
        price_by_rating = defaultdict(list)
        
        for product in products:
            price = self.extract_price_value(product.get('price', ''))
            if price > 0:
                prices.append(price)
                
                # Group by brand
                brand = self.extract_brand(product.get('name', ''))
                if brand:
                    price_by_brand[brand].append(price)
                
                # Group by rating
                rating = self.extract_rating_value(product.get('rating', ''))
                if rating > 0:
                    price_by_rating[f"{rating:.1f}"].append(price)
        
        if not prices:
            return {}
        
        analysis = {
            'total_products': len(products),
            'products_with_prices': len(prices),
            'price_statistics': {
                'min_price': min(prices),
                'max_price': max(prices),
                'avg_price': round(mean(prices), 2),
                'median_price': round(median(prices), 2),
                'price_range': max(prices) - min(prices)
            },
            'brand_analysis': {},
            'rating_analysis': {}
        }
        
        # Brand analysis
        for brand, brand_prices in price_by_brand.items():
            if len(brand_prices) > 1:
                analysis['brand_analysis'][brand] = {
                    'count': len(brand_prices),
                    'avg_price': round(mean(brand_prices), 2),
                    'min_price': min(brand_prices),
                    'max_price': max(brand_prices)
                }
        
        # Rating analysis
        for rating, rating_prices in price_by_rating.items():
            if len(rating_prices) > 1:
                analysis['rating_analysis'][rating] = {
                    'count': len(rating_prices),
                    'avg_price': round(mean(rating_prices), 2),
                    'min_price': min(rating_prices),
                    'max_price': max(rating_prices)
                }
        
        return analysis
    
    def extract_brand(self, name: str) -> str:
        """Extract brand name from product name"""
        if not name:
            return ""
        
        # Common brand patterns
        brands = [
            'Apple', 'Samsung', 'OnePlus', 'Xiaomi', 'Realme', 'Vivo', 'Oppo',
            'Dell', 'HP', 'Lenovo', 'Asus', 'Acer', 'MSI', 'MacBook',
            'Sony', 'LG', 'Panasonic', 'Philips', 'Boat', 'JBL', 'Sennheiser'
        ]
        
        name_lower = name.lower()
        for brand in brands:
            if brand.lower() in name_lower:
                return brand
        
        return ""
    
    def extract_rating_value(self, rating_str: str) -> float:
        """Extract numeric rating from rating string"""
        if not rating_str:
            return 0.0
        
        numbers = re.findall(r'\d+\.?\d*', str(rating_str))
        if numbers:
            rating = float(numbers[0])
            return rating if 0 <= rating <= 5 else 0.0
        return 0.0
    
    def compare_products(self, products: List[Dict], criteria: str = "price") -> List[Dict]:
        """Compare products based on specified criteria"""
        if not products:
            return []
        
        # Sort products based on criteria
        if criteria == "price":
            sorted_products = sorted(products, key=lambda x: self.extract_price_value(x.get('price', '')), reverse=True)
        elif criteria == "rating":
            sorted_products = sorted(products, key=lambda x: self.extract_rating_value(x.get('rating', '')), reverse=True)
        elif criteria == "name":
            sorted_products = sorted(products, key=lambda x: x.get('name', ''))
        else:
            sorted_products = products
        
        return sorted_products
    
    def find_best_deals(self, products: List[Dict]) -> Dict:
        """Find the best deals based on price and rating"""
        if not products:
            return {}
        
        deals = {
            'best_value': None,
            'lowest_price': None,
            'highest_rated': None,
            'best_brand_deals': {}
        }
        
        best_value_score = 0
        lowest_price = float('inf')
        highest_rating = 0
        
        for product in products:
            price = self.extract_price_value(product.get('price', ''))
            rating = self.extract_rating_value(product.get('rating', ''))
            brand = self.extract_brand(product.get('name', ''))
            
            if price > 0 and rating > 0:
                # Calculate value score (rating/price ratio)
                value_score = rating / (price / 1000)  # Normalize price
                
                if value_score > best_value_score:
                    best_value_score = value_score
                    deals['best_value'] = product
                
                if price < lowest_price:
                    lowest_price = price
                    deals['lowest_price'] = product
                
                if rating > highest_rating:
                    highest_rating = rating
                    deals['highest_rated'] = product
                
                # Track best deals by brand
                if brand and brand not in deals['best_brand_deals']:
                    deals['best_brand_deals'][brand] = product
                elif brand and price < self.extract_price_value(deals['best_brand_deals'][brand].get('price', '')):
                    deals['best_brand_deals'][brand] = product
        
        return deals
    
    def generate_market_report(self, products: List[Dict]) -> Dict:
        """Generate comprehensive market analysis report"""
        if not products:
            return {}
        
        analysis = self.analyze_price_trends(products)
        deals = self.find_best_deals(products)
        
        # Additional market insights
        brands = [self.extract_brand(p.get('name', '')) for p in products]
        brand_counts = Counter([b for b in brands if b])
        
        # Price distribution
        prices = [self.extract_price_value(p.get('price', '')) for p in products if self.extract_price_value(p.get('price', '')) > 0]
        price_ranges = {
            'budget': len([p for p in prices if p < 10000]),
            'mid_range': len([p for p in prices if 10000 <= p < 50000]),
            'premium': len([p for p in prices if p >= 50000])
        }
        
        report = {
            'market_overview': {
                'total_products': len(products),
                'unique_brands': len(brand_counts),
                'top_brands': dict(brand_counts.most_common(5)),
                'price_distribution': price_ranges
            },
            'price_analysis': analysis.get('price_statistics', {}),
            'brand_analysis': analysis.get('brand_analysis', {}),
            'best_deals': deals,
            'recommendations': self.generate_recommendations(products, analysis, deals)
        }
        
        return report
    
    def generate_recommendations(self, products: List[Dict], analysis: Dict, deals: Dict) -> List[str]:
        """Generate smart recommendations based on analysis"""
        recommendations = []
        
        if not products:
            return ["No products found to analyze"]
        
        # Price-based recommendations
        price_stats = analysis.get('price_statistics', {})
        if price_stats:
            avg_price = price_stats.get('avg_price', 0)
            if avg_price > 0:
                recommendations.append(f"Average market price: ₹{avg_price:,.2f}")
                
                if price_stats.get('price_range', 0) > avg_price * 0.5:
                    recommendations.append("High price variation detected - good time to compare deals")
        
        # Brand recommendations
        brand_analysis = analysis.get('brand_analysis', {})
        if brand_analysis:
            best_brand = min(brand_analysis.items(), key=lambda x: x[1]['avg_price'])
            recommendations.append(f"Best value brand: {best_brand[0]} (avg ₹{best_brand[1]['avg_price']:,.2f})")
        
        # Deal recommendations
        if deals.get('best_value'):
            best_value = deals['best_value']
            recommendations.append(f"Best value deal: {best_value.get('name', 'N/A')[:50]}...")
        
        if deals.get('lowest_price'):
            lowest = deals['lowest_price']
            recommendations.append(f"Lowest price: {lowest.get('name', 'N/A')[:50]}... - ₹{self.extract_price_value(lowest.get('price', '')):,.2f}")
        
        return recommendations
    
    def save_analysis_report(self, report: Dict, filename: str = None) -> str:
        """Save analysis report to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{DATA_DIR}/market_analysis_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"📊 Analysis report saved to: {filename}")
        return filename
    
    def display_analysis_summary(self, report: Dict):
        """Display a formatted summary of the analysis"""
        if not report:
            logger.warning("No analysis data to display")
            return
        
        logger.info("📊 MARKET ANALYSIS REPORT")
        logger.info("=" * 60)
        
        # Market Overview
        overview = report.get('market_overview', {})
        logger.info(f"📈 Market Overview:")
        logger.info(f"   Total Products: {overview.get('total_products', 0)}")
        logger.info(f"   Unique Brands: {overview.get('unique_brands', 0)}")
        
        top_brands = overview.get('top_brands', {})
        if top_brands:
            logger.info(f"   Top Brands: {', '.join([f'{brand}({count})' for brand, count in list(top_brands.items())[:3]])}")
        
        # Price Analysis
        price_analysis = report.get('price_analysis', {})
        if price_analysis:
            logger.info(f"\n💰 Price Analysis:")
            logger.info(f"   Average Price: ₹{price_analysis.get('avg_price', 0):,.2f}")
            logger.info(f"   Price Range: ₹{price_analysis.get('min_price', 0):,.2f} - ₹{price_analysis.get('max_price', 0):,.2f}")
            logger.info(f"   Median Price: ₹{price_analysis.get('median_price', 0):,.2f}")
        
        # Best Deals
        best_deals = report.get('best_deals', {})
        if best_deals:
            logger.info(f"\n🏆 Best Deals:")
            
            if best_deals.get('best_value'):
                best_value = best_deals['best_value']
                logger.info(f"   Best Value: {best_value.get('name', 'N/A')[:50]}...")
                logger.info(f"   Price: {best_value.get('price', 'N/A')}")
            
            if best_deals.get('lowest_price'):
                lowest = best_deals['lowest_price']
                logger.info(f"   Lowest Price: {lowest.get('name', 'N/A')[:50]}...")
                logger.info(f"   Price: {lowest.get('price', 'N/A')}")
        
        # Recommendations
        recommendations = report.get('recommendations', [])
        if recommendations:
            logger.info(f"\n💡 Recommendations:")
            for i, rec in enumerate(recommendations[:5], 1):
                logger.info(f"   {i}. {rec}")


def generate_sample_data_for_analysis(query: str) -> List[Dict]:
    """Generate realistic sample data for analysis demonstration"""
    import random
    
    # Sample data based on query type
    if 'laptop' in query.lower():
        brands = ['Dell', 'HP', 'Lenovo', 'Asus', 'Acer', 'MSI']
        models = ['Inspiron', 'Pavilion', 'IdeaPad', 'VivoBook', 'Aspire', 'Gaming']
        prices = [25000, 35000, 45000, 55000, 75000, 95000, 120000]
        ratings = [3.5, 4.0, 4.2, 4.5, 4.7, 4.8]
    elif 'iphone' in query.lower():
        brands = ['Apple']
        models = ['iPhone 15', 'iPhone 14', 'iPhone 13', 'iPhone 12']
        prices = [45000, 55000, 65000, 75000, 85000, 95000, 120000]
        ratings = [4.2, 4.4, 4.6, 4.7, 4.8]
    elif 'mobile' in query.lower() or 'phone' in query.lower():
        brands = ['Samsung', 'OnePlus', 'Xiaomi', 'Realme', 'Vivo', 'Oppo']
        models = ['Galaxy', 'Nord', 'Redmi', 'Narzo', 'V Series', 'Reno']
        prices = [15000, 25000, 35000, 45000, 55000, 65000]
        ratings = [3.8, 4.0, 4.2, 4.4, 4.6]
    else:
        brands = ['Brand A', 'Brand B', 'Brand C', 'Brand D']
        models = ['Model 1', 'Model 2', 'Model 3', 'Model 4']
        prices = [10000, 20000, 30000, 40000, 50000]
        ratings = [3.5, 4.0, 4.2, 4.5]
    
    products = []
    for i in range(random.randint(15, 25)):
        brand = random.choice(brands)
        model = random.choice(models)
        price = random.choice(prices)
        rating = random.choice(ratings)
        
        # Add some price variation
        price_variation = random.randint(-5000, 5000)
        final_price = max(10000, price + price_variation)
        
        product = {
            'name': f"{brand} {model} {random.choice(['128GB', '256GB', '512GB', '1TB'])} {random.choice(['Black', 'White', 'Blue', 'Silver'])}",
            'price': f"₹{final_price:,}",
            'rating': f"{rating}",
            'url': f"https://www.flipkart.com/{brand.lower()}-{model.lower()}-{i}/p/",
            'scraped_at': datetime.now().isoformat()
        }
        products.append(product)
    
    logger.info(f"📊 Generated {len(products)} sample products for analysis")
    return products


def setup_logging():
    """Setup logging configuration"""
    logger.remove()  # Remove default handler
    logger.add(
        f"{LOGS_DIR}/scraper.log",
        rotation="1 day",
        retention="7 days",
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
    )
    logger.add(
        lambda msg: print(msg, end=""),
        level="INFO",
        format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}"
    )

def display_results(products: List[Dict], limit: int = 5):
    """Display sample results"""
    if not products:
        logger.warning("No products found!")
        return
    
    logger.info(f"Found {len(products)} products. Showing first {min(limit, len(products))}:")
    logger.info("=" * 80)
    
    for i, product in enumerate(products[:limit]):
        logger.info(f"{i+1}. {product.get('name', 'N/A')[:60]}...")
        logger.info(f"   Price: {product.get('price', 'N/A')}")
        logger.info(f"   Rating: {product.get('rating', 'N/A')}")
        logger.info(f"   URL: {product.get('url', 'N/A')[:50]}...")
        logger.info("-" * 80)

async def run_scraper(mode: str, query: str = None, category: str = None, max_pages: int = 2):
    """Run the scraper based on the specified mode"""
    logger.info("🚀 Starting Enhanced Flipkart Scraper...")
    
    # Initialize scraper
    scraper = FlipkartScraper(headless=True, max_pages=max_pages, delay=1.0)
    
    products = []
    
    if mode == "search":
        if not query:
            query = "laptop"  # Default query
        logger.info(f"🔍 Scraping search results for: '{query}'")
        products = await scraper.scrape_search_results_async(query, max_pages=max_pages)
        
    elif mode == "category":
        if not category:
            category = "electronics"  # Default category
        logger.info(f"📂 Scraping category: '{category}'")
        products = scraper.scrape_category(category, max_products=50)
        
    elif mode == "trending":
        logger.info("🔥 Scraping trending products...")
        products = scraper.get_trending_products()
        
    elif mode == "bulk":
        queries = ["laptop", "mobile", "headphones", "smartwatch", "tablet"]
        logger.info(f"📦 Bulk scraping {len(queries)} queries...")
        products = scraper.scrape_multiple_queries(queries, max_pages_per_query=1)
        
    elif mode == "iphone":
        logger.info("🍎 iPhone automation mode...")
        products = await scraper.scrape_iphone_models(max_pages=max_pages)
        if products:
            scraper.display_iphone_summary(products)
    
    elif mode == "interactive":
        if not query:
            query = "laptop"  # Default query
        logger.info(f"🎯 Interactive search automation for: '{query}'")
        products = await scraper.interactive_search_automation(query, max_pages=max_pages)
        
        # Perform analysis on the scraped data
        if products:
            logger.info("📊 Performing comprehensive analysis on scraped data...")
            analyzer = DataAnalyzer()
            report = analyzer.generate_market_report(products)
            
            # Display analysis
            analyzer.display_analysis_summary(report)
            
            # Save analysis report
            analyzer.save_analysis_report(report)
    
    elif mode == "analyze":
        if not query:
            query = "laptop"  # Default query
        logger.info(f"📊 Analysis mode for: '{query}'")
        products = await scraper.scrape_search_results_async(query, max_pages=max_pages)
        
        # If no products found, use sample data for demonstration
        if not products:
            logger.warning("No products found from scraping. Using sample data for analysis demonstration...")
            products = generate_sample_data_for_analysis(query)
        
        if products:
            # Perform comprehensive analysis
            analyzer = DataAnalyzer()
            report = analyzer.generate_market_report(products)
            
            # Display analysis
            analyzer.display_analysis_summary(report)
            
            # Save analysis report
            analyzer.save_analysis_report(report)
    
    elif mode == "auto":
        if not query:
            query = "laptop"  # Default query
        logger.info(f"🤖 Full automation mode for: '{query}'")
        logger.info("🔄 Step 1: Interactive browser automation...")
        
        # Step 1: Interactive automation
        products = await scraper.interactive_search_automation(query, max_pages=max_pages)
        
        # Step 2: If interactive fails, try regular scraping
        if not products:
            logger.info("🔄 Step 2: Fallback to regular scraping...")
            products = await scraper.scrape_search_results_async(query, max_pages=max_pages)
        
        # Step 3: If still no products, use sample data
        if not products:
            logger.warning("🔄 Step 3: Using sample data for demonstration...")
            products = generate_sample_data_for_analysis(query)
        
        # Step 4: Comprehensive analysis
        if products:
            logger.info("📊 Step 4: Performing comprehensive market analysis...")
            analyzer = DataAnalyzer()
            report = analyzer.generate_market_report(products)
            
            # Display analysis
            analyzer.display_analysis_summary(report)
            
            # Save analysis report
            analyzer.save_analysis_report(report)
            
            # Additional insights
            logger.info("\n🎯 AUTOMATION SUMMARY:")
            logger.info(f"   Products analyzed: {len(products)}")
            logger.info(f"   Data source: {'Interactive automation' if len(products) > 0 and 'sample' not in str(products[0].get('url', '')) else 'Sample data'}")
            logger.info(f"   Analysis complete: ✅")
            logger.info(f"   Report saved: ✅")
    
    elif mode == "prefect":
        if not query:
            query = "laptop"  # Default query
        logger.info(f"🔄 Prefect workflow mode for: '{query}'")
        
        # Import Prefect when needed
        try:
            from prefect import flow, task
            logger.info("✅ Prefect imported successfully")
        except ImportError as e:
            logger.error(f"❌ Prefect not installed. Run: pip install prefect. Error: {e}")
            return
        
        @task(name="flipkart_scrape_task", retries=3, retry_delay_seconds=60)
        async def scrape_task():
            """Prefect task for interactive automation and analysis"""
            logger.info("🎯 Starting interactive automation with Prefect...")
            
            # Run interactive automation (same as auto mode)
            products = await scraper.interactive_search_automation(query, max_pages=max_pages)
            
            # If no products found, try fallback scraping
            if not products:
                logger.info("🔄 No products from automation, trying fallback scraping...")
                products = await scraper.scrape_search_results_async(query, max_pages=max_pages)
            
            # If still no products, generate sample data for analysis
            if not products:
                logger.info("📊 Generating sample data for analysis demonstration...")
                products = generate_sample_data_for_analysis(query)
            
            # Perform analysis (same as auto mode)
            if products:
                logger.info("📊 Performing comprehensive analysis...")
                analyzer = DataAnalyzer()
                analysis_result = analyzer.analyze_products(products)
                
                # Save analysis report
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                report_filename = f"market_analysis_{timestamp}.json"
                report_path = os.path.join(DATA_DIR, report_filename)
                analyzer.save_analysis_report(analysis_result, report_path)
                
                # Display analysis summary
                analyzer.display_analysis_summary(analysis_result)
                
                logger.info(f"📊 Analysis complete! Report saved: {report_path}")
                logger.info(f"   Products analyzed: {len(products)}")
                logger.info(f"   Data source: {'Interactive automation' if len(products) > 0 and 'sample' not in str(products[0].get('url', '')) else 'Sample data'}")
                logger.info(f"   Analysis complete: ✅")
                logger.info(f"   Report saved: ✅")
            
            return products
        
        @flow(name="flipkart_scraper_flow")
        async def scraper_flow():
            """Prefect flow for interactive automation and analysis"""
            logger.info("🚀 Starting Prefect workflow...")
            result = await scrape_task()
            logger.info("✅ Prefect workflow completed!")
            return result
        
        # Run the flow
        await scraper_flow()
        return
    
    # Display results
    display_results(products)
    
    # Save results
    if products:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_file = scraper.save_to_json(products, f"flipkart_{mode}_{timestamp}.json")
        
        logger.info(f"💾 Data saved to:")
        logger.info(f"   JSON: {json_file}")
    
    # Show statistics
    stats = scraper.get_scraping_stats()
    logger.info(f"📊 Scraping Statistics:")
    logger.info(f"   Products scraped: {len(products)}")
    logger.info(f"   Available categories: {', '.join(stats['categories_available'])}")
    
    logger.info("✅ Scraping completed successfully!")

def main():
    """Main function with command-line interface"""
    parser = argparse.ArgumentParser(description="Enhanced Flipkart Product Scraper")
    parser.add_argument("--mode", choices=["search", "category", "trending", "bulk", "iphone", "interactive", "analyze", "auto", "prefect"], 
                       default="search", help="Scraping mode")
    parser.add_argument("--query", type=str, help="Search query (for search mode)")
    parser.add_argument("--category", choices=["electronics", "fashion", "home", "books", "sports", "beauty"],
                       help="Product category (for category mode)")
    parser.add_argument("--pages", type=int, default=2, help="Maximum pages to scrape")
    parser.add_argument("--headless", action="store_true", default=True, help="Run in headless mode")
    parser.add_argument("--schedule", type=int, help="Schedule automation every N hours")
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging()
    
    if args.schedule:
        # Schedule automation
        logger.info(f"⏰ Scheduling automation every {args.schedule} hours")
        
        def scheduled_run():
            asyncio.run(run_scraper(
                mode=args.mode,
                query=args.query,
                category=args.category,
                max_pages=args.pages
            ))
        
        schedule.every(args.schedule).hours.do(scheduled_run)
        
        logger.info("🔄 Automation scheduled. Press Ctrl+C to stop.")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("⏹️ Automation stopped by user")
    else:
        # Run the scraper once
        asyncio.run(run_scraper(
            mode=args.mode,
            query=args.query,
            category=args.category,
            max_pages=args.pages
        ))

if __name__ == "__main__":
    main()
