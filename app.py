# AI Smart Campus - backend (only Python standard library, no pip install)
import hashlib, json, os, random, re, secrets, sqlite3
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "campus.db")
FILES = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
         "/script.js": ("script.js", "application/javascript")}
SESSIONS = {}  # token -> user_id
STAFF = ("faculty", "incharge")


def hash_pw(pw, salt=None):
    salt = salt or secrets.token_hex(8)
    h = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 50000).hex()
    return salt + "$" + h


def check_pw(pw, stored):
    return hash_pw(pw, stored.split("$")[0]) == stored


def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def setup():
    """First run: create campus.db from database.sql"""
    if os.path.exists(DB):
        return
    con = connect()
    with open(os.path.join(BASE, "database.sql"), encoding="utf-8") as f:
        con.executescript(f.read())
    for r in con.execute("SELECT user_id, password FROM accounts").fetchall():
        con.execute("UPDATE accounts SET password=? WHERE user_id=?",
                    (hash_pw(r["password"]), r["user_id"]))
    con.commit()
    con.close()


def rows(con, sql, args=()):
    return [dict(r) for r in con.execute(sql, args)]


def now():
    return datetime.now().strftime("%I:%M %p")


def get_data(con, me):
    """Each role gets only the data it is allowed to see"""
    role, uid = me["role"], me["user_id"]
    student = role == "student"
    where, args = ("WHERE s.id=?", (uid,)) if student else ("", ())
    d = {
        "students": rows(con, f"SELECT s.*, a.name, a.extra FROM students s JOIN accounts a ON a.user_id=s.id {where} ORDER BY s.rowid", args),
        "hostel": rows(con, "SELECT h.*, a.name AS student, s.present, s.place FROM hostel h JOIN students s ON s.id=h.student_id JOIN accounts a ON a.user_id=s.id " + ("WHERE h.student_id=?" if student else "") + " ORDER BY h.room", args),
        "alerts": rows(con, "SELECT al.*, a.name FROM alerts al JOIN accounts a ON a.user_id=al.student_id " + ("WHERE al.student_id=?" if student else "") + " ORDER BY al.id DESC", args),
        "backlogs": rows(con, "SELECT * FROM backlogs " + ("WHERE student_id=?" if student else ""), args),
        "exams": rows(con, "SELECT * FROM exams ORDER BY date"),
        "floors": rows(con, "SELECT * FROM floors"),
        "faculty": [], "rooms": [], "weekly": [], "energy": [], "accounts": [], "settings": {},
    }
    if role in STAFF:
        d["faculty"] = rows(con, "SELECT f.*, a.name FROM faculty f JOIN accounts a ON a.user_id=f.id ORDER BY f.id")
        d["rooms"] = rows(con, "SELECT * FROM rooms ORDER BY name")
        d["weekly"] = rows(con, "SELECT * FROM weekly")
        d["energy"] = rows(con, "SELECT * FROM energy")
        d["settings"] = {r["key"]: r["value"] for r in con.execute("SELECT * FROM settings")}
    if role == "incharge":
        d["accounts"] = rows(con, "SELECT user_id, role, name, extra FROM accounts ORDER BY role, user_id")
    return d


def mark(con, sid, present):
    con.execute("UPDATE students SET present=?, time=? WHERE id=?",
                (int(present), now() if present else "-", sid))


