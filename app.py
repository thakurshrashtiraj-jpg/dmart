from flask import Flask, render_template, request, redirect, url_for, jsonify, flash, session
import sqlite3
import hashlib
import os
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'dmart_super_secret_key_2024_admin'

DB_PATH = 'dmart.db'

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'admin_id' not in session:
            flash('⚠️ Pehle login karein!', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def superadmin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'admin_id' not in session:
            flash('⚠️ Pehle login karein!', 'danger')
            return redirect(url_for('login'))
        if session.get('admin_role') != 'superadmin':
            flash('❌ Sirf Super Admin access kar sakta hai!', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.executescript('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'admin',
            status TEXT DEFAULT 'active',
            last_login TEXT,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            sku TEXT UNIQUE,
            category_id INTEGER,
            price REAL NOT NULL,
            mrp REAL,
            stock INTEGER DEFAULT 0,
            unit TEXT DEFAULT 'piece',
            brand TEXT,
            description TEXT,
            status TEXT DEFAULT 'active',
            created_at TEXT DEFAULT (datetime('now','localtime')),
            updated_at TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE,
            email TEXT,
            address TEXT,
            membership TEXT DEFAULT 'regular',
            total_purchases REAL DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            admin_id INTEGER,
            total_amount REAL NOT NULL,
            discount REAL DEFAULT 0,
            payment_method TEXT DEFAULT 'cash',
            status TEXT DEFAULT 'completed',
            created_at TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (customer_id) REFERENCES customers(id),
            FOREIGN KEY (admin_id) REFERENCES admins(id)
        );
        CREATE TABLE IF NOT EXISTS sale_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_id INTEGER,
            product_id INTEGER,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (sale_id) REFERENCES sales(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
    ''')
    cur.execute("SELECT COUNT(*) FROM admins WHERE role='superadmin'")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO admins (name, email, password, role) VALUES (?,?,?,?)",
                   ('Super Admin', 'admin@dmart.com', hash_password('admin123'), 'superadmin'))
    cur.execute("SELECT COUNT(*) FROM categories")
    if cur.fetchone()[0] == 0:
        categories = [
            ('Groceries & Staples', 'Rice, dal, flour, sugar, oils'),
            ('Dairy & Bakery', 'Milk, cheese, bread, butter'),
            ('Beverages', 'Juices, soft drinks, water, tea, coffee'),
            ('Personal Care', 'Soap, shampoo, toothpaste'),
            ('Home & Kitchen', 'Utensils, cleaning products'),
            ('Snacks & Biscuits', 'Chips, cookies, namkeen'),
            ('Fruits & Vegetables', 'Fresh produce'),
            ('Electronics', 'Small appliances and gadgets'),
        ]
        cur.executemany("INSERT INTO categories (name, description) VALUES (?,?)", categories)
        products = [
            ('Tata Salt', 'SKU001', 1, 24.0, 28.0, 500, 'kg', 'Tata', 'Iodized salt', 'active'),
            ('Fortune Sunflower Oil 1L', 'SKU002', 1, 145.0, 160.0, 200, 'bottle', 'Fortune', 'Refined sunflower oil', 'active'),
            ('Amul Butter 500g', 'SKU003', 2, 270.0, 295.0, 150, 'pack', 'Amul', 'Salted butter', 'active'),
            ('Britannia Bread', 'SKU004', 2, 45.0, 50.0, 80, 'pack', 'Britannia', 'Sandwich bread', 'active'),
            ('Coca Cola 2L', 'SKU005', 3, 90.0, 95.0, 120, 'bottle', 'Coca Cola', 'Cold drink', 'active'),
            ('Dove Soap', 'SKU006', 4, 65.0, 75.0, 300, 'piece', 'Dove', 'Beauty bar', 'active'),
            ('Colgate Toothpaste', 'SKU007', 4, 85.0, 95.0, 250, 'tube', 'Colgate', 'Strong teeth', 'active'),
            ("Lay's Chips", 'SKU008', 6, 20.0, 20.0, 400, 'pack', "Lay's", 'Classic salted', 'active'),
            ('Tata Tea Premium', 'SKU009', 3, 240.0, 270.0, 100, 'pack', 'Tata', '500g tea', 'active'),
            ('Dettol Handwash', 'SKU010', 4, 95.0, 110.0, 180, 'bottle', 'Dettol', 'Original handwash', 'active'),
        ]
        cur.executemany('INSERT INTO products (name, sku, category_id, price, mrp, stock, unit, brand, description, status) VALUES (?,?,?,?,?,?,?,?,?,?)', products)
        customers = [
            ('Rahul Sharma', '9876543210', 'rahul@gmail.com', 'Andheri, Mumbai', 'gold', 15000),
            ('Priya Patel', '9123456789', 'priya@gmail.com', 'Bandra, Mumbai', 'silver', 8500),
            ('Amit Kumar', '9988776655', 'amit@gmail.com', 'Powai, Mumbai', 'regular', 2000),
            ('Sneha Joshi', '9456123789', 'sneha@gmail.com', 'Thane, Mumbai', 'regular', 500),
        ]
        cur.executemany('INSERT INTO customers (name, phone, email, address, membership, total_purchases) VALUES (?,?,?,?,?,?)', customers)
    conn.commit()
    conn.close()

# AUTH
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'admin_id' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email = request.form['email'].strip()
        password = hash_password(request.form['password'])
        conn = get_db()
        admin = conn.execute("SELECT * FROM admins WHERE email=? AND password=? AND status='active'", (email, password)).fetchone()
        if admin:
            session['admin_id'] = admin['id']
            session['admin_name'] = admin['name']
            session['admin_role'] = admin['role']
            session['admin_email'] = admin['email']
            conn.execute("UPDATE admins SET last_login=datetime('now','localtime') WHERE id=?", (admin['id'],))
            conn.commit()
            conn.close()
            flash(f'✅ Welcome back, {admin["name"]}!', 'success')
            return redirect(url_for('dashboard'))
        conn.close()
        flash('❌ Galat email ya password!', 'danger')
    return render_template('auth/login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'admin_id' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip()
        password = request.form['password']
        confirm = request.form['confirm_password']
        if len(password) < 6:
            flash('❌ Password kam se kam 6 characters ka hona chahiye!', 'danger')
            return render_template('auth/register.html')
        if password != confirm:
            flash('❌ Passwords match nahi karte!', 'danger')
            return render_template('auth/register.html')
        conn = get_db()
        existing = conn.execute("SELECT id FROM admins WHERE email=?", (email,)).fetchone()
        if existing:
            conn.close()
            flash('❌ Yeh email already registered hai!', 'danger')
            return render_template('auth/register.html')
        try:
            conn.execute("INSERT INTO admins (name, email, password, role) VALUES (?,?,?,?)",
                        (name, email, hash_password(password), 'admin'))
            conn.commit()
            conn.close()
            flash('✅ Registration successful! Ab login karein.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            conn.close()
            flash(f'❌ Error: {str(e)}', 'danger')
    return render_template('auth/register.html')

@app.route('/logout')
def logout():
    name = session.get('admin_name', '')
    session.clear()
    flash(f'👋 Aap logout ho gaye, {name}!', 'info')
    return redirect(url_for('login'))

# DASHBOARD
@app.route('/')
@login_required
def dashboard():
    conn = get_db()
    stats = {
        'total_products': conn.execute("SELECT COUNT(*) FROM products WHERE status='active'").fetchone()[0],
        'total_customers': conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0],
        'total_sales': conn.execute("SELECT COUNT(*) FROM sales WHERE status='completed'").fetchone()[0],
        'total_revenue': conn.execute("SELECT COALESCE(SUM(total_amount),0) FROM sales WHERE status='completed'").fetchone()[0],
        'low_stock': conn.execute("SELECT COUNT(*) FROM products WHERE stock < 20 AND status='active'").fetchone()[0],
        'categories': conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0],
        'total_admins': conn.execute("SELECT COUNT(*) FROM admins WHERE status='active'").fetchone()[0],
        'today_sales': conn.execute("SELECT COALESCE(SUM(total_amount),0) FROM sales WHERE date(created_at)=date('now','localtime') AND status='completed'").fetchone()[0],
    }
    recent_sales = conn.execute('''SELECT s.*, c.name as customer_name, a.name as admin_name
                                   FROM sales s LEFT JOIN customers c ON s.customer_id=c.id
                                   LEFT JOIN admins a ON s.admin_id=a.id
                                   WHERE s.status='completed' ORDER BY s.created_at DESC LIMIT 5''').fetchall()
    low_stock_items = conn.execute('''SELECT p.*, c.name as cat_name FROM products p
                                      LEFT JOIN categories c ON p.category_id=c.id
                                      WHERE p.stock < 20 AND p.status='active' ORDER BY p.stock ASC LIMIT 5''').fetchall()
    conn.close()
    return render_template('dashboard.html', stats=stats, recent_sales=recent_sales, low_stock_items=low_stock_items)

# PRODUCTS
@app.route('/products')
@login_required
def products():
    conn = get_db()
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    status = request.args.get('status', '')
    query = 'SELECT p.*, c.name as cat_name FROM products p LEFT JOIN categories c ON p.category_id=c.id WHERE 1=1'
    params = []
    if search:
        query += " AND (p.name LIKE ? OR p.sku LIKE ? OR p.brand LIKE ?)"
        params += [f'%{search}%', f'%{search}%', f'%{search}%']
    if category:
        query += " AND p.category_id=?"
        params.append(category)
    if status:
        query += " AND p.status=?"
        params.append(status)
    query += " ORDER BY p.created_at DESC"
    prods = conn.execute(query, params).fetchall()
    cats = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    conn.close()
    return render_template('products.html', products=prods, categories=cats, search=search, sel_category=category, sel_status=status)

@app.route('/products/add', methods=['GET', 'POST'])
@login_required
def add_product():
    conn = get_db()
    if request.method == 'POST':
        try:
            conn.execute('INSERT INTO products (name, sku, category_id, price, mrp, stock, unit, brand, description, status) VALUES (?,?,?,?,?,?,?,?,?,?)',
                        (request.form['name'], request.form['sku'], request.form['category_id'],
                         float(request.form['price']), float(request.form.get('mrp', 0) or 0),
                         int(request.form.get('stock', 0)), request.form['unit'],
                         request.form.get('brand', ''), request.form.get('description', ''),
                         request.form.get('status', 'active')))
            conn.commit()
            flash('✅ Product successfully added!', 'success')
            return redirect(url_for('products'))
        except Exception as e:
            flash(f'❌ Error: {str(e)}', 'danger')
    cats = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    conn.close()
    return render_template('product_form.html', categories=cats, product=None, title='Add Product')

@app.route('/products/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_product(id):
    conn = get_db()
    if request.method == 'POST':
        try:
            conn.execute("UPDATE products SET name=?, sku=?, category_id=?, price=?, mrp=?, stock=?, unit=?, brand=?, description=?, status=?, updated_at=datetime('now','localtime') WHERE id=?",
                        (request.form['name'], request.form['sku'], request.form['category_id'],
                         float(request.form['price']), float(request.form.get('mrp', 0) or 0),
                         int(request.form.get('stock', 0)), request.form['unit'],
                         request.form.get('brand', ''), request.form.get('description', ''),
                         request.form.get('status', 'active'), id))
            conn.commit()
            flash('✅ Product updated!', 'success')
            return redirect(url_for('products'))
        except Exception as e:
            flash(f'❌ Error: {str(e)}', 'danger')
    product = conn.execute("SELECT * FROM products WHERE id=?", (id,)).fetchone()
    cats = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    conn.close()
    return render_template('product_form.html', categories=cats, product=product, title='Edit Product')

@app.route('/products/delete/<int:id>')
@login_required
def delete_product(id):
    conn = get_db()
    conn.execute("UPDATE products SET status='inactive' WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash('🗑️ Product removed!', 'info')
    return redirect(url_for('products'))

# CUSTOMERS
@app.route('/customers')
@login_required
def customers():
    conn = get_db()
    search = request.args.get('search', '')
    membership = request.args.get('membership', '')
    query = "SELECT * FROM customers WHERE 1=1"
    params = []
    if search:
        query += " AND (name LIKE ? OR phone LIKE ? OR email LIKE ?)"
        params += [f'%{search}%', f'%{search}%', f'%{search}%']
    if membership:
        query += " AND membership=?"
        params.append(membership)
    query += " ORDER BY created_at DESC"
    custs = conn.execute(query, params).fetchall()
    conn.close()
    return render_template('customers.html', customers=custs, search=search, sel_membership=membership)

@app.route('/customers/add', methods=['GET', 'POST'])
@login_required
def add_customer():
    if request.method == 'POST':
        conn = get_db()
        try:
            conn.execute('INSERT INTO customers (name, phone, email, address, membership) VALUES (?,?,?,?,?)',
                        (request.form['name'], request.form['phone'], request.form.get('email', ''), request.form.get('address', ''), request.form.get('membership', 'regular')))
            conn.commit()
            conn.close()
            flash('✅ Customer added!', 'success')
            return redirect(url_for('customers'))
        except Exception as e:
            conn.close()
            flash(f'❌ Error: {str(e)}', 'danger')
    return render_template('customer_form.html', customer=None, title='Add Customer')

@app.route('/customers/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_customer(id):
    conn = get_db()
    if request.method == 'POST':
        try:
            conn.execute('UPDATE customers SET name=?, phone=?, email=?, address=?, membership=? WHERE id=?',
                        (request.form['name'], request.form['phone'], request.form.get('email', ''), request.form.get('address', ''), request.form.get('membership', 'regular'), id))
            conn.commit()
            flash('✅ Customer updated!', 'success')
            conn.close()
            return redirect(url_for('customers'))
        except Exception as e:
            flash(f'❌ Error: {str(e)}', 'danger')
    customer = conn.execute("SELECT * FROM customers WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template('customer_form.html', customer=customer, title='Edit Customer')

@app.route('/customers/delete/<int:id>')
@login_required
def delete_customer(id):
    conn = get_db()
    conn.execute("DELETE FROM customers WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash('🗑️ Customer deleted!', 'info')
    return redirect(url_for('customers'))

# CATEGORIES
@app.route('/categories')
@login_required
def categories():
    conn = get_db()
    cats = conn.execute('SELECT c.*, COUNT(p.id) as product_count FROM categories c LEFT JOIN products p ON c.id=p.category_id GROUP BY c.id ORDER BY c.name').fetchall()
    conn.close()
    return render_template('categories.html', categories=cats)

@app.route('/categories/add', methods=['POST'])
@login_required
def add_category():
    conn = get_db()
    try:
        conn.execute("INSERT INTO categories (name, description) VALUES (?,?)", (request.form['name'], request.form.get('description', '')))
        conn.commit()
        flash('✅ Category added!', 'success')
    except Exception as e:
        flash(f'❌ Error: {str(e)}', 'danger')
    conn.close()
    return redirect(url_for('categories'))

@app.route('/categories/edit/<int:id>', methods=['POST'])
@login_required
def edit_category(id):
    conn = get_db()
    conn.execute("UPDATE categories SET name=?, description=? WHERE id=?", (request.form['name'], request.form.get('description', ''), id))
    conn.commit()
    conn.close()
    flash('✅ Category updated!', 'success')
    return redirect(url_for('categories'))

@app.route('/categories/delete/<int:id>')
@login_required
def delete_category(id):
    conn = get_db()
    conn.execute("DELETE FROM categories WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash('🗑️ Category deleted!', 'info')
    return redirect(url_for('categories'))

# SALES
@app.route('/sales')
@login_required
def sales():
    conn = get_db()
    sales_list = conn.execute('''SELECT s.*, c.name as customer_name, a.name as admin_name
                                 FROM sales s LEFT JOIN customers c ON s.customer_id=c.id
                                 LEFT JOIN admins a ON s.admin_id=a.id
                                 ORDER BY s.created_at DESC''').fetchall()
    conn.close()
    return render_template('sales.html', sales=sales_list)

@app.route('/sales/new', methods=['GET', 'POST'])
@login_required
def new_sale():
    conn = get_db()
    if request.method == 'POST':
        try:
            data = request.get_json()
            customer_id = data.get('customer_id') or None
            items = data.get('items', [])
            payment = data.get('payment_method', 'cash')
            discount = float(data.get('discount', 0))
            total = sum(item['price'] * item['qty'] for item in items)
            final_total = total - discount
            cur = conn.execute('INSERT INTO sales (customer_id, admin_id, total_amount, discount, payment_method) VALUES (?,?,?,?,?)',
                              (customer_id, session['admin_id'], final_total, discount, payment))
            sale_id = cur.lastrowid
            for item in items:
                conn.execute('INSERT INTO sale_items (sale_id, product_id, quantity, price) VALUES (?,?,?,?)',
                           (sale_id, item['product_id'], item['qty'], item['price']))
                conn.execute("UPDATE products SET stock=stock-? WHERE id=?", (item['qty'], item['product_id']))
            if customer_id:
                conn.execute("UPDATE customers SET total_purchases=total_purchases+? WHERE id=?", (final_total, customer_id))
            conn.commit()
            conn.close()
            return jsonify({'success': True, 'sale_id': sale_id})
        except Exception as e:
            conn.close()
            return jsonify({'success': False, 'error': str(e)})
    prods = conn.execute("SELECT * FROM products WHERE status='active' AND stock>0 ORDER BY name").fetchall()
    custs = conn.execute("SELECT * FROM customers ORDER BY name").fetchall()
    conn.close()
    return render_template('new_sale.html', products=prods, customers=custs)

@app.route('/sales/<int:id>')
@login_required
def sale_detail(id):
    conn = get_db()
    sale = conn.execute('''SELECT s.*, c.name as customer_name, c.phone, a.name as admin_name
                           FROM sales s LEFT JOIN customers c ON s.customer_id=c.id
                           LEFT JOIN admins a ON s.admin_id=a.id WHERE s.id=?''', (id,)).fetchone()
    items = conn.execute('SELECT si.*, p.name as product_name, p.unit FROM sale_items si JOIN products p ON si.product_id=p.id WHERE si.sale_id=?', (id,)).fetchall()
    conn.close()
    return render_template('sale_detail.html', sale=sale, items=items)

@app.route('/sales/delete/<int:id>')
@login_required
def delete_sale(id):
    conn = get_db()
    items = conn.execute("SELECT * FROM sale_items WHERE sale_id=?", (id,)).fetchall()
    for item in items:
        conn.execute("UPDATE products SET stock=stock+? WHERE id=?", (item['quantity'], item['product_id']))
    sale = conn.execute("SELECT * FROM sales WHERE id=?", (id,)).fetchone()
    if sale and sale['customer_id']:
        conn.execute("UPDATE customers SET total_purchases=MAX(0, total_purchases-?) WHERE id=?", (sale['total_amount'], sale['customer_id']))
    conn.execute("DELETE FROM sale_items WHERE sale_id=?", (id,))
    conn.execute("DELETE FROM sales WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash(f'🗑️ Sale #{id} delete ho gaya! Stock restore ho gaya.', 'info')
    return redirect(url_for('sales'))

# ADMIN PANEL
@app.route('/admin/panel')
@superadmin_required
def admin_panel():
    conn = get_db()
    admins = conn.execute("SELECT * FROM admins ORDER BY created_at DESC").fetchall()
    stats = {
        'total': conn.execute("SELECT COUNT(*) FROM admins").fetchone()[0],
        'active': conn.execute("SELECT COUNT(*) FROM admins WHERE status='active'").fetchone()[0],
        'superadmin': conn.execute("SELECT COUNT(*) FROM admins WHERE role='superadmin'").fetchone()[0],
    }
    conn.close()
    return render_template('admin/panel.html', admins=admins, stats=stats)

@app.route('/admin/toggle/<int:id>')
@superadmin_required
def toggle_admin(id):
    if id == session['admin_id']:
        flash('❌ Aap apna account deactivate nahi kar sakte!', 'danger')
        return redirect(url_for('admin_panel'))
    conn = get_db()
    admin = conn.execute("SELECT status FROM admins WHERE id=?", (id,)).fetchone()
    new_status = 'inactive' if admin['status'] == 'active' else 'active'
    conn.execute("UPDATE admins SET status=? WHERE id=?", (new_status, id))
    conn.commit()
    conn.close()
    flash(f'✅ Admin {"activate" if new_status=="active" else "deactivate"} ho gaya!', 'success')
    return redirect(url_for('admin_panel'))

@app.route('/admin/delete/<int:id>')
@superadmin_required
def delete_admin(id):
    if id == session['admin_id']:
        flash('❌ Aap apna account delete nahi kar sakte!', 'danger')
        return redirect(url_for('admin_panel'))
    conn = get_db()
    conn.execute("DELETE FROM admins WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash('🗑️ Admin delete ho gaya!', 'info')
    return redirect(url_for('admin_panel'))

@app.route('/admin/change-role/<int:id>/<role>')
@superadmin_required
def change_role(id, role):
    if role not in ['admin', 'superadmin']:
        flash('❌ Invalid role!', 'danger')
        return redirect(url_for('admin_panel'))
    conn = get_db()
    conn.execute("UPDATE admins SET role=? WHERE id=?", (role, id))
    conn.commit()
    conn.close()
    flash('✅ Role update ho gaya!', 'success')
    return redirect(url_for('admin_panel'))

@app.route('/admin/profile', methods=['GET', 'POST'])
@login_required
def admin_profile():
    conn = get_db()
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'update_info':
            conn.execute("UPDATE admins SET name=?, email=? WHERE id=?", (request.form['name'], request.form['email'], session['admin_id']))
            conn.commit()
            session['admin_name'] = request.form['name']
            session['admin_email'] = request.form['email']
            flash('✅ Profile update ho gaya!', 'success')
        elif action == 'change_password':
            old_pwd = hash_password(request.form['old_password'])
            admin = conn.execute("SELECT * FROM admins WHERE id=? AND password=?", (session['admin_id'], old_pwd)).fetchone()
            if not admin:
                flash('❌ Purana password galat hai!', 'danger')
            elif request.form['new_password'] != request.form['confirm_password']:
                flash('❌ Naya password match nahi karta!', 'danger')
            elif len(request.form['new_password']) < 6:
                flash('❌ Password kam se kam 6 characters ka hona chahiye!', 'danger')
            else:
                conn.execute("UPDATE admins SET password=? WHERE id=?", (hash_password(request.form['new_password']), session['admin_id']))
                conn.commit()
                flash('✅ Password change ho gaya!', 'success')
        conn.close()
        return redirect(url_for('admin_profile'))
    admin = conn.execute("SELECT * FROM admins WHERE id=?", (session['admin_id'],)).fetchone()
    conn.close()
    return render_template('admin/profile.html', admin=admin)

@app.route('/api/products/search')
@login_required
def api_search_products():
    q = request.args.get('q', '')
    conn = get_db()
    prods = conn.execute('SELECT id, name, price, stock, unit, brand FROM products WHERE status="active" AND stock>0 AND (name LIKE ? OR sku LIKE ?) LIMIT 10', (f'%{q}%', f'%{q}%')).fetchall()
    conn.close()
    return jsonify([dict(p) for p in prods])

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
