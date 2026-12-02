# OJAS Brochure Setup Guide 📄

## Overview
Brochure entry successfully added to knowledge base! When users ask for brochure, catalog, or product list, the chatbot will show the OJAS brochure image.

---

## ✅ What's Done:
- ✅ Brochure entry added to `manual_knowledge.json`
- ✅ 15 keywords configured for brochure queries
- ✅ Image path configured: `/images/ojas-brochure.png`
- ✅ Knowledge base updated (74 total entries)

---

## 🖼️ Required: Add Brochure Image

### Step 1: Add Image File

You need to add `ojas-brochure.png` to the images folder:

**Local Development:**
```
widget/images/ojas-brochure.png
```

**On VPS (after deployment):**
```bash
# Upload via SCP
scp ojas-brochure.png chatbot@your-vps-ip:~/chatbot-/dental-chatbot/widget/images/

# Or upload to /var/www/chatbot/images/ if serving from nginx
```

**Image Requirements:**
- Format: PNG (or JPEG/JPG)
- Recommended size: 1200x1600px (portrait) or 1600x1200px (landscape)
- File size: < 2MB for fast loading
- Clear, readable product information

---

## 🧪 Test Queries

After adding the image, test with these queries:

### Primary Queries:
- "Show me brochure"
- "Product brochure"
- "OJAS brochure"
- "Send me brochure"

### Catalog Queries:
- "Product catalog"
- "Show me all products"
- "Complete product list"
- "What products do you have?"

### Download Queries:
- "Download brochure"
- "Share brochure"
- "Product details"

---

## 🔧 Backend Restart (After Adding Image)

### Local Development:
Backend will auto-reload if running with `--reload` flag.

If not auto-reloading:
```bash
# Stop current backend (Ctrl+C)
# Restart
python -m uvicorn app.main:app --reload --port 3001
```

### On VPS:
```bash
# Restart service
sudo systemctl restart chatbot.service

# Check status
sudo systemctl status chatbot.service

# View logs
sudo journalctl -u chatbot.service -f
```

---

## 📋 Brochure Entry Details

**ID:** `ojas-brochure`

**Keywords (15):**
- brochure
- catalog
- product catalog
- product list
- all products
- products brochure
- ojas brochure
- product brochure
- show me brochure
- send brochure
- share brochure
- download brochure
- product details
- complete list
- full catalog

**Image Path:** `/images/ojas-brochure.png`

**Content:** Complete OJAS product catalog including honey varieties, aromatherapy kits, wellness products, and gift hampers.

---

## 🎨 Creating the Brochure Image

If you need to create the brochure image, include:

### Essential Information:
1. **Header:** OJAS Himalayan Herbs logo and branding
2. **Product Categories:**
   - 🍯 Himalayan Honey (6 varieties)
   - 🌸 Aromatherapy Kits (Men & Women)
   - 💚 Wellness Products (Immunity, Aloe Vera, Stevia)
   - 🎁 Gift Hampers (7 options)
3. **Product Images:** Show key products with images
4. **Pricing:** Include MRP for main products
5. **Contact Info:**
   - Website: https://ihp.ind.in
   - Phone: +91 95600 35488
   - CSIR-IHBT Palampur technology mention
6. **Call to Action:** "Order Now" or "Contact Us"

### Design Tips:
- Use OJAS brand colors (green, white, gold)
- Keep layout clean and organized
- Use high-quality product images
- Make text readable (minimum 12pt font)
- Include product benefits/features
- Add QR code linking to website (optional)

---

## 🔄 Update Brochure Image

To update the brochure in the future:

1. **Replace Image File:**
   ```bash
   # Simply replace the file with new version
   # Keep same filename: ojas-brochure.png
   ```

2. **Clear Browser Cache:**
   - Users may need to refresh (Ctrl+F5)
   - Or version the filename: `ojas-brochure-v2.png`

