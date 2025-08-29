هذا الكود النهائي المتكامل لنظام ويب احترافي لإدارة المبيعات والأصناف

باستخدام Flask وSQLite، مع واجهة HTML/CSS/JS عصريه وألوان زاهية وأيقونات تسوق

from flask import Flask, render_template_string, request, redirect, url_for, session from flask_sqlalchemy import SQLAlchemy from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(name) app.secret_key = 'secret123' app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db' app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Item(db.Model): id = db.Column(db.Integer, primary_key=True) name = db.Column(db.String(100), nullable=False) price = db.Column(db.Float, nullable=False) icon = db.Column(db.String(100), nullable=True)

class Sale(db.Model): id = db.Column(db.Integer, primary_key=True) item_id = db.Column(db.Integer, db.ForeignKey('item.id')) quantity = db.Column(db.Integer, default=1)

with app.app_context(): db.create_all()

ADMIN_PASSWORD_HASH = generate_password_hash('1234')

TEMPLATE = '''

<!DOCTYPE html><html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>نظام إدارة المبيعات</title>
<link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
<style>
body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; background: #f0f4f8; }
header { background: #1e3a8a; color: #fff; padding: 1rem; text-align: center; box-shadow: 0 4px 8px rgba(0,0,0,0.1); }
main { max-width: 1000px; margin: 20px auto; padding: 1rem; }
.login, .dashboard { background: #fff; padding: 2rem; border-radius: 12px; box-shadow: 0 8px 20px rgba(0,0,0,0.1); }
h2 { color: #1e40af; }
input, button { width: 100%; margin: 10px 0; padding: 12px; border-radius: 8px; border: 1px solid #cbd5e1; font-size: 16px; }
button { background: #3b82f6; color: #fff; border: none; cursor: pointer; transition: 0.3s; }
button:hover { background: #2563eb; }
ul { list-style: none; padding: 0; }
li { padding: 12px; margin-bottom: 8px; background: #e0f2fe; border-radius: 8px; display: flex; justify-content: space-between; }
.total { font-weight: bold; font-size: 18px; margin-top: 15px; text-align: right; color: #1e40af; }
.card-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 16px; margin-top: 20px; }
.card { background: #3b82f6; color: #fff; padding: 20px; border-radius: 12px; text-align: center; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
.card h3 { margin: 0; font-size: 18px; }
.card p { margin: 8px 0 0; font-size: 16px; }
a { text-decoration: none; color: #fff; }
</style>
</head>
<body>
<header>
<h1>نظام إدارة المبيعات - لوحة المدير</h1>
</header>
<main>
{% if error %}<p style='color:red;'>{{ error }}</p>{% endif %}
{% if not session.logged_in %}
<div class="login">
<h2>تسجيل الدخول</h2>
<form method="POST">
<input type="password" name="password" placeholder="كلمة المرور">
<button type="submit">دخول</button>
</form>
</div>
{% else %}
<div class="dashboard">
<h2>لوحة التحكم</h2>
<div class="card-grid">
<div class="card"><h3>عدد الأصناف</h3><p>{{ items|length }}</p></div>
<div class="card"><h3>إجمالي المبيعات</h3><p>{{ total_sales }} $</p></div>
<div class="card"><h3>أعلى عملية بيع</h3><p>{% if top_sale_info %}{{ top_sale_info.name }} - {{ top_sale_info.price }} $ {% else %}-{% endif %}</p></div>
</div>
<h3>الأصناف</h3>
<a href="/add_item"><i class="fa fa-plus"></i> إضافة صنف</a>
<ul>
{% for item in items %}
<li>
<div><i class="fa {{ item.icon }}"></i> {{ item.name }}</div>
<div>{{ item.price }} $
<a href="/edit_item/{{ item.id }}"><i class="fa fa-edit"></i></a>
<a href="/delete_item/{{ item.id }}"><i class="fa fa-trash"></i></a>
<form action="/add_sale/{{ item.id }}" method="POST" style="display:inline;">
<input type="number" name="quantity" value="1" min="1" style="width:50px;">
<button type="submit">بيع</button>
</form>
</div>
</li>
{% endfor %}
</ul>
<a href="/logout" style="color:red;">تسجيل خروج</a>
</div>
{% endif %}
</main>
</body>
</html>
'''from flask import g

