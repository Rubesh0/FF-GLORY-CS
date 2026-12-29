#!/usr/bin/env python3
"""FF GLORY CS — local, authorized Clash Squad glory tracker."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from http.cookies import SimpleCookie
from pathlib import Path
import json, secrets, hashlib, hmac, time, threading, html

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DATA.mkdir(exist_ok=True)
DB = DATA / "database.json"
HOST, PORT = "0.0.0.0", 8081
LOCK = threading.Lock()
SESSIONS = {}

def load_db():
    if DB.exists():
        try:
            return json.loads(DB.read_text(encoding="utf-8"))
        except Exception:
            pass
    password = "change-me-now"
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 180000).hex()
    data = {"admin": {"salt": salt, "hash": digest},
            "guests": [], "players": [], "guild": {"name": "FF GLORY CS", "tag": "GLORY"},
            "logs": []}
    save_db(data)
    return data

def save_db(data):
    tmp = DB.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tmp.replace(DB)

db = load_db()

def log(message):
    with LOCK:
        db["logs"].insert(0, {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "message": message})
        db["logs"] = db["logs"][:100]
        save_db(db)

def esc(v): return html.escape(str(v), quote=True)

def page(body, title="FF GLORY CS"):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#090b16">
<title>{esc(title)} | FF GLORY</title>
<style>
:root{{--bg:#090b16;--panel:#13182a;--line:#29324d;--gold:#ffc247;--muted:#a6b0ca;--white:#f4f6ff}}
*{{box-sizing:border-box}}body{{margin:0;background:radial-gradient(circle at 80% 0%,#292044 0,transparent 32%),var(--bg);color:var(--white);font:15px Inter,Arial,sans-serif;min-height:100vh}}
.top{{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:17px max(5%,calc((100% - 1120px)/2));background:#0d1120eF;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5;backdrop-filter:blur(12px)}}
.brand{{display:flex;align-items:center;gap:11px;font-weight:900;letter-spacing:1px;color:var(--gold);font-size:19px}}.mark{{display:grid;place-items:center;width:38px;height:38px;border-radius:12px;background:linear-gradient(135deg,#ffcf62,#d97706);color:#171321;font-weight:1000}}
nav{{display:flex;gap:8px;flex-wrap:wrap}}nav a{{color:#d7def2;text-decoration:none;padding:9px 11px;border-radius:8px;font-size:13px}}nav a:hover{{background:#252d47;color:var(--gold)}}
main{{max-width:1120px;margin:30px auto;padding:0 18px 50px}}h1,h2,h3{{margin-top:0}}h2{{font-size:25px}}.eyebrow{{color:var(--gold);font-size:11px;letter-spacing:2px;font-weight:800;text-transform:uppercase}}
.hero{{padding:26px;border:1px solid #3b3150;border-radius:18px;background:linear-gradient(120deg,#1b1b34,#171629 60%,#31203a);margin-bottom:20px;position:relative;overflow:hidden}}
.hero:after{{content:"CS";position:absolute;right:24px;top:10px;font-size:90px;font-weight:1000;color:#ffffff08;pointer-events:none}}
.hero h2{{font-size:30px;margin:8px 0}}.hero p{{color:var(--muted);max-width:620px;line-height:1.55}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(205px,1fr));gap:14px}}.card{{background:linear-gradient(145deg,#171d32,#111629);border:1px solid var(--line);border-radius:15px;padding:18px;margin-bottom:15px;box-shadow:0 12px 28px #0002}}
.stat{{font-size:29px;font-weight:900;color:var(--gold);margin-top:9px}}.statlabel{{font-size:12px;color:var(--muted);letter-spacing:.5px;text-transform:uppercase}}
input,button{{padding:12px;border-radius:9px;border:1px solid #3a4665;font-size:15px}}input{{background:#0b1020;color:white;max-width:100%;width:100%;margin:6px 0 14px}}button,.btn{{background:linear-gradient(135deg,#ffd36b,#f59e0b);color:#171321;border:0;font-weight:900;cursor:pointer;text-decoration:none;display:inline-block;padding:12px 15px;border-radius:9px}}button:hover,.btn:hover{{filter:brightness(1.08)}}a{{color:var(--gold)}}table{{width:100%;border-collapse:collapse;overflow-wrap:anywhere}}td,th{{padding:11px;border-bottom:1px solid var(--line);text-align:left}}th{{color:var(--gold);font-size:12px;text-transform:uppercase}}small,.muted{{color:var(--muted)}}nav{{align-items:center}}.danger{{background:#b83245;color:white}}.notice{{padding:13px;background:#202a43;border:1px solid #344365;border-radius:10px;margin-bottom:15px;color:#dce5fa;line-height:1.5}}
form.inline{{display:inline}}.inline button{{padding:7px 10px}}label{{display:block;color:#cbd5e1;font-size:13px;font-weight:700}}.loginwrap{{max-width:440px;margin:55px auto}}.loginbrand{{text-align:center;margin-bottom:18px}}.loginbrand .mark{{margin:0 auto 12px;width:54px;height:54px;font-size:22px}}.foot{{text-align:center;color:#74809d;font-size:12px;padding:20px}}
@media(max-width:650px){{.top{{align-items:flex-start;flex-direction:column;padding:14px 18px}}nav{{gap:3px}}nav a{{padding:8px;font-size:12px}}main{{margin:20px auto}}.hero{{padding:20px}}.hero h2{{font-size:25px}}table{{font-size:12px}}td,th{{padding:8px}}}}
</style></head><body><header class="top"><div class="brand"><span class="mark">FG</span> FF GLORY <small> / CS PANEL</small></div>
<nav><a href="/">Dashboard</a><a href="/guests">Guest Profiles</a><a href="/players">CS Glory</a><a href="/guild">Guild</a><a href="/logs">Logs</a><a href="/logout">Logout</a></nav></header>
<main>{body}</main><div class="foot">FF GLORY CS • Local admin workspace • Authorized tracking only</div></body></html>"""

