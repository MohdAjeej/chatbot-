"""
Advanced website scraper using Playwright to handle JavaScript-rendered sites.
This scraper can extract content from React/Next.js sites like ihp.ind.in.
"""
import os
import json
import re
import hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urljoin, urlparse

DATA_DIR = Path(__file__).parent / "app" / "data"
OUT_PATH = DATA_DIR / "scraped_knowledge.json"

TARGET_URL = "https://ihp.ind.in/"
MIN_TEXT_LENGTH = 50  # Minimum text length to consider

def clean_text(text):
    """Clean and normalize text"""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_product_data(page):
    """Extract product information from the page"""
    products = []
    
    try:
        # Wait for content to load
        page.wait_for_load_state('networkidle', timeout=10000)
        
        # Get page title
        title = page.title()
        
        # Get main content
        main_content = page.locator('main, [role="main"], .main-content, #main-content').first
        if main_content.count() > 0:
            content_text = clean_text(main_content.inner_text())
        else:
            content_text = clean_text(page.locator('body').inner_text())
        
        # Try to find product cards or sections
        product_selectors = [
            '[class*="product"]',
            '[class*="item"]',
            '[class*="card"]',
            'article',
            'section'
        ]
        
        for selector in product_selectors:
            elements = page.locator(selector).all()
            
            for element in elements[:20]:  # Limit to first 20 to avoid too much data
                try:
                    text = clean_text(element.inner_text())
                    if len(text) < MIN_TEXT_LENGTH:
                        continue
                    
                    # Try to find images within this element
                    images = element.locator('img').all()
                    image_url = None
                    if images:
                        img = images[0]
                        image_url = img.get_attribute('src')
                        if image_url and not image_url.startswith('http'):
                            image_url = urljoin(TARGET_URL, image_url)
                    
                    # Try to extract price
                    price_match = re.search(r'₹\s*(\d+[\d,]*)', text)
                    price = price_match.group(0) if price_match else None
                    
                    # Create product entry
                    product_id = hashlib.md5(text[:100].encode()).hexdigest()[:12]
                    
                    products.append({
                        'id': f'scraped-{product_id}',
                        'text': text[:500],  # Limit text length
                        'price': price,
                        'image_url': image_url,
                        'source_url': page.url
                    })
                    
                except Exception as e:
                    continue
        
        # If no products found, save page content
        if not products and len(content_text) > MIN_TEXT_LENGTH:
            products.append({
                'id': f'scraped-page-{hashlib.md5(page.url.encode()).hexdigest()[:12]}',
                'title': title,
                'text': content_text[:1000],  # Limit text
                'source_url': page.url
            })
        
    except Exception as e:
        print(f"Error extracting from page: {e}")
    
    return products

def scrape_website(url, max_pages=10):
    """Scrape website using Playwright"""
    print(f"🌐 Starting to scrape: {url}")
    print(f"   Using Playwright (JavaScript-aware)")
    print()
    
    all_data = []
    visited = set()
    to_visit = [url]
    
    with sync_playwright() as p:
        # Launch browser
        print("🚀 Launching browser...")
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()
        
        pages_scraped = 0
        
        while to_visit and pages_scraped < max_pages:
            current_url = to_visit.pop(0)
            
            if current_url in visited:
                continue
            
            visited.add(current_url)
            pages_scraped += 1
            
            print(f"📄 [{pages_scraped}/{max_pages}] Scraping: {current_url}")
            
            try:
                # Navigate to page
                page.goto(current_url, wait_until='networkidle', timeout=30000)
                
                # Extract data
                page_data = extract_product_data(page)
                all_data.extend(page_data)
                print(f"   ✓ Extracted {len(page_data)} items")
                
                # Find internal links
                if pages_scraped < max_pages:
                    links = page.locator('a[href]').all()
                    for link in links[:50]:  # Limit links to check
                        try:
                            href = link.get_attribute('href')
                            if not href:
                                continue
                            
                            # Make absolute URL
                            absolute_url = urljoin(current_url, href)
                            parsed = urlparse(absolute_url)
                            
                            # Only same domain
                            if parsed.netloc != urlparse(url).netloc:
                                continue
                            
                            # Clean URL
                            clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
                            
                            # Skip certain patterns
                            if any(skip in clean_url.lower() for skip in ['#', 'javascript:', 'mailto:', 'tel:']):
                                continue
                            
                            if clean_url not in visited and clean_url not in to_visit:
                                to_visit.append(clean_url)
                        except:
                            continue
                
            except Exception as e:
                print(f"   ✗ Error: {e}")
        
        browser.close()
    
    print()
    print(f"✅ Scraping complete!")
    print(f"   Pages visited: {pages_scraped}")
    print(f"   Items extracted: {len(all_data)}")
    
    return all_data

def save_data(data, output_path):
    """Save scraped data to JSON file"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Saved to: {output_path}")

def main():
    print("=" * 70)
    print("  Advanced Website Scraper (JavaScript-Aware)")
    print("=" * 70)
    print()
    
    # Scrape website
    data = scrape_website(TARGET_URL, max_pages=15)
    
    if data:
        # Save scraped data
        save_data(data, OUT_PATH)
        
        print()
        print("=" * 70)
        print("  Next Steps:")
        print("=" * 70)
        print()
        print("1. Review scraped data:")
        print(f"   {OUT_PATH}")
        print()
        print("2. Convert to knowledge base format if needed")
        print()
        print("3. Merge with manual_knowledge.json")
        print()
    else:
        print()
        print("⚠️  No data extracted. The website may be:")
        print("   - Protected by anti-scraping measures")
        print("   - Requires login")
        print("   - Uses complex rendering")
        print()
        print("💡 Tip: Check the website manually and add content to")
        print("   manual_knowledge.json instead.")

if __name__ == "__main__":
    main()
