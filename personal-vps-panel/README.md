# Personal VPS Control Panel

A lightweight, self-hosted web-based control panel specifically designed for Android phones running Termux + Debian (proot), but it works on any Linux environment.

## Features
- **Resource Efficient**: Uses Next.js statically exported and served by FastAPI to minimize RAM usage.
- **Process Supervisor**: Manages, monitors, and auto-restarts your services (Minecraft, Discord bots, Node, Python apps).
- **Web Terminal**: Built-in interactive console for each server.
- **File Manager**: Web-based file management within a safe isolated directory.
- **System Monitoring**: Live CPU, RAM, Storage, and Network statistics.
- **Secure**: Argon2 password hashing, JWT authentication, and path-traversal prevention.

## Requirements
- Python 3.9+
- Node.js (Only required for building the frontend, not for running)
- SQLite3

## Installation (Termux / Debian proot)
If you are on an Android phone running Termux with Debian (proot):

1. Clone this repository to your Termux Debian environment:
   ```bash
   git clone https://github.com/yourusername/personal-vps-panel.git
   cd personal-vps-panel
   ```

2. Run the installation script (this will install Python dependencies and prepare the environment):
   ```bash
   bash scripts/install.sh
   ```

*(Note: The frontend is pre-built, or you can build it yourself using `cd frontend && npm install && npm run build` if Node.js is installed).*

## Running the Panel

To start the panel in the background, run:
```bash
bash scripts/start-vps.sh
```

To stop the panel:
```bash
bash scripts/stop-vps.sh
```

To restart:
```bash
bash scripts/restart-vps.sh
```

## First Login
Open your laptop browser and navigate to:
`http://<YOUR_ANDROID_IP>:8000`

- **Default Username:** `admin`
- **Default Password:** `admin123`
*(Change this in the `.env` file or directly in the database for production).*

## Adding a Service (Example: Minecraft)
1. Go to **Servers** -> **Create Server**
2. Name: `Minecraft Server`
3. Type: `java`
4. Working Directory: `/home/user/minecraft`
5. Start Command: `java -Xms1G -Xmx3G -jar server.jar nogui`
6. Click **Create** and then **Start**. You can view logs in the **Console** tab.

## Security Warning
This panel provides full execution capabilities in the defined directories. **Do NOT** expose this panel directly to the public internet by binding to `0.0.0.0` unless you have strong firewall rules or use a VPN (like Tailscale) to access it remotely.
