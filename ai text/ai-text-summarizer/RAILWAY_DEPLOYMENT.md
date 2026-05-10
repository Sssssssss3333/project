# Railway Deployment Guide for AI Text Summarizer

## Prerequisites
Before deploying to Railway, you'll need:

1. **GitHub Account** - https://github.com
2. **Railway Account** - https://railway.app (sign up with GitHub)
3. **API Key** - Gemini API key from Google Cloud or OpenAI API key

---

## Step 1: Get Your API Keys

### Option A: Google Gemini API (Recommended)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable the "Generative Language API"
4. Create an API key (Credentials → API Key)
5. Save your `GEMINI_API_KEY`

### Option B: OpenAI API
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Create an API key
3. Save your `OPENAI_API_KEY`

---

## Step 2: Initialize Git & Push to GitHub

Run these commands in your project directory:

```bash
# Initialize git
git init

# Create .gitignore and other files
# (Already done - just verify they exist)

# Stage all files
git add .

# Commit
git commit -m "Initial commit - ready for deployment"

# Add remote and push (replace with your repo URL)
git remote add origin https://github.com/YOUR_USERNAME/ai-text-summarizer.git
git branch -M main
git push -u origin main
```

---

## Step 3: Deploy to Railway

1. Go to [Railway.app](https://railway.app)
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"**
4. Authorize Railway to access your GitHub account
5. Select your `ai-text-summarizer` repository
6. Railway will automatically:
   - Detect Python
   - Install dependencies from `requirements.txt`
   - Use `Procfile` to start the app with Gunicorn

---

## Step 4: Configure Environment Variables

In Railway Dashboard:

1. Go to your project → **"Variables"** tab
2. Add these environment variables:

| Variable | Value |
|----------|-------|
| `GEMINI_API_KEY` | Your Gemini API key |
| `SECRET_KEY` | Any random string (e.g., `abc123xyz789`) |
| `FLASK_ENV` | `production` |

Or if using OpenAI:

| Variable | Value |
|----------|-------|
| `OPENAI_API_KEY` | Your OpenAI API key |
| `SECRET_KEY` | Any random string |
| `FLASK_ENV` | `production` |

3. Click **"Save"**
4. Railway will automatically redeploy with the new variables

---

## Step 5: Access Your Live App

Your app will be available at:
```
https://YOUR_PROJECT_NAME.railway.app
```

Railway automatically assigns a domain. You can find it in:
**Settings** → **Domains** → Copy the Railway-provided URL

---

## Step 6: Optional - Custom Domain

If you want a custom domain:

1. In Railway Dashboard → **Settings** → **Domains**
2. Click **"Add Domain"**
3. Enter your custom domain (requires DNS configuration)
4. Follow Railway's DNS setup instructions

---

## Troubleshooting

### App crashes after deployment?
- Check **Logs** in Railway Dashboard
- Look for error messages about missing API keys

### API key errors?
- Verify the exact variable names in Railway match your code:
  - `GEMINI_API_KEY` (not `GEMINI_KEY`)
  - `OPENAI_API_KEY` (not `OPENAI_KEY`)

### Database issues?
- Railway uses ephemeral storage (files deleted on restart)
- Consider upgrading to Railway's PostgreSQL for persistent data

### Slow first load?
- First request is always slow (container cold start)
- Subsequent requests are faster

---

## Monitoring & Updates

- **View Logs**: Railway Dashboard → Logs
- **Redeploy**: Push code to GitHub → Railway auto-deploys
- **Scale**: Railway Dashboard → Settings → Scale (if needed)

---

## Production Checklist

✅ `runtime.txt` specifies Python version  
✅ `Procfile` configured for Gunicorn  
✅ `requirements.txt` includes all dependencies  
✅ `.gitignore` configured (secrets won't be committed)  
✅ `.env.example` provided (for reference)  
✅ `app.py` handles `PORT` and `FLASK_ENV`  
✅ API keys set as environment variables (never hardcoded)  

---

## Next Steps

After successful deployment:

1. Test the app at the Railway URL
2. Sign up for an account
3. Try uploading a PDF or summarizing text
4. Monitor the Logs tab for any errors

Good luck! 🚀
