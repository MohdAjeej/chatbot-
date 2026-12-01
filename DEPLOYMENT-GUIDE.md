# Deployment Guide 🚀

## Pre-Deployment Checklist

### 1. **Cleanup Test Files** ✅
```bash
# Run cleanup script
python cleanup-for-production.py

# Or manually delete:
# - Test-*.html files from widget/
# - TESTING-PAGES-README.md
# - Other test documentation
```

### 2. **Environment Variables** ⚠️
Ensure `.env` is NOT committed to Git:
```bash
# Check .gitignore includes:
backend-python/.env
*.env

# Verify:
git status
# .env should NOT appear in untracked files
```

### 3. **Update Configuration** 🔧
Update API endpoints for production in:
- `widget/chat-widget.js` (line ~10)
- `nextjs-widget/ChatWidget.jsx` (props)

---

## Deployment Options

### **Option 1: Railway + GitHub (Recommended - Free)** 🚂

#### Backend (Railway):
1. Push code to GitHub
2. Go to [Railway.app](https://railway.app)
3. Click "New Project" → "Deploy from GitHub"
4. Select your repository
5. Configure:
   ```
   Build Command: cd backend-python && pip install -r requirements.txt
   Start Command: cd backend-python && uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
6. Add Environment Variables:
   ```
   GROQ_API_KEY=your_groq_api_key
   GROQ_MODEL=openai/gpt-oss-120b
   WEBSITE_CONTEXT=both
   ```
7. Deploy! 🎉

**Cost:** FREE (500 hours/month)

#### Frontend (Widget):
Integrate widget into your existing website:
```html
<!-- Add to your website -->
<link rel="stylesheet" href="/path/to/chat-widget.css">
<script src="/path/to/chat-widget.js"></script>
<script>
  const chatWidget = new ChatWidget({
    apiEndpoint: 'https://your-railway-app.up.railway.app/api/chat',
    context: 'wellness', // or 'dental'
    position: 'bottom-right'
  });
</script>
```

---

### **Option 2: Render** 🎨

#### Backend:
1. Push to GitHub
2. Go to [Render.com](https://render.com)
3. New → Web Service
4. Connect GitHub repo
5. Configure:
   ```
   Build Command: cd backend-python && pip install -r requirements.txt
   Start Command: cd backend-python && uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
6. Add Environment Variables (same as Railway)
7. Deploy!

**Cost:** FREE tier available (sleeps after inactivity)

---

### **Option 3: Vercel + Railway** ⚡

#### Backend (Railway):
Same as Option 1

#### Frontend (Vercel - for Next.js):
1. Push to GitHub
2. Import to Vercel
3. Configure:
   ```
   Framework Preset: Next.js
   Root Directory: ./
   Build Command: npm run build
   ```
4. Add Environment Variable:
   ```
   NEXT_PUBLIC_API_URL=https://your-railway-app.up.railway.app
   ```
5. Deploy!

**Cost:** FREE (Hobby plan)

---

### **Option 4: AWS (Advanced)** ☁️

#### Backend (EC2):
1. Launch EC2 instance (Ubuntu)
2. Install Python, pip, dependencies
3. Setup systemd service
4. Configure nginx reverse proxy
5. Setup SSL with Let's Encrypt

#### Frontend:
- S3 + CloudFront (static files)
- Or integrate into existing site

**Cost:** Paid (from ~$10/month)

---

## Post-Deployment Steps

### 1. **Update Widget Configuration**
```javascript
// In your website's HTML
const chatWidget = new ChatWidget({
  apiEndpoint: 'https://YOUR-PRODUCTION-URL/api/chat',
  context: 'wellness', // Change based on page
  position: 'bottom-right'
});
```

### 2. **Test Production**
- [ ] Test specific product queries ("kesar honey")
- [ ] Test blog content queries
- [ ] Verify images load correctly
- [ ] Test context filtering (dental vs wellness)
- [ ] Check CORS settings
- [ ] Verify API key works

### 3. **Monitor**
- Backend logs (Railway/Render dashboard)
- API response times
- Error rates
- Usage metrics

---

## Environment-Specific Configurations

### **Development** (localhost):
```python
# .env
GROQ_API_KEY=your_key
GROQ_MODEL=openai/gpt-oss-120b
WEBSITE_CONTEXT=both
```

### **Production**:
```python
# Set in hosting platform (Railway/Render)
GROQ_API_KEY=your_key
GROQ_MODEL=openai/gpt-oss-120b
WEBSITE_CONTEXT=both
PORT=8080  # Railway sets automatically
```

---

## CORS Configuration

If deploying to different domain, update `app/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-production-domain.com",
        "https://ihp.ind.in",
        "http://localhost:8000"  # Remove in production
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Security Checklist ✅

- [ ] `.env` NOT in Git
- [ ] API key kept secure
- [ ] CORS properly configured
- [ ] HTTPS enabled (Railway/Render provides this)
- [ ] Rate limiting enabled
- [ ] Input validation in place
- [ ] No test endpoints exposed

---

## Integration Guides

### **WordPress** 🎨
```php
// Use wordpress-integration/shortcode.php
// Copy to your theme or create plugin
// Add shortcode [ojas_chatbot context="wellness"]
```

### **Next.js** ⚡
```jsx
// Use nextjs-widget/ChatWidget.jsx
import ChatWidget from '@/components/ChatWidget';

export default function Page() {
  return (
    <>
      {/* Your page content */}
      <ChatWidget 
        apiEndpoint="https://your-api.railway.app/api/chat"
        context="wellness"
      />
    </>
  );
}
```

### **Static HTML** 📄
```html
<!-- Copy widget/chat-widget.js and chat-widget.css -->
<link rel="stylesheet" href="chat-widget.css">
<script src="chat-widget.js"></script>
<script>
  const widget = new ChatWidget({
    apiEndpoint: 'https://your-api.railway.app/api/chat',
    context: 'wellness'
  });
</script>
```

---

## Troubleshooting

### **Backend not responding:**
- Check logs in Railway/Render dashboard
- Verify environment variables set
- Check API key is valid
- Ensure port is correct

### **CORS errors:**
- Update allowed origins in `main.py`
- Redeploy backend

### **Images not loading:**
- Ensure images/ folder deployed
- Check image URLs in knowledge base
- Verify static file serving

### **Slow responses:**
- Check Groq API status
- Monitor backend logs
- Consider caching (Redis)

---

## Scaling Considerations

### **Small Scale** (< 1000 users/day):
- ✅ Railway/Render free tier
- ✅ JSON file knowledge base
- ✅ No caching needed

### **Medium Scale** (1000-10000 users/day):
- ✅ Paid Railway/Render plan
- ⚠️  Consider PostgreSQL for knowledge
- ⚠️  Add Redis caching
- ⚠️  CDN for images

### **Large Scale** (10000+ users/day):
- ✅ AWS/GCP with auto-scaling
- ✅ PostgreSQL + pgvector
- ✅ Redis caching
- ✅ CDN (CloudFront/Cloudflare)
- ✅ Load balancer

---

## Recommended: Railway Deployment (Step-by-Step)

### Step 1: Prepare Repository
```bash
# 1. Clean test files
python cleanup-for-production.py

# 2. Commit changes
git add .
git commit -m "Prepare for production deployment"
git push origin main
```

### Step 2: Deploy on Railway
1. Go to https://railway.app
2. Sign up with GitHub
3. Click "New Project"
4. Select "Deploy from GitHub repo"
5. Choose your repository
6. Railway auto-detects Python

### Step 3: Configure
```bash
# Build Command (Railway settings):
cd backend-python && pip install -r requirements.txt

# Start Command:
cd backend-python && uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Step 4: Environment Variables
Add in Railway dashboard → Variables:
```
GROQ_API_KEY = your_actual_api_key
GROQ_MODEL = openai/gpt-oss-120b
WEBSITE_CONTEXT = both
```

### Step 5: Deploy
- Railway will auto-deploy
- Get URL: `https://your-app-name.up.railway.app`
- Test: `https://your-app-name.up.railway.app/health`

### Step 6: Integrate Widget
```html
<!-- Add to your website -->
<script src="chat-widget.js"></script>
<script>
  new ChatWidget({
    apiEndpoint: 'https://your-app-name.up.railway.app/api/chat',
    context: 'wellness'
  });
</script>
```

---

## Cost Estimates

| Platform | Free Tier | Paid Plan | Notes |
|----------|-----------|-----------|-------|
| **Railway** | 500 hrs/mo | $5/mo+ | Best for prototypes |
| **Render** | 750 hrs/mo | $7/mo+ | Sleeps after inactivity |
| **Vercel** | 100GB bandwidth | $20/mo+ | For Next.js frontend |
| **AWS** | 1 year free | $10/mo+ | Most control |

**Recommendation:** Start with Railway (FREE) for testing, upgrade if needed.

---

## Support & Maintenance

### **Regular Tasks:**
- Monitor Groq API usage
- Update knowledge base as needed
- Check error logs weekly
- Update dependencies monthly

### **Backup:**
- Knowledge base: `manual_knowledge.json` (keep in Git)
- Environment variables: Document securely
- Images: Backup to cloud storage

---

## Next Steps

1. ✅ **Now:** Test locally thoroughly
2. 🧹 **Then:** Run cleanup script
3. 🚀 **Finally:** Deploy to Railway
4. 🔗 **Last:** Integrate widget into website

---

**Questions?**
- Railway: https://docs.railway.app
- Render: https://render.com/docs
- FastAPI: https://fastapi.tiangolo.com

**Ready to deploy!** 🎉