def action(con, me, b):
    """All button clicks come here. Returns a message."""
    a, role, uid = b.get("action"), me["role"], me["user_id"]
    def need(*roles):
        if role not in roles:
            raise PermissionError("Not allowed for your role")

    if a == "password":
        if not check_pw(b["old"], me["password"]):
            raise ValueError("Current password is wrong")
        if len(b["new"]) < 4:
            raise ValueError("New password must be at least 4 characters")
        con.execute("UPDATE accounts SET password=? WHERE user_id=?", (hash_pw(b["new"]), uid))
        return "Password updated"
    if a == "mark_me":
        need("student")
        mark(con, uid, True)
    elif a == "toggle":
        need(*STAFF)
        s = con.execute("SELECT present FROM students WHERE id=?", (b["id"],)).fetchone()
        mark(con, b["id"], not s["present"])
    elif a == "scan":
        need(*STAFF)
        left = rows(con, "SELECT s.id, a.name FROM students s JOIN accounts a ON a.user_id=s.id WHERE present=0")
        if not left:
            return "Everyone is already marked present"
        s = random.choice(left)
        mark(con, s["id"], True)
        return f"Attendance marked: {s['name']} ({s['id']}), match {random.uniform(90, 99):.1f}% (demo)"
    elif a == "reset_attendance":
        need(*STAFF)
        con.execute("UPDATE students SET present=0, time='-'")
    elif a == "room":
        need(*STAFF)
        col = "fan" if b["key"] == "fan" else "light"
        con.execute(f"UPDATE rooms SET {col}=1-{col} WHERE name=?", (b["name"],))
    elif a == "auto_off":
        need(*STAFF)
        n = con.execute("UPDATE rooms SET fan=0, light=0 WHERE people=0 AND (fan=1 OR light=1)").rowcount
        con.execute("UPDATE settings SET value=value+? WHERE key='auto_off_count'", (n,))
    elif a == "alert":
        need(*STAFF)
        s = con.execute("SELECT id, place FROM students WHERE present=1 ORDER BY RANDOM() LIMIT 1").fetchone()
        if not s:
            raise ValueError("No student is present")
        kind = random.choice(["Student using mobile phone in class", "Student eating in class",
                              "Sleeping in class", "Student outside class during lecture"])
        con.execute("INSERT INTO alerts(type,student_id,place,time) VALUES(?,?,?,?)",
                    (kind, s["id"], s["place"], now()))
    elif a in ("fan_off", "clean_request", "clean_done", "clean_flag"):
        h = con.execute("SELECT student_id FROM hostel WHERE room=?", (b["room"],)).fetchone()
        own = role == "student" and h and h["student_id"] == uid
        if not (role in ("warden", "incharge") or (own and a in ("fan_off", "clean_request"))):
            raise PermissionError("Not allowed for your role")
        if a == "fan_off":
            con.execute("UPDATE hostel SET fan=0 WHERE room=?", (b["room"],))
        elif a == "clean_done":
            con.execute("UPDATE hostel SET clean='Clean', cleaned=? WHERE room=?",
                        (datetime.now().strftime("%d-%m-%Y"), b["room"]))
        else:
            con.execute("UPDATE hostel SET clean=? WHERE room=?",
                        ("Requested" if a == "clean_request" else "Pending", b["room"]))
    elif a == "add_account":
        need("incharge")
        new_id, name, pw = b["id"].strip().upper(), re.sub(r"[<>&\"'`]", "", b["name"]).strip(), b["password"]
        if b["role"] not in ("student", "faculty", "warden", "incharge"):
            raise ValueError("Invalid role")
        if not re.fullmatch(r"[A-Z0-9_-]{3,15}", new_id):
            raise ValueError("ID must be 3-15 letters/numbers (no spaces)")
        if not name or len(pw) < 4:
            raise ValueError("Enter the name and a password of at least 4 characters")
        if con.execute("SELECT 1 FROM accounts WHERE user_id=?", (new_id,)).fetchone():
            raise ValueError("This ID already exists")
        con.execute("INSERT INTO accounts VALUES(?,?,?,?,1)", (new_id, b["role"], name, hash_pw(pw)))
        if b["role"] in ("student", "faculty"):
            con.execute(f"INSERT INTO {'students' if b['role'] == 'student' else 'faculty'}(id) VALUES(?)", (new_id,))
        return "Account added: " + new_id
    elif a == "reset_password":
        need("incharge")
        if len(b["password"]) < 4:
            raise ValueError("Password too short")
        con.execute("UPDATE accounts SET password=? WHERE user_id=?", (hash_pw(b["password"]), b["id"]))
        return "Password updated for " + b["id"]
    elif a == "remove_account":
        need("incharge")
        con.execute("DELETE FROM accounts WHERE user_id=? AND extra=1", (b["id"],))
        return "Removed " + b["id"]
    else:
        raise ValueError("Unknown action")
    return ""


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path not in FILES:  # campus.db and app.py are never served
            return self.send(404, {"error": "Not found"})
        name, ctype = FILES[self.path]
        with open(os.path.join(BASE, name), "rb") as f:
            self.send(200, f.read(), ctype)

    def do_POST(self):
        con = connect()
        try:
            b = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or "{}")
            if self.path == "/api/login":
                u = con.execute("SELECT * FROM accounts WHERE user_id=? AND role=?",
                                (b["user"].strip().upper(), b["role"])).fetchone()
                face = b.get("face") and b["role"] == "student"  # demo face login
                if not u or not (face or check_pw(b["password"], u["password"])):
                    return self.send(401, {"error": "Wrong ID or password"})
                if face:
                    mark(con, u["user_id"], True)
                    con.commit()
                token = secrets.token_hex(16)
                SESSIONS[token] = u["user_id"]
                return self.send(200, {"token": token, "me": {"user": u["user_id"], "name": u["name"], "role": u["role"]}})

            token = self.headers.get("X-Token", "")
            me = con.execute("SELECT * FROM accounts WHERE user_id=?", (SESSIONS.get(token),)).fetchone()
            if not me:
                return self.send(401, {"error": "Please login again"})
            if self.path == "/api/logout":
                SESSIONS.pop(token, None)
                return self.send(200, {})
            message = ""
            if self.path == "/api/action":
                message = action(con, me, b)
                con.commit()
            self.send(200, {"message": message, "data": get_data(con, me)})
        except PermissionError as e:
            self.send(403, {"error": str(e)})
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            self.send(400, {"error": str(e)})
        finally:
            con.close()


if __name__ == "__main__":
    setup()
    print("Smart Campus running: http://localhost:8000   (stop: Ctrl+C)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
