# 🚀 DEPLOYMENT CHECKLIST - RAG Pipeline to Vercel

Complete these steps in order. Each takes 2-5 minutes.

---

## STEP 1: Create GitHub Repository (2 min)

### Option A: Using GitHub Web UI (Easiest)

1. Go to https://github.com/new
2. Name: `rag-pipeline`
3. Description: `RAG Pipeline with Gemini LLM and PostgreSQL`
4. **Public** or **Private** (your choice)
5. Click **Create Repository**
6. You'll see instructions. Copy the "...or push an existing repository" section

### Option B: Using GitHub CLI

```bash
# Install gh if needed
# https://cli.github.com/

gh repo create rag-pipeline --public --source=. --remote=origin --push
```

---

## STEP 2: Push Code to GitHub (2 min)

After creating the repo, run these commands (replace `YOUR_GITHUB_USERNAME`):

```bash
cd /home/javan/rag

# Add GitHub remote
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/rag-pipeline.git

# Push to main branch
git branch -M main
git push -u origin main
```

**Verify**: Go to https://github.com/YOUR_GITHUB_USERNAME/rag-pipeline and see your files ✓

---

## STEP 3: Set Up PostgreSQL Database (3-5 min)

### RECOMMENDED: Railway.app (Easiest)

1. Go to https://railway.app
2. Click **Start Project**
3. Select **PostgreSQL**
4. Copy your connection details:
   - **Host**: `host` from connection string
   - **Port**: `5432` (default)
   - **Database**: `railway` or your DB name
   - **User**: `postgres` or your username
   - **Password**: Generate a secure password

**Example connection string**:

```
postgresql://postgres:mypassword@db.railway.app:5432/railway
```

### ALTERNATIVE: Supabase (Also Easy)

1. Go to https://supabase.com
2. New Project
3. Copy connection details from Project Settings → Database

### ALTERNATIVE: AWS RDS (More Control)

1. Go to https://console.aws.amazon.com/rds/
2. Create database → PostgreSQL
3. Copy connection details

**Keep these values handy** – you'll need them in Step 5.

---

## STEP 4: Install Vercel CLI (1 min)

```bash
# Install Node.js if needed (https://nodejs.org)
# Then install Vercel CLI globally

npm install -g vercel
```

**Verify**:

```bash
vercel --version
```

---

## STEP 5: Deploy to Vercel (2 min)

```bash
cd /home/javan/rag

# Login to Vercel (opens browser)
vercel login

# Deploy to production
vercel --prod
```

When prompted:

- **Set up and deploy?** → `y`
- **Which scope?** → Select your personal account
- **Link existing project?** → `n` (new project)
- **Project name?** → `rag-pipeline` (or your choice)
- **Whom should i credit this project to?** → Select yourself
- **In which directory is your code?** → `.` (current)
- **Want to modify these settings?** → `n`

**Wait for deployment to finish.** You'll get a URL like:

```
✓ Production: https://rag-pipeline-abc123.vercel.app
```

**Save this URL** – you'll need it to test.

---

## STEP 6: Configure Environment Variables (2 min)

1. Go to **https://vercel.com/dashboard**
2. Click your **`rag-pipeline`** project
3. Go to **Settings** → **Environment Variables**
4. Add these variables (from your PostgreSQL setup in Step 3):

| Variable         | Value                  | Example               |
| ---------------- | ---------------------- | --------------------- |
| `DB_HOST`        | Your database host     | `db.railway.app`      |
| `DB_PORT`        | Your database port     | `5432`                |
| `DB_USER`        | Your database user     | `postgres`            |
| `DB_PASSWORD`    | Your database password | `mySecurePassword123` |
| `DB_NAME`        | Your database name     | `railway`             |
| `GEMINI_API_KEY` | Your Gemini API key    | `AIza...`             |
| `LOG_LEVEL`      | Logging level          | `INFO`                |

5. Click **Save** for each variable
6. Go to **Deployments** and click **Redeploy** on the latest deployment

**Wait 30-60 seconds** for redeployment to finish.

---

## STEP 7: Test Your Deployed API (1 min)

Replace `YOUR_URL` with your actual Vercel URL from Step 5.

### Test 1: Health Check

```bash
curl https://YOUR_URL/health
```

**Expected response**:

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "chat_enabled": true
}
```

### Test 2: Database Stats

```bash
curl https://YOUR_URL/stats
```

### Test 3: Retrieve Documents

```bash
curl -X POST https://YOUR_URL/retrieve \
  -H "Content-Type: application/json" \
  -d '{"query": "Computer Science students", "use_context": false}'
```

### Test 4: Query with LLM

```bash
curl -X POST https://YOUR_URL/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the most common majors?", "use_context": true}'
```

### Test 5: Interactive API Docs

Open in browser:

```
https://YOUR_URL/docs
```

---

## ✅ DEPLOYMENT COMPLETE!

Your RAG Pipeline is now live on Vercel! 🎉

### Key Points:

- ✓ API is publicly accessible
- ✓ Scales automatically with traffic
- ✓ Connected to cloud PostgreSQL
- ✓ Gemini LLM integration ready
- ✓ Interactive API docs at `/docs`

### Next Steps:

1. **Monitor**: Check Vercel dashboard → Deployments → Logs
2. **Auto-deploy**: Push changes to GitHub → Vercel auto-deploys
3. **Scale**: Vercel handles scaling automatically
4. **Monitor**: Use `vercel logs YOUR_URL` to watch live logs

---

## 🐛 TROUBLESHOOTING

### Problem: /health returns 503 "System not initialized"

**Cause**: Database not connected or not populated yet

**Solution**:

1. Verify `DB_HOST`, `DB_USER`, `DB_PASSWORD` in Vercel env vars
2. Check database is running and accessible from Vercel
3. Manually populate database:
   ```bash
   PYTHONPATH=/home/javan/rag python -c "
   from db_setup import DatabaseSetup
   db = DatabaseSetup()
   db.create_database()
   db.populate_database()
   print('Database populated')
   "
   ```

### Problem: "Connection refused" or "Database does not exist"

**Solution**:

- Ensure PostgreSQL firewall allows Vercel IPs
- Check database credentials in env vars
- Use Railway/Supabase (they handle firewall automatically)

### Problem: Long cold start (>10s)

**Solution**: This is normal for serverless. Vercel caches the deployment, so second requests are faster.

### Problem: "ModuleNotFoundError"

**Solution**: Check `requirements.txt` is committed and all dependencies listed

---

## 📚 REFERENCE

- Vercel Dashboard: https://vercel.com/dashboard
- Vercel Docs: https://vercel.com/docs
- Railway: https://railway.app
- Supabase: https://supabase.com
- Gemini API: https://ai.google.dev

---

## Questions?

- Check `VERCEL_DEPLOYMENT.md` for detailed docs
- Review your Vercel Deployments logs
- Check GitHub Actions (if you have CI/CD set up)

**You're ready! Let's deploy! 🚀**
