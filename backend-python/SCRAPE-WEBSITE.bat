@echo off
echo.
echo ========================================
echo   Website Scraper (JavaScript-Aware)
echo ========================================
echo.
echo This will scrape https://ihp.ind.in/
echo using Playwright (headless browser)
echo.
echo This may take 1-2 minutes...
echo.
pause

python scrape_website.py

echo.
echo ========================================
echo.
echo Scraped data saved to:
echo app\data\scraped_knowledge.json
echo.
echo To view: Open the file in a text editor
echo.
pause
