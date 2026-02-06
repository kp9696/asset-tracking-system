from flask import Flask, request, jsonify, render_template, redirect, url_for, session
import psycopg2
import requests
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = "asset-secret-key"

USERNAME = "admin"
PASSWORD = "Ciel@8734"

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def get_db():
    return psycopg2.connect(
        dbname="assetdb",
        user="assetuser",
        password="StrongPassword",
        host="localhost"
    )

def get_location(ip):
    try:
        r = requests.get(f"http://ip-api.com/json/{ip}", timeout=3).json()
        return f"{r.get('city','')}, {r.get('country','')}"
    except:
        return "Unknown"

# LOGIN
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == USERNAME and request.form["password"] == PASSWORD:
            session["user"] = USERNAME
            return redirect("/")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# DASHBOARD
@app.route("/")
@login_required
def dashboard():
    DB = get_db()
    cur = DB.cursor()

    cur.execute("SELECT * FROM assets ORDER BY last_seen DESC")
    assets = cur.fetchall()

    cur.execute("SELECT COUNT(DISTINCT hostname) FROM assets")
    total_devices = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM software")
    software_count = cur.fetchone()[0]

    cur.close()
    DB.close()

    return render_template(
        "dashboard.html",
        assets=assets,
        total_devices=total_devices,
        software_count=software_count,
        now=datetime.now()
    )

# DEVICE PAGE
@app.route("/device/<hostname>")
@login_required
def device_detail(hostname):
    DB = get_db()
    cur = DB.cursor()

    cur.execute("SELECT * FROM assets WHERE hostname=%s", (hostname,))
    device = cur.fetchone()

    cur.execute("SELECT name, version FROM software WHERE hostname=%s", (hostname,))
    software = cur.fetchall()

    cur.close()
    DB.close()

    return render_template("device.html", device=device, software=software)

# SOFTWARE DASHBOARD
@app.route("/software")
@login_required
def software_dashboard():
    DB = get_db()
    cur = DB.cursor()
    cur.execute("SELECT hostname, name, version FROM software ORDER BY hostname")
    rows = cur.fetchall()
    cur.close()
    DB.close()
    return render_template("software.html", software=rows)

# MAP
@app.route("/map")
@login_required
def mapview():
    DB = get_db()
    cur = DB.cursor()
    cur.execute("SELECT hostname, latitude, longitude, location FROM movements")
    rows = cur.fetchall()
    cur.close()
    DB.close()
    return render_template("map.html", devices=rows)

# ASSET API
@app.route("/asset", methods=["POST"])
def asset():
    data = request.json
    location = get_location(data["ip"])

    DB = get_db()
    cur = DB.cursor()

    cur.execute("""
        UPDATE assets SET
        username=%s,
        cpu=%s,
        ram=%s,
        disk=%s,
        os=%s,
        ip=%s,
        location=%s,
        last_seen=NOW()
        WHERE hostname=%s
    """, (
        data["username"],
        data["cpu"],
        data["ram"],
        data["disk"],
        data["os"],
        data["ip"],
        location,
        data["hostname"]
    ))

    if cur.rowcount == 0:
        cur.execute("""
        INSERT INTO assets
        (hostname, username, cpu, ram, disk, os, ip, location, last_seen)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,NOW())
        """, (
            data["hostname"],
            data["username"],
            data["cpu"],
            data["ram"],
            data["disk"],
            data["os"],
            data["ip"],
            location
        ))

    cur.execute("""
        INSERT INTO movements (hostname, ip, latitude, longitude, location)
        VALUES (%s,%s,%s,%s,%s)
    """, (
        data["hostname"],
        data["ip"],
        data.get("latitude"),
        data.get("longitude"),
        location
    ))

    DB.commit()
    cur.close()
    DB.close()

    return jsonify({"status":"ok"})

# SOFTWARE API
@app.route("/api/software", methods=["POST"])
def software():
    data = request.json
    DB = get_db()
    cur = DB.cursor()

    for appdata in data["software"]:
        cur.execute("""
        INSERT INTO software (hostname, name, version)
        VALUES (%s,%s,%s)
        """, (data["hostname"], appdata["name"], appdata["version"]))

    DB.commit()
    cur.close()
    DB.close()

    return jsonify({"status":"ok"})
