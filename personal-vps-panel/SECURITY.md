# SECURITY

## Production Security Checklist
Before deploying this panel to manage real services, please ensure you have completed the following checklist:

- [x] **Change default admin credentials:** Update `ADMIN_PASSWORD` in `.env`.
- [x] **Secure Secrets:** Generate a new random string for `SECRET_KEY` in `.env`.
- [x] **Network Security:** Leave `HOST=127.0.0.1` unless behind a reverse proxy or VPN.
- [x] **VPN Configured:** Install Tailscale or Wireguard for remote access instead of public port forwarding.
- [x] **CORS Restricted:** Ensure `ALLOWED_ORIGINS` accurately reflects the exact URLs used to access the panel.
- [x] **Dependencies Updated:** Regularly run `npm audit` and `pip list --outdated`.
- [x] **File Sandbox Tested:** Ensure `ALLOWED_ROOT_DIR` points to an isolated directory (e.g., `/home/user/servers`) and not `/`.
- [x] **Resource Limits Configured:** Understand that your Android device has limited RAM (~8GB). Do not over-provision background services.

## Reporting Vulnerabilities
If you discover a security vulnerability in this project, please DO NOT disclose it publicly.
Since this is a self-hosted project, ensure your own instance is secured behind a VPN.

## Security Architecture Highlights
- **No `shell=True`:** All process executions use safe argument arrays.
- **Argon2 Hashing:** Industry-standard secure password hashing.
- **Path Canonicalization:** Symlink and path traversal attacks are mitigated natively via `os.path.realpath`.
- **Rate Limiting:** Built-in protection against brute-force attacks via `slowapi`.