def redirect(path): return (303, {"Location": path}, b"")

class Handler(BaseHTTPRequestHandler):
    def send_page(self, body, status=200):
        raw = page(body).encode()
        self.send_response(status); self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(raw))); self.end_headers(); self.wfile.write(raw)

    def send_result(self, status, headers, body):
        self.send_response(status)
        for k,v in headers.items(): self.send_header(k,v)
        self.send_header("Content-Length",str(len(body))); self.end_headers()
        if body: self.wfile.write(body)

    def get_session(self):
        c = SimpleCookie(self.headers.get("Cookie",""))
        morsel = c.get("ffcs_session")
        return SESSIONS.get(morsel.value) if morsel else None

    def read_form(self):
        n = int(self.headers.get("Content-Length","0"))
        return {k:v[0] for k,v in parse_qs(self.rfile.read(n).decode(), keep_blank_values=True).items()}

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/login":
            return self.send_page("""<div class="loginwrap"><div class="loginbrand"><div class="mark">FG</div><div class="eyebrow">COMMAND CENTER</div><h2>Welcome back</h2><p class="muted">Sign in to your FF GLORY CS workspace.</p></div><div class="card">
<form method="post" action="/login"><label>ADMIN PASSWORD</label><input type="password" name="password" placeholder="Enter admin password" required autocomplete="current-password">
<button style="width:100%">ENTER DASHBOARD →</button></form><p class="muted">First login: change-me-now. Set a private password before sharing access.</p></div></div>""")
        if path == "/logout":
            sid = self.get_session()
            if sid: SESSIONS.pop(sid,None)
            self.send_result(303,{"Location":"/login","Set-Cookie":"ffcs_session=; Max-Age=0; HttpOnly; SameSite=Lax"},b""); return
        if not self.get_session(): return self.send_result(303,{"Location":"/login"},b"")
        if path == "/":
            with LOCK:
                guests, players = len(db["guests"]), len(db["players"])
                total = sum(int(p.get("glory",0)) for p in db["players"])
                guild = db["guild"]["name"]
                recent = db["logs"][:5]
            logs = "".join(f"<li>{esc(x['time'])} — {esc(x['message'])}</li>" for x in recent) or "<li>No activity yet.</li>"
            return self.send_page(f"""<section class="hero"><div class="eyebrow">FF GLORY • CLASH SQUAD</div><h2>Rank Glory Command Center</h2><p>Manage your guild workspace, local test profiles and manually recorded CS glory from one mobile-friendly panel.</p></section><div class="grid">
<div class="card">Guest test profiles<div class="stat">{guests}</div></div>
<div class="card">Tracked CS players<div class="stat">{players}</div></div>
<div class="card">Recorded glory total<div class="stat">{total}</div></div>
<div class="card">Guild<div class="stat" style="font-size:20px">{esc(guild)}</div></div></div>
<div class="card"><h3>Quick actions</h3><a class="btn" href="/guests">Generate local guest profile</a> <a class="btn" href="/players">Add CS player</a></div>
<div class="card"><h3>Recent activity</h3><ul>{logs}</ul></div>
<div class="notice">Safe mode: guest profiles are local test records. This panel does not create or log into real game accounts, connect to game servers, or modify ranks/glory.</div>""")
        if path == "/guests":
            rows = "".join(f"<tr><td>{esc(g['uid'])}</td><td>{esc(g['name'])}</td><td>{esc(g['created'])}</td></tr>" for g in db["guests"])
            return self.send_page(f"""<h2>Guest Profile Generator</h2><div class="card"><p>Creates local demo identities only — not Free Fire accounts.</p>
<form method="post" action="/guest"><label>Name prefix</label><input name="prefix" value="PRN" maxlength="10"><button>Generate test profile</button></form></div>
<div class="card"><h3>Saved profiles</h3><table><tr><th>Local ID</th><th>Name</th><th>Created</th></tr>{rows or '<tr><td colspan="3">No profiles yet.</td></tr>'}</table></div>""")
        if path == "/players":
            rows = "".join(f"<tr><td>{esc(p['uid'])}</td><td>{esc(p['name'])}</td><td>{esc(p['glory'])}</td><td>{esc(p.get('note',''))}</td><td><form class='inline' method='post' action='/delete-player'><input type='hidden' name='uid' value='{esc(p['uid'])}'><button class='danger'>Delete</button></form></td></tr>" for p in db["players"])
            return self.send_page(f"""<h2>CS Glory Tracker</h2><div class="notice">Enter values you are authorized to track. Glory is recorded manually; no game rank is changed.</div>
<div class="card"><form method="post" action="/player"><label>Player UID / reference</label><input name="uid" required maxlength="40">
<label>Player name</label><input name="name" required maxlength="40"><label>CS glory points</label><input type="number" name="glory" min="0" max="999999" value="0" required>
<label>Note</label><input name="note" maxlength="120"><button>Save player</button></form></div>
<div class="card"><table><tr><th>UID</th><th>Name</th><th>Glory</th><th>Note</th><th>Action</th></tr>{rows or '<tr><td colspan="5">No players added.</td></tr>'}</table></div>""")
        if path == "/guild":
            g = db["guild"]
            return self.send_page(f"""<h2>Guild Management</h2><div class="card"><form method="post" action="/guild">
<label>Guild name</label><input name="name" value="{esc(g['name'])}" required maxlength="40">
<label>Guild tag</label><input name="tag" value="{esc(g['tag'])}" required maxlength="12"><button>Update guild</button></form></div>""")
        if path == "/logs":
            rows = "".join(f"<tr><td>{esc(x['time'])}</td><td>{esc(x['message'])}</td></tr>" for x in db["logs"])
            return self.send_page(f"<h2>Activity Logs</h2><div class='card'><table><tr><th>Time</th><th>Event</th></tr>{rows or '<tr><td colspan=2>No logs.</td></tr>'}</table></div>")
        return self.send_page("<h2>404 — Not found</h2>",404)

    def do_POST(self):
        path = urlparse(self.path).path
        f = self.read_form()
        if path == "/login":
            with LOCK:
                a = db["admin"]
                test = hashlib.pbkdf2_hmac("sha256", f.get("password","").encode(), a["salt"].encode(), 180000).hex()
                ok = hmac.compare_digest(test,a["hash"])
            if ok:
                sid = secrets.token_urlsafe(32); SESSIONS[sid] = True
                self.send_result(303,{"Location":"/","Set-Cookie":f"ffcs_session={sid}; HttpOnly; SameSite=Lax; Path=/"},b""); return
            return self.send_page("<div class='card'>Wrong password. <a href='/login'>Try again</a></div>",401)
        if not self.get_session(): return self.send_result(303,{"Location":"/login"},b"")
        if path == "/guest":
            prefix = "".join(c for c in f.get("prefix","PRN").upper() if c.isalnum())[:10] or "PRN"
            g = {"uid":"LOCAL-"+secrets.token_hex(4).upper(),"name":prefix+"_"+secrets.token_hex(3).upper(),
                 "created":time.strftime("%Y-%m-%d %H:%M:%S")}
            with LOCK: db["guests"].append(g); save_db(db)
            log("Generated local guest test profile "+g["uid"])
            return redirect("/guests")
        if path == "/player":
            uid, name = f.get("uid","").strip(), f.get("name","").strip()
            try: glory = int(f.get("glory","0"))
            except ValueError: glory = -1
            if not uid or not name or not 0 <= glory <= 999999:
                return self.send_page("<div class='card'>Invalid player details. <a href='/players'>Back</a></div>",400)
            with LOCK:
                db["players"] = [p for p in db["players"] if p["uid"] != uid]
                db["players"].append({"uid":uid[:40],"name":name[:40],"glory":glory,"note":f.get("note","")[:120]})
                save_db(db)
            log("Saved CS glory record for "+uid[:40]); return redirect("/players")
        if path == "/delete-player":
            uid = f.get("uid","")
            with LOCK: db["players"] = [p for p in db["players"] if p["uid"] != uid]; save_db(db)
            log("Deleted CS tracking record "+uid[:40]); return redirect("/players")
        if path == "/guild":
            name, tag = f.get("name","").strip(), f.get("tag","").strip()
            if name and tag:
                with LOCK: db["guild"]={"name":name[:40],"tag":tag[:12]}; save_db(db)
                log("Updated guild details")
            return redirect("/guild")
        return redirect("/")

    def log_message(self, *_): pass

if __name__ == "__main__":
    print(f"FF GLORY CS website + bot panel running at http://127.0.0.1:{PORT}")
    print("Default first-login password: change-me-now")
    print("For LAN access use your device IP; do not expose this demo server publicly.")
    ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()
