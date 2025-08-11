from flask import Flask, request, redirect, url_for, session
import datetime

app = Flask(__name__)
app.secret_key = 'مفتاح_سري_قوي'  # لازم تغيّره لأي نص عشوائي

# بيانات تسجيل الدخول (مثال)
users = {
    "admin": "1234",
    "employee": "pass"
}

# البيانات المخزنة (تشبه الإكسل)
data = [
    {"العميل": "أحمد", "الغرفة": "101", "الحالة": "محجوز", "آخر تعديل": "-"},
    {"العميل": "سارة", "الغرفة": "102", "الحالة": "فارغ", "آخر تعديل": "-"},
]

# صفحة تسجيل الدخول
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in users and users[username] == password:
            session['user'] = username
            return redirect(url_for('home'))
        else:
            return "❌ اسم المستخدم أو كلمة المرور غير صحيحة"
    return '''
    <h2>تسجيل الدخول</h2>
    <form method="post">
        اسم المستخدم: <input type="text" name="username"><br>
        كلمة المرور: <input type="password" name="password"><br>
        <button type="submit">دخول</button>
    </form>
    '''

# الصفحة الرئيسية
@app.route('/home', methods=['GET', 'POST'])
def home():
    if 'user' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        index = int(request.form['index'])
        data[index]["العميل"] = request.form['العميل']
        data[index]["الغرفة"] = request.form['الغرفة']
        data[index]["الحالة"] = request.form['الحالة']
        data[index]["آخر تعديل"] = f"{session['user']} - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    table_html = "<table border='1'><tr><th>العميل</th><th>الغرفة</th><th>الحالة</th><th>آخر تعديل</th><th>تعديل</th></tr>"
    for i, row in enumerate(data):
        table_html += f"""
        <tr>
            <form method='post'>
                <td><input name='العميل' value='{row["العميل"]}'></td>
                <td><input name='الغرفة' value='{row["الغرفة"]}'></td>
                <td><input name='الحالة' value='{row["الحالة"]}'></td>
                <td>{row["آخر تعديل"]}</td>
                <td>
                    <input type='hidden' name='index' value='{i}'>
                    <button type='submit'>حفظ</button>
                </td>
            </form>
        </tr>
        """
    table_html += "</table><br><a href='/logout'>تسجيل الخروج</a>"

    return f"<h2>مرحباً {session['user']}</h2>{table_html}"

# تسجيل الخروج
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
