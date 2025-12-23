# Troubleshooting Test Script

## Common Issues

### 1. Authentication Failed

**Error:** `❌ FAIL: Authentication - Exception:`

**Possible Causes:**
- Backend is not running
- Backend is running on different port
- Database connection issues
- Network connectivity problems

**Solutions:**

1. **Check if backend is running:**
   ```bash
   # Check if backend is up
   curl http://localhost:8000/api/v1/health
   
   # Or check docker containers
   docker compose ps
   ```

2. **Start backend if not running:**
   ```bash
   docker compose up -d
   # Wait a few seconds for it to start
   sleep 5
   ```

3. **Check backend logs:**
   ```bash
   docker compose logs backend | tail -50
   ```

4. **Verify database is accessible:**
   ```bash
   docker compose ps postgres
   ```

5. **Try different base URL:**
   ```bash
   python3 scripts/test_backend_api.py http://127.0.0.1:8000
   ```

### 2. Connection Refused

**Error:** `Cannot reach backend at http://localhost:8000`

**Solutions:**
- Ensure backend is running: `docker compose up`
- Check if port 8000 is already in use: `lsof -i :8000`
- Try using `127.0.0.1` instead of `localhost`
- Check firewall settings

### 3. User Already Exists

**Error:** `User creation failed: Email is already registered`

**Solutions:**
- Use a different username in the test script
- Or manually delete the test user from database
- The script will try to login with existing user if creation fails

### 4. Database Connection Issues

**Error:** Database-related errors in backend logs

**Solutions:**
- Check database container: `docker compose ps postgres`
- Restart database: `docker compose restart postgres`
- Check database logs: `docker compose logs postgres`
- Verify environment variables in `.env` file

### 5. Import Errors

**Error:** `ModuleNotFoundError` or `ImportError`

**Solutions:**
- Install dependencies: `uv sync`
- Ensure you're using the correct Python environment
- Check if `httpx` is installed: `uv pip list | grep httpx`

## Manual Testing Steps

If automated tests fail, try manual testing:

1. **Test backend health:**
   ```bash
   curl http://localhost:8000/api/v1/health
   ```

2. **Create user manually:**
   ```bash
   curl -X POST http://localhost:8000/api/v1/user \
     -H "Content-Type: application/json" \
     -d '{
       "username": "testuser",
       "email": "testuser@test.com",
       "password": "testpass123",
       "name": "Test User"
     }'
   ```

3. **Login manually:**
   ```bash
   curl -X POST http://localhost:8000/api/v1/login \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=testuser&password=testpass123"
   ```

4. **Test with Swagger UI:**
   - Open http://localhost:8000/docs
   - Use the interactive API documentation

## Debug Mode

Run test script with more verbose output:

```bash
# Enable Python debug mode
PYTHONUNBUFFERED=1 python3 scripts/test_backend_api.py

# Or with uv
uv run python scripts/test_backend_api.py
```

## Check Backend Status

```bash
# Check all services
docker compose ps

# Check backend logs
docker compose logs backend --tail=100

# Check database logs
docker compose logs postgres --tail=50

# Restart services
docker compose restart
```

## Environment Setup

Ensure you have:
- Docker and Docker Compose installed
- Python 3.11+ installed
- `uv` package manager (or use `pip`)
- All dependencies installed: `uv sync`

## Still Having Issues?

1. Check backend logs for detailed error messages
2. Verify all environment variables are set correctly
3. Ensure database migrations are applied
4. Try restarting all services: `docker compose down && docker compose up -d`
