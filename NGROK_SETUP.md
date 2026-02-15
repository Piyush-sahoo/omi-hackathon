# Ngrok Setup Guide for Omi Integration

## What is Ngrok?
Ngrok creates a secure tunnel from the internet to your local server, giving you a public URL that Omi can send webhooks to.

## Step 1: Install Ngrok

### Windows:
1. Download from: https://ngrok.com/download
2. Extract the zip file
3. Move `ngrok.exe` to a folder in your PATH (or just run from download folder)

### Or use Chocolatey:
```bash
choco install ngrok
```

## Step 2: Sign Up & Get Auth Token
1. Go to: https://dashboard.ngrok.com/signup
2. Sign up (free account is fine)
3. Copy your auth token from: https://dashboard.ngrok.com/get-started/your-authtoken
4. Run: `ngrok config add-authtoken YOUR_TOKEN`

## Step 3: Start Your Server
```bash
python main.py
```

Server will start on `http://localhost:8000`

## Step 4: Start Ngrok (in a new terminal)
```bash
ngrok http 8000
```

You'll see output like:
```
Forwarding  https://abc123.ngrok-free.app -> http://localhost:8000
```

**Copy that HTTPS URL!** (e.g., `https://abc123.ngrok-free.app`)

## Step 5: Configure Omi Webhook

### Option A: Via Omi App
1. Open Omi mobile app
2. Go to Settings → Integrations → Webhooks
3. Add webhook URL: `https://YOUR-NGROK-URL.ngrok-free.app/omi-webhook`
4. Save

### Option B: Via Omi Dashboard
1. Go to: https://omi.me/dashboard
2. Navigate to Integrations
3. Add webhook: `https://YOUR-NGROK-URL.ngrok-free.app/omi-webhook`

## Step 6: Test It!

1. **Speak into your Omi device**: "I'll send the proposal to John by tonight 8 PM"
2. **Watch your terminal** - you should see:
   ```
   📥 Webhook Received
   Memory ID: mem_xxx
   🔍 Fetching memory...
   📝 Extracting transcript...
   🤖 Extracting commitments...
   ✅ Commitments: 1
   📧 Creating Gmail drafts...
   💾 Storing in Supabase...
   ```

3. **Check Gmail** - draft should be created
4. **Check Supabase** - commitment should be stored

## Troubleshooting

### Ngrok shows 502 Bad Gateway
- Make sure your server is running on port 8000
- Check: `http://localhost:8000/health` works

### Omi not sending webhooks
- Verify webhook URL is correct (include `/omi-webhook`)
- Check Omi app webhook settings
- Make sure ngrok is running

### Server crashes on webhook
- Check logs in terminal
- Verify all environment variables are set
- Test with: `python test_full_pipeline.py`

## Production Deployment (Optional)

For hackathon demo, ngrok is perfect. For production:
- Deploy to Railway, Render, or Heroku
- Use their provided URLs instead of ngrok
- Set up proper domain

## Quick Commands Reference

```bash
# Terminal 1: Start server
python main.py

# Terminal 2: Start ngrok
ngrok http 8000

# Test webhook manually
curl -X POST https://YOUR-NGROK-URL.ngrok-free.app/omi-webhook \
  -H "Content-Type: application/json" \
  -d '{"memory_id": "test_123"}'

# Trigger nightly summary
curl -X POST https://YOUR-NGROK-URL.ngrok-free.app/trigger-summary
```

## Important Notes

1. **Ngrok URL changes** every time you restart it (free plan)
   - Update Omi webhook URL each time
   - Or upgrade to ngrok paid plan for static URL

2. **Keep both terminals open**:
   - Terminal 1: Your FastAPI server
   - Terminal 2: Ngrok tunnel

3. **For demo**: Start both before presenting!
