from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3, datetime
from werkzeug.security import check_password_hash

DB = "hotel.db"
SECRET_KEY = "change_this_secret"  # غيّريه قبل النشر

app = Flask(__name__)
app.secret_key = SECRET_KEY

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

# صفحة تسجيل الدخول
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            session["username"] = user["username"]
            session["full_name"] = user["full_name"]
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="اسم المستخدم أو كلمة المرور غير صحيحة")
    return render_template("login.html")

# لوحة البيانات (شبه إكسل)
@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", user=session.get("username"))

# API: جلب كل السجلات
@app.route("/api/records", methods=["GET"])
def api_get_records():
    if "username" not in session:
        return jsonify({"error":"unauthorized"}), 401
    conn = get_db()
    rows = conn.execute("SELECT * FROM records ORDER BY id DESC").fetchall()
    conn.close()
    data = [dict(r) for r in rows]
    return jsonify(data)

# API: إنشاء سجل
@app.route("/api/records", methods=["POST"])
def api_create_record():
    if "username" not in session:
        return jsonify({"error":"unauthorized"}), 401
    payload = request.json or {}
    col1 = payload.get("col1","")
    col2 = payload.get("col2","")
    col3 = payload.get("col3","")
    user = session["username"]
    now = datetime.datetime.utcnow().isoformat()
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO records (col1,col2,col3,created_by,created_at) VALUES (?,?,?,?,?)",
                (col1,col2,col3,user,now))
    record_id = cur.lastrowid
    # سجل التغيير
    cur.execute("INSERT INTO audit_log (record_id,action,changed_by,changed_at,old_values,new_values) VALUES (?,?,?,?,?,?)",
                (record_id,"create",user,now,"", f"{col1}|{col2}|{col3}"))
    conn.commit()
    conn.close()
    return jsonify({"status":"ok","id": record_id})

# API: تحديث سجل
@app.route("/api/records/<int:rid>", methods=["PUT"])
def api_update_record(rid):
    if "username" not in session:
        return jsonify({"error":"unauthorized"}), 401
    payload = request.json or {}
    col1 = payload.get("col1","")
    col2 = payload.get("col2","")
    col3 = payload.get("col3","")
    user = session["username"]
    now = datetime.datetime.utcnow().isoformat()
    conn = get_db()
    cur = conn.cursor()
    old = cur.execute("SELECT col1,col2,col3 FROM records WHERE id = ?", (rid,)).fetchone()
    if not old:
        conn.close()
        return jsonify({"error":"not_found"}), 404
    old_vals = f"{old[0]}|{old[1]}|{old[2]}"
    cur.execute("UPDATE records SET col1=?, col2=?, col3=? WHERE id = ?", (col1,col2,col3,rid))
    cur.execute("INSERT INTO audit_log (record_id,action,changed_by,changed_at,old_values,new_values) VALUES (?,?,?,?,?,?)",
                (rid,"update",user,now, old_vals, f"{col1}|{col2}|{col3}"))
    conn.commit()
    conn.close()
    return jsonify({"status":"ok"})

# API: حذف سجل
@app.route("/api/records/<int:rid>", methods=["DELETE"])
def api_delete_record(rid):
    if "username" not in session:
        return jsonify({"error":"unauthorized"}), 401
    user = session["username"]
    now = datetime.datetime.utcnow().isoformat()
    conn = get_db()
    cur = conn.cursor()
    old = cur.execute("SELECT col1,col2,col3 FROM records WHERE id = ?", (rid,)).fetchone()
    if not old:
        conn.close()
        return jsonify({"error":"not_found"}), 404
    old_vals = f"{old[0]}|{old[1]}|{old[2]}"
    cur.execute("DELETE FROM records WHERE id = ?", (rid,))
    cur.execute("INSERT INTO audit_log (record_id,action,changed_by,changed_at,old_values,new_values) VALUES (?,?,?,?,?,?)",
                (rid,"delete",user,now, old_vals, ""))
    conn.commit()
    conn.close()
    return jsonify({"status":"ok"})

# خروج
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
