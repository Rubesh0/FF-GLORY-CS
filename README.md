# FF GLORY CS — Website + Bot Panel

A single Python server serves the redesigned mobile-friendly website and the existing CS tracking tools together.

## Features
- Branded responsive FF GLORY CS website
- Admin login
- Dashboard and activity log
- Local guest-like demo profile generator (not real Free Fire accounts)
- Manual CS glory tracker
- Guild name/tag management
- JSON database persistence

This does not authenticate to Free Fire, create real game accounts, automate matches, or change game-server rank/glory. It is a local admin dashboard and record keeper.

## Termux: replace the existing app without deleting your database

1. Stop the old server with `CTRL+C` in its Termux session.
2. Download and extract this ZIP.
3. Copy the new `app.py` into your existing `FF_GLORY_CS_BOT` folder, replacing only `app.py`. Keep your existing `data/` folder so your saved records remain.
4. Start it:

```bash
cd /storage/emulated/0/Download/FF_GLORY_CS_BOT
python app.py
```

The new server uses port **8081** to avoid the 8080 conflict.
Open `http://127.0.0.1:8081/login`.

First login password for a fresh database: `change-me-now`. If you keep your existing `data/database.json`, your existing admin password remains unchanged.

Do not expose this development server to the public internet.
