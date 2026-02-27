# 🚀 Complete Guide: GitHub + Railway Deployment for Beginners

## 📋 **Table of Contents**
1. [Install Git](#1-install-git)
2. [Setup GitHub Repository](#2-setup-github-repository)
3. [Push to GitHub](#3-push-to-github)
4. [Deploy to Railway](#4-deploy-to-railway)
5. [Configure Environment Variables](#5-configure-environment-variables)
6. [Test Deployment](#6-test-deployment)

---

## 1️⃣ **Install Git**

### Option A: Use the PowerShell Script (Easiest)
1. **Right-click** on `install_git.ps1` in your project folder
2. **Select "Run with PowerShell"**
3. **Wait for installation to complete**
4. **Restart your terminal/IDE**

### Option B: Manual Installation
1. Go to https://git-scm.com/download/win
2. Download and run the installer
3. Use default settings
4. Restart your terminal

### Verify Installation
```bash
git --version
```
If you see a version number, Git is installed! ✅

---

## 2️⃣ **Setup GitHub Repository**

### Step 1: Create GitHub Account
1. Go to https://github.com
2. Click "Sign up" or "Sign in"
3. Complete registration/login

### Step 2: Create New Repository
1. Click **"+"** icon in top right → **"New repository"**
2. **Repository name**: `survey-platform`
3. **Description**: `AI-powered survey platform`
4. **Public** (recommended for beginners)
5. **❌ DO NOT** check "Add a README file" (you already have one)
6. Click **"Create repository"**

### Step 3: Copy Repository URL
GitHub will show you a URL like:
```
https://github.com/YOUR_USERNAME/survey-platform.git
```
Copy this URL! 📋

---

## 3️⃣ **Push to GitHub**

### Step 1: Initialize Git Repository
Open terminal in your project folder (`d:\Project`):

```bash
# Initialize git
git init

# Add all files
git add .

# Make first commit
git commit -m "Initial commit - AI survey platform"
```

### Step 2: Connect to GitHub
```bash
# Add your repository URL (replace with your actual URL)
git remote add origin https://github.com/YOUR_USERNAME/survey-platform.git

# Push to GitHub
git push -u origin main
```

### If Asked for Credentials
- **Username**: Your GitHub username
- **Password**: Use a **Personal Access Token**, not your password:
  1. Go to GitHub → Settings → Developer settings → Personal access tokens
  2. Generate new token with "repo" permissions
  3. Use this token as your password

### Success! 🎉
Your code is now on GitHub! Check your repository page.

---

## 4️⃣ **Deploy to Railway**

### Step 1: Create Railway Account
1. Go to https://railway.app
2. Click **"Sign up"**
3. **Sign up with GitHub** (easiest option)
4. Authorize Railway to access your GitHub

### Step 2: Deploy Backend
1. In Railway dashboard, click **"New Project"**
2. Click **"Deploy from GitHub repo"**
3. Select your `survey-platform` repository
4. **Click "Deploy Now"**

### Step 3: Configure Service Settings
Railway will auto-detect your project. You need to configure:

#### Backend Service Settings:
1. **Root Directory**: `Backend`
2. **Build Command**: `pip install -r requirements.txt`
3. **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`

#### Frontend Service Settings:
1. **Click "Add Service"** → "New Service"
2. **Select same repository**
3. **Root Directory**: `Frontend`
4. **Build Command**: `npm install && npm run build`
5. **Start Command**: `npm start`

---

## 5️⃣ **Configure Environment Variables**

### Step 1: Add Environment Variables
For each service in Railway, go to **"Variables"** tab and add:

#### Backend Variables:
```
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/surveydb
JWT_SECRET=your-super-secret-jwt-key-here
OPENAI_API_KEY=your-openai-api-key-here
GOOGLE_CLIENT_ID=your-google-oauth-client-id
GOOGLE_CLIENT_SECRET=your-google-oauth-secret
FRONTEND_URL=https://your-frontend-url.railway.app
```

#### Frontend Variables:
```
REACT_APP_API_URL=https://your-backend-url.railway.app
REACT_APP_GOOGLE_CLIENT_ID=your-google-oauth-client-id
```

### Step 2: Get MongoDB URL
1. Go to https://mongodb.com/atlas
2. Create free account
3. Create new cluster (free tier)
4. Create database user
5. Get connection string
6. Replace `username:password` with your actual credentials

### Step 3: Get Google OAuth Credentials
1. Go to https://console.cloud.google.com
2. Create new project
3. Enable Google+ API
4. Create OAuth 2.0 credentials
5. Add authorized redirect URI: `https://your-backend-url.railway.app/auth/google/callback`

---

## 6️⃣ **Test Deployment**

### Step 1: Get Your URLs
After deployment, Railway will provide:
- **Backend URL**: `https://your-backend-name.railway.app`
- **Frontend URL**: `https://your-frontend-name.railway.app`

### Step 2: Test Backend
1. Visit `https://your-backend-url.railway.app/docs`
2. You should see Swagger API documentation
3. Try the `/health` endpoint

### Step 3: Test Frontend
1. Visit `https://your-frontend-url.railway.app`
2. You should see your survey platform
3. Try registering a new user

### Step 4: Debug Common Issues

#### If Backend Fails:
- Check Railway logs (in dashboard)
- Verify environment variables
- Ensure MongoDB connection string is correct

#### If Frontend Fails:
- Check that `REACT_APP_API_URL` is correct
- Verify backend is running first
- Check browser console for errors

#### If CORS Issues:
Add this to your backend's CORS settings:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-url.railway.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 🎯 **Deployment Checklist**

### ✅ **Before Deployment**
- [ ] Git repository created and pushed
- [ ] Railway account connected to GitHub
- [ ] MongoDB cluster created
- [ ] Google OAuth credentials created
- [ ] All environment variables added

### ✅ **After Deployment**
- [ ] Backend API accessible at `/docs`
- [ ] Frontend loads correctly
- [ ] User registration works
- [ ] Google OAuth works
- [ ] Survey creation works

---

## 🚨 **Common Issues & Solutions**

### Issue: "Port already in use"
**Solution**: Railway uses `$PORT` variable. Don't hardcode port numbers.

### Issue: "Database connection failed"
**Solution**: 
1. Check MongoDB URL format
2. Verify IP whitelist in MongoDB Atlas
3. Ensure database user has correct permissions

### Issue: "CORS error"
**Solution**: Update CORS origins to include your Railway frontend URL.

### Issue: "Build failed"
**Solution**: 
1. Check Railway build logs
2. Ensure `requirements.txt` and `package.json` are correct
3. Verify all dependencies are compatible

---

## 📞 **Need Help?**

### Resources:
- **Railway Documentation**: https://docs.railway.app
- **GitHub Documentation**: https://docs.github.com
- **MongoDB Atlas**: https://docs.mongodb.com/atlas

### Troubleshooting Steps:
1. Check logs in Railway dashboard
2. Verify environment variables
3. Test locally with same environment variables
4. Check GitHub Actions (if configured)

---

## 🎉 **Congratulations!**

Your AI-powered survey platform is now live on Railway! 🚀

### What's Next:
1. **Customize domain** (Railway supports custom domains)
2. **Set up monitoring** (Railway has built-in monitoring)
3. **Add team members** (invite collaborators on GitHub)
4. **Set up CI/CD** (GitHub Actions for automated testing)

---

**🌟 Your platform is now accessible to users worldwide!**

### Quick Access Links:
- **GitHub**: https://github.com/YOUR_USERNAME/survey-platform
- **Backend**: https://your-backend-name.railway.app
- **Frontend**: https://your-frontend-name.railway.app

---

**Happy coding! 🎯**
