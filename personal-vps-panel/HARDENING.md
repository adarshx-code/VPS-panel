# SECURITY AUDIT & HARDENING REPORT

## Summary
The Personal VPS Control Panel has undergone a comprehensive security hardening pass to ensure its suitability for production deployment on Android/Termux environments. 

## Vulnerabilities Fixed
1. **Unrestricted Rate Limits:**
   - *Risk:* High (Brute force attacks on `/login` and API DoS).
   - *Mitigation:* Integrated `slowapi`. Enforced 5 req/min on `/login` and 100 req/min globally.
2. **Path & Symlink Traversal:**
   - *Risk:* Critical (Arbitrary file read/write).
   - *Mitigation:* Replaced basic path joining with strict `os.path.realpath` resolution to neutralize symlink attacks and ensure all files reside within `ALLOWED_ROOT_DIR`.
3. **Unrestricted File Uploads:**
   - *Risk:* High (Disk exhaustion).
   - *Mitigation:* Enforced a hard 100MB limit on file uploads in `files.py`.
4. **Environment Variable Injection:**
   - *Risk:* High (Privilege escalation via `LD_PRELOAD`).
   - *Mitigation:* Explicitly stripped dangerous variables from the execution environment in `process_manager.py`.
5. **WebSocket Resource Exhaustion:**
   - *Risk:* Medium (Memory leaks, stuck connections).
   - *Mitigation:* Enforced message size limits (4KB) and max connection lifetimes (12 hours) in `websockets.py`.
6. **Insecure CORS & Missing Headers:**
   - *Risk:* Medium.
   - *Mitigation:* Integrated the `secure` package for CSP, HSTS, and strict `ALLOWED_ORIGINS` configuration.

## Remaining Risks & Recommendations
- **Denial of Service (Process Level):** While the panel itself is protected, a user can still configure a Minecraft server to consume all 8GB of RAM, triggering the Android OOM killer. *Mitigation:* Carefully configure `-Xmx` flags for Java apps.
- **No HTTPS by Default:** The FastAPI server runs over HTTP. *Mitigation:* Never expose port 8000 to the public internet. Use Tailscale/VPN for remote access.

## Exact Production Deployment Steps
1. **Prepare Environment:**
   ```bash
   cp .env.example .env
   # Edit .env and set a strong ADMIN_PASSWORD, change SECRET_KEY, and set ALLOWED_ORIGINS if needed.
   ```
2. **Install Security Dependencies:**
   ```bash
   bash scripts/install.sh
   # (This installs slowapi and secure)
   ```
3. **Run Hardened Version:**
   ```bash
   bash scripts/start-vps.sh
   ```

## Firewall / Network Recommendations
- **DO NOT** use your router's port forwarding to expose port 8000.
- **DO NOT** change `HOST=127.0.0.1` to `0.0.0.0` unless you know exactly what you are doing.
- **Recommended Access Method:** Install Tailscale on your Android device and on your laptop. Access the panel using the Android device's Tailscale IP (e.g., `http://100.x.y.z:8000`). Update `ALLOWED_ORIGINS` in `.env` to include this Tailscale IP.
