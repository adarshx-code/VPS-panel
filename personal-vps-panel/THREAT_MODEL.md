# THREAT MODEL

## Trust Boundaries
1. **Frontend (Browser):** Untrusted. Any input from the frontend can be manipulated.
2. **Backend API:** Semi-trusted (requires JWT token). Validates all inputs and enforces permissions.
3. **Database / File System:** Trusted (owned by the system).

## Threat Agents
- **External Attackers:** Attempting to brute-force the login, access unauthenticated endpoints, or exploit network vulnerabilities (e.g., exposing the panel on public IPs).
- **Compromised User Session:** If a user's session token is stolen (e.g., via XSS on another site or network sniffing without HTTPS).
- **Malicious Managed Application:** A server process (e.g., a Minecraft server) attempting to escalate privileges, read sensitive config files, or consume all device resources.

## Identified Threats & Mitigations

### 1. Authentication & Authorization Bypass
**Threat:** Attacker bypasses login or brute-forces credentials.
**Mitigation:** 
- Argon2 password hashing is used for secure storage.
- Rate limiting (`slowapi`) is applied to the `/login` endpoint (max 5 requests/minute).
- JWT tokens with short expiry (with recommended HTTPS for transit).

### 2. Path Traversal (File Manager)
**Threat:** Attacker requests `../../../../etc/passwd` to read sensitive host files.
**Mitigation:**
- Backend resolves all requested paths using `os.path.realpath(os.path.abspath())`.
- Backend verifies the resolved path strict starts with the configured `ALLOWED_ROOT_DIR`.
- Hardcoded blocks for `.env` and `vps.db` files.

### 3. Command Injection
**Threat:** Attacker uses a maliciously crafted server start command to execute arbitrary code outside the process manager.
**Mitigation:**
- The process manager strictly uses Python's `subprocess.Popen` with an arguments list (via `shlex.split()`).
- `shell=True` is never used.
- Environment variables like `LD_PRELOAD` are explicitly stripped before execution to prevent library hijacking.

### 4. Resource Exhaustion (DoS)
**Threat:** Attacker consumes all RAM/Disk space by uploading massive files, sending huge WebSocket messages, or creating infinite processes.
**Mitigation:**
- API rate limiting (100 requests/minute).
- File upload hard limits (100MB max per file).
- WebSocket message size limits (4KB max) and connection lifetime limits (12h).
- The underlying OS (Android/Linux) handles process memory management, but the UI shows real-time stats to identify rogue services quickly.

### 5. Cross-Site Scripting (XSS) & CSRF
**Threat:** Attacker injects scripts into logs or file names, or performs state-changing actions via CSRF.
**Mitigation:**
- The React frontend inherently escapes HTML rendering.
- `secure` headers middleware enforces `Content-Security-Policy` and `X-Frame-Options`.
- JWT authentication via `Authorization` header inherently protects against standard cookie-based CSRF attacks.

### 6. Insecure Network Exposure
**Threat:** Exposing the management panel directly to the internet unencrypted.
**Mitigation:**
- Default `HOST` binding is `127.0.0.1`.
- Strong recommendations to use Tailscale or a VPN for remote access.
- Strict CORS configuration relying on `ALLOWED_ORIGINS` environment variables.
