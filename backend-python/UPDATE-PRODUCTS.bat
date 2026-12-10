@echo off
echo.
echo ========================================
echo   Update OJAS Product Catalog
echo ========================================
echo.
echo This will update the chatbot's knowledge
echo with all OJAS products from UPDATE-PRODUCTS.json
echo.
pause

python update_products.py

echo.
echo ========================================
echo.
pause
