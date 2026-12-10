# Product Image Testing Guide

## Overview
This chatbot has 14 products with images dynamically loaded based on user queries. All products are configured in the knowledge base with correct image URLs.

## Product Catalog

### Honey Products (6 varieties)
1. **Acacia Honey** - ₹349 (Regular: ₹599)
   - Test queries: "acacia honey", "show me acacia", "acacia honey price"
   - Image: ✅ Configured

2. **Ajwain Honey** - ₹349 (Regular: ₹599)
   - Test queries: "ajwain honey", "honey for digestion", "ajwain"
   - Image: ✅ Configured

3. **Fennel Honey** - ₹349 (Regular: ₹599)
   - Test queries: "fennel honey", "saunf honey", "fennel"
   - Image: ✅ Configured

4. **Jamun Honey** - ₹349 (Regular: ₹599)
   - Test queries: "jamun honey", "blackberry honey", "jamun"
   - Image: ✅ Configured

5. **Kesar Honey** - ₹549 (Regular: ₹699)
   - Test queries: "kesar honey", "saffron honey", "kesar", "kesar honey with price"
   - Image: ✅ Configured

6. **Wild Forest Honey** (Multiflora) - ₹349 (Regular: ₹599)
   - Test queries: "wild forest honey", "multiflora honey", "forest honey"
   - Image: ✅ Configured

### Aromatherapy Kits (2 variants)
7. **Aroma Therapy Kit Men** - ₹1,347 (Regular: ₹1,925)
   - Test queries: "breathe pure men", "aroma therapy for men", "lemon aromatherapy"
   - Image: ✅ Configured

8. **Aroma Therapy Kit Women** - ₹1,347 (Regular: ₹1,925)
   - Test queries: "breathe pure women", "aroma therapy for women", "rose aromatherapy"
   - Image: ✅ Configured

### Wellness Products (3 items)
9. **OJAS Immunity Booster** - ₹420 (Regular: ₹599)
   - Test queries: "immunity booster", "boost immunity", "immune support"
   - Image: ✅ Configured

10. **OJAS Aloe Vera Juice** - ₹299 (Regular: ₹399)
    - Test queries: "aloe vera juice", "aloe juice", "plant based drink"
    - Image: ✅ Configured

11. **OJAS Stevia Powder** - ₹249 (Regular: ₹349)
    - Test queries: "stevia", "sugar substitute", "zero calorie sweetener"
    - Image: ✅ Configured

### Gift Packs (3 items)
12. **Honey Gift Pack** - ₹799 (Regular: ₹1,023)
    - Test queries: "honey gift pack", "family pack", "6 honey varieties"
    - Image: ✅ Configured

13. **Premium Himalayan Collection** - ₹1,899 (Regular: ₹2,199)
    - Test queries: "premium collection", "himalayan collection", "wellness hamper"
    - Image: ✅ Configured

14. **Wedding Gift Pack 1** - ₹2,999 (Regular: ₹3,499)
    - Test queries: "wedding gift", "wedding hamper", "bulk wedding order"
    - Image: ✅ Configured

## How to Test

### Step 1: Open the Chatbot
1. Run `START-CHATBOT.bat` or open `test-chatbot.html` in browser
2. Complete onboarding (name, mobile, email)

### Step 2: Test Individual Products
Test each product by asking about it:
- "Tell me about [product name]"
- "Show me [product name]"
- "What is the price of [product name]?"
- "[product name] with price"

### Step 3: Test Multiple Products
- "Show me all honey varieties"
- "What wellness products do you have?"
- "I need aromatherapy kits"

### Step 4: Test Variations
- Partial names: "kesar", "jamun", "stevia"
- Misspellings: "accacia", "keshar", "aloevera"
- Synonyms: "saffron honey" for kesar, "forest honey" for multiflora

## Expected Behavior

✅ **What SHOULD happen:**
- Product image displays alongside the response
- Image loads correctly (no broken image icon)
- Pricing information is included in text
- Multiple products show multiple images

❌ **What should NOT happen:**
- Blank image placeholder
- Broken image icon
- Wrong product image
- No image when product is mentioned

## Verification Checklist

For EACH product test:
- [ ] Image appears in chat response
- [ ] Image loads successfully (not broken)
- [ ] Image matches the product (correct honey/product)
- [ ] Price is mentioned in response
- [ ] Product name is in response

## Technical Details

### Knowledge Base Location
`backend-python/app/data/manual_knowledge.json`

### Image URL Format
All products use: `https://ihp.ind.in/assets/[filename]-[hash].[ext]`

### Backend Logic
- File: `app/chat/chat_controller.py`
- Function: `handle_chat_message()`
- Scoring: Products within 2 points of top match get images
- Format: Supports both `{"url": "...", "alt": "..."}` and string URLs

### Frontend Rendering
- File: `test-chatbot.html`
- Images rendered inline with messages
- Responsive design for mobile/desktop

## Troubleshooting

### No Images Appearing
1. Check browser console for errors
2. Verify backend is running on port 3001
3. Restart backend: `python -m uvicorn app.main:app --reload --port 3001`
4. Clear browser cache

### Wrong Image Displayed
1. Check knowledge base has correct URL for that product
2. Run: `python verify_all_products.py`
3. Restart backend to reload knowledge base

### Broken Image Icon
1. Verify image URL is accessible: visit URL in browser
2. Check internet connection
3. Verify URL format in knowledge base

## Success Criteria

✅ **System is working correctly when:**
- All 14 products have been tested individually
- Each product displays its correct image
- Multiple product queries show all relevant images
- Partial names and variations work correctly
- Mobile and desktop both render images properly

## Test Results Log

Date: [Fill in when testing]

| Product | Test Query | Image Displayed | Correct Image | Notes |
|---------|------------|-----------------|---------------|-------|
| Acacia Honey | "acacia honey" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Ajwain Honey | "ajwain honey" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Fennel Honey | "fennel honey" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Jamun Honey | "jamun honey" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Kesar Honey | "kesar honey" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Wild Forest | "forest honey" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Breathe Pure Men | "breathe pure men" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Breathe Pure Women | "breathe pure women" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Immunity Booster | "immunity booster" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Aloe Vera Juice | "aloe vera juice" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Stevia Powder | "stevia powder" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Honey Gift Pack | "honey gift pack" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Premium Collection | "premium himalayan" | ☐ Yes ☐ No | ☐ Yes ☐ No | |
| Wedding Gift | "wedding gift" | ☐ Yes ☐ No | ☐ Yes ☐ No | |

## Additional Features

### Fallback Behavior
- If no image is configured: shows text-only response (graceful degradation)
- If image URL is broken: browser shows broken image icon (needs manual fix)

### Dynamic Product Detection
- System uses keyword matching and relevance scoring
- Supports partial product names
- Case-insensitive matching
- Multi-product queries supported

### Mobile Optimization
- Images resize responsively
- Touch-friendly interface
- Fast loading on mobile networks