@app.before_request def before_request(): g.session = session

@app.route('/', methods=['GET', 'POST']) def login(): error = None if request.method == 'POST': password = request.form['password'] if check_password_hash(ADMIN_PASSWORD_HASH, password): session['logged_in'] = True return redirect(url_for('dashboard')) else: error = 'كلمة المرور غير صحيحة' return render_template_string(TEMPLATE, error=error, session=session)

@app.route('/dashboard') def dashboard(): if not session.get('logged_in'): return redirect(url_for('login')) items = Item.query.all() sales = Sale.query.all() total_sales = sum([s.quantity * Item.query.get(s.item_id).price for s in sales]) top_sale = None top_sale_info = None if sales: top_sale = max(sales, key=lambda s: s.quantity * Item.query.get(s.item_id).price) top_sale_info = Item.query.get(top_sale.item_id) return render_template_string(TEMPLATE, session=session, items=items, sales=sales, total_sales=total_sales, top_sale_info=top_sale_info)

@app.route('/add_item', methods=['GET','POST']) def add_item(): if not session.get('logged_in'): return redirect(url_for('login')) if request.method=='POST': name=request.form['name'] price=float(request.form['price']) icon=request.form['icon'] item=Item(name=name, price=price, icon=icon) db.session.add(item) db.session.commit() return redirect(url_for('dashboard')) form_html='''<div class="dashboard"><h2>إضافة صنف</h2><form method="POST">اسم: <input name="name"><br>السعر: <input type="number" name="price" step="0.01"><br>أيقونة FontAwesome: <input name="icon" placeholder="fa-shirt مثلاً"><br><button type="submit">إضافة</button></form><a href='/dashboard'>رجوع</a></div>''' return render_template_string(TEMPLATE.replace('{% if not session.logged_in %}','').replace('{% else %}','').replace('{% endif %}','')+form_html, session=session, items=[], sales=[], total_sales=0, top_sale_info=None)

@app.route('/edit_item/int:item_id', methods=['GET','POST']) def edit_item(item_id): if not session.get('logged_in'): return redirect(url_for('login')) item=Item.query.get_or_404(item_id) if request.method=='POST': item.name=request.form['name'] item.price=float(request.form['price']) item.icon=request.form['icon'] db.session.commit() return redirect(url_for('dashboard')) form_html=f'''<div class="dashboard"><h2>تعديل صنف</h2><form method="POST">اسم: <input name="name" value="{item.name}"><br>السعر: <input type="number" name="price" step="0.01" value="{item.price}"><br>أيقونة FontAwesome: <input name="icon" value="{item.icon}"><br><button type="submit">حفظ</button></form><a href='/dashboard'>رجوع</a></div>''' return render_template_string(TEMPLATE.replace('{% if not session.logged_in %}','').replace('{% else %}','').replace('{% endif %}','')+form_html, session=session, items=[], sales=[], total_sales=0, top_sale_info=None)

@app.route('/delete_item/int:item_id') def delete_item(item_id): if not session.get('logged_in'): return redirect(url_for('login')) item=Item.query.get_or_404(item_id) db.session.delete(item) db.session.commit() return redirect(url_for('dashboard'))

@app.route('/add_sale/int:item_id', methods=['POST']) def add_sale(item_id): if not session.get('logged_in'): return redirect(url_for('login')) quantity=int(request.form.get('quantity',1)) sale=Sale(item_id=item_id, quantity=quantity) db.session.add(sale) db.session.commit() return redirect(url_for('dashboard'))

@app.route('/logout') def logout(): session.clear() return redirect(url_for('login'))

if name=='main': app.run(debug=True)

