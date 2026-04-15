# 🚀 START HERE - Quick Setup Guide

## Follow These 5 Simple Steps

### Step 1: Open PowerShell in Project Directory

1. Open Windows PowerShell
2. Navigate to your project folder:
   ```powershell
   cd "C:\Users\VIMAL RAMESH\CLG RELATED\RootProject\Software Project"
   ```

### Step 2: Run the Quick Start Script

```powershell
.\start_project.ps1
```

Or if that doesn't work:
```powershell
powershell -ExecutionPolicy Bypass -File start_project.ps1
```

**This gives you a menu to:**
- Install dependencies
- Run migrations
- Create admin user
- Start server

### Step 3: OR Run Commands Manually

If the script doesn't work, run these commands one by one:

```powershell
# 1. Install packages
pip install -r requirements.txt

# 2. Run database migrations
python manage.py migrate

# 3. Create admin user (follow prompts)
python manage.py createsuperuser

# 4. Start the server
python manage.py runserver
```

### Step 4: Test It Works

1. **Open browser:** http://127.0.0.1:8000/admin/
2. **Login** with your admin credentials
3. **Success!** 🎉

### Step 5: Test the API (Optional)

Open another terminal and test the API:

```powershell
# Get JWT token (replace admin/password with your credentials)
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/auth/token/" -Method POST -ContentType "application/json" -Body '{"username":"admin","password":"YOUR_PASSWORD"}'

# You'll get a token, use it to test endpoints
```

## That's It! ✅

Your server is running at http://127.0.0.1:8000/

## Need Help?

### Quick Troubleshooting

**Problem:** Can't run PowerShell script
- **Solution:** Use manual commands (Step 3)

**Problem:** "Module not found" error
- **Solution:** Run `pip install -r requirements.txt` again

**Problem:** Database connection error
- **Solution:** 
  1. Check MySQL is running
  2. Verify database `smart_enrollment_db` exists
  3. Check username/password in `smart_enrollment/settings.py`

**Problem:** "Port 8000 already in use"
- **Solution:** Kill the process or use different port:
  ```powershell
  python manage.py runserver 8001
  ```

### More Help

- **Step-by-step guide:** See `QUICK_START.md`
- **API testing:** See `POSTMAN_API_EXAMPLES.md`
- **Complete docs:** See `PROJECT_SUMMARY.md`

## Next Steps After Server is Running

1. ✅ Add some student data via Django admin
2. ✅ Test API endpoints
3. ✅ (Optional) Train CatBoost ML model
4. ✅ Start frontend Angular app
5. ✅ Use `AI_PROMPT_FOR_CATBOOST_CHAT.md` for next enhancements

## Files to Reference

- **start_project.ps1** - Quick setup script
- **QUICK_START.md** - Detailed setup guide
- **POSTMAN_API_EXAMPLES.md** - API testing examples
- **AI_PROMPT_FOR_CATBOOST_CHAT.md** - Next AI enhancements

---

**Ready to start?** Run `.\start_project.ps1` or follow Step 3 above!