3. **Update Knowledge Base (if changing filename):**
   ```bash
   # Edit manual_knowledge.json
   # Update image URL in ojas-brochure entry
   # Restart backend
   ```

---

## 📊 Expected Behavior

### Query: "show me brochure"

**Response:**
- Chatbot explains OJAS product range
- Displays brochure image inline in chat
- Provides contact information
- Offers to help with specific products

**Image Display:**
- ✅ Image loads inline in chat widget
- ✅ Clickable to view full size
- ✅ Alt text for accessibility
- ✅ Responsive on mobile

---

## 🐛 Troubleshooting

### Image Not Showing:

**Check 1:** File exists
```bash
ls widget/images/ojas-brochure.png
```

**Check 2:** Correct path in knowledge base
```bash
# Check entry in manual_knowledge.json
grep -A 5 "ojas-brochure" backend-python/app/data/manual_knowledge.json
```

**Check 3:** Backend restarted
```bash
sudo systemctl restart chatbot.service
```

**Check 4:** Image accessible via URL
```bash
# Local: http://localhost:8000/images/ojas-brochure.png
# VPS: http://your-vps-ip/images/ojas-brochure.png
curl -I http://localhost:8000/images/ojas-brochure.png
```

**Check 5:** Browser cache
- Clear cache (Ctrl+Shift+Del)
- Hard refresh (Ctrl+F5)
- Try incognito mode

### Wrong Image Showing:

**Issue:** Other product images showing instead of brochure

**Solution:** 
- Brochure entry has high keyword match
- Should score highest for "brochure" queries
- Check scoring in backend logs
- Verify brochure entry exists in knowledge base

### Brochure Not Matching Query:

**Issue:** User says "brochure" but nothing shows

**Solution:**
- Add more keywords to brochure entry
- Check search.py scoring logic
- Verify context filter (should be "wellness")
- Check backend logs for search results

---

## 📱 Mobile Optimization

Ensure brochure displays well on mobile:

1. **Image Format:**
   - Portrait: 1200x1600px (better for mobile)
   - Landscape: 1600x1200px (better for desktop)
   - Or create 2 versions and serve based on device

2. **File Size:**
   - Optimize to < 500KB for mobile
   - Use compression tools (TinyPNG, ImageOptim)

3. **Text Readability:**
   - Minimum font size: 14pt
   - High contrast text
   - Avoid tiny details

---

## 🚀 Next Steps

### Now:
1. ✅ Create/Get `ojas-brochure.png` image
2. ✅ Add to `widget/images/` folder
3. ✅ Restart backend
4. ✅ Test with "show me brochure" query

### Later (Optional):
- Create multiple brochure versions (Hindi/English)
- Add PDF download link
- Create separate brochures per category
- Track brochure view analytics

---

## 📄 Alternative: PDF Brochure

If you prefer PDF instead of image:

1. **Upload PDF:**
   ```
   widget/images/ojas-brochure.pdf
   ```

2. **Update Entry:**
   ```json
   "content": "Download OJAS Product Brochure PDF: https://your-domain.com/images/ojas-brochure.pdf"
   ```

3. **Provide Download Link:**
   - Chatbot can share PDF link
   - User clicks to download
   - Works on all devices

---

## ✅ Checklist

- [ ] Brochure image created/obtained
- [ ] Image added to `widget/images/ojas-brochure.png`
- [ ] Image optimized (< 2MB, good quality)
- [ ] Backend restarted
- [ ] Tested query: "show me brochure"
- [ ] Image displays correctly in chat
- [ ] Mobile display verified
- [ ] VPS deployment updated (if applicable)

---

## 📞 Support

If brochure not working:
1. Check backend logs: `sudo journalctl -u chatbot.service -f`
2. Verify image path: `/images/ojas-brochure.png`
3. Test image URL directly in browser
4. Confirm knowledge base entry exists

---

**Status:** ✅ Entry Added | ⚠️ Image Pending | 🧪 Testing Required

**Last Updated:** After adding brochure entry to knowledge base
