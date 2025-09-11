from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

# Data storage files
USERS_FILE = 'data/users.json'
PRODUCTS_FILE = 'data/products.json'
CATEGORIES_FILE = 'data/categories.json'
CART_FILE = 'data/cart.json'
UPLOAD_DIR = 'static/uploads'

def load_data(filename):
    """Load data from JSON file"""
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            return json.load(f)
    return {}

def save_data(filename, data):
    """Save data to JSON file"""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

@app.template_filter('toman')
def format_toman(value):
    """Format a numeric price as toman with thousands separator and no decimals."""
    try:
        integer_value = int(float(value))
    except Exception:
        integer_value = 0
    return format(integer_value, ',')

def init_data():
    """Initialize data files with sample data"""
    # Initialize users
    if not os.path.exists(USERS_FILE):
        users = {
            'admin': {
                'password': 'admin123',
                'is_superuser': True,
                'email': 'admin@store.com'
            }
        }
        save_data(USERS_FILE, users)
    
    # Initialize products
    if not os.path.exists(PRODUCTS_FILE):
        products = {
            '1': {
                'id': '1',
                'name': 'Gaming Chair Pro',
                'description': 'High-quality gaming chair with ergonomic design, adjustable height, and premium materials. Perfect for long gaming sessions.',
                'price': 299.99,
                'images': [],
                'stock': 10,
                'category_id': ''
            },
            '2': {
                'id': '2',
                'name': 'Racing Style Chair',
                'description': 'Racing-inspired gaming chair with lumbar support, headrest, and 360-degree swivel. Available in multiple colors.',
                'price': 199.99,
                'images': [],
                'stock': 15,
                'category_id': ''
            },
            '3': {
                'id': '3',
                'name': 'Luxury Gaming Throne',
                'description': 'Premium gaming chair with memory foam padding, built-in speakers, and RGB lighting. The ultimate gaming experience.',
                'price': 499.99,
                'images': [],
                'stock': 5,
                'category_id': ''
            }
        }
        save_data(PRODUCTS_FILE, products)
    # Initialize categories
    if not os.path.exists(CATEGORIES_FILE):
        categories = {
            '1': {'id': '1', 'name': 'مادربرد'},
            '2': {'id': '2', 'name': 'پردازنده (CPU)'},
            '3': {'id': '3', 'name': 'خنک کننده پردازنده'},
            '4': {'id': '4', 'name': 'رم'},
            '5': {'id': '5', 'name': 'کارت گرافیک'},
            '6': {'id': '6', 'name': 'هارد دیسک'},
            '7': {'id': '7', 'name': 'منبع تغذیه'}
        }
        save_data(CATEGORIES_FILE, categories)
    # Ensure upload directory exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)

def require_superuser():
    """Guard helper for superuser-only routes."""
    if 'username' not in session or not session.get('is_superuser'):
        flash('دسترسی غیرمجاز! ورود مدیر لازم است.', 'error')
        return False
    return True

def get_next_product_id(products_dict):
    """Return next numeric string id based on existing keys."""
    if not products_dict:
        return '1'
    try:
        max_id = max(int(pid) for pid in products_dict.keys())
        return str(max_id + 1)
    except Exception:
        # Fallback to timestamp-based id if keys aren't numeric
        return str(int(datetime.utcnow().timestamp()))

def get_next_category_id(categories_dict):
    if not categories_dict:
        return '1'
    try:
        max_id = max(int(cid) for cid in categories_dict.keys())
        return str(max_id + 1)
    except Exception:
        return str(int(datetime.utcnow().timestamp()))

@app.route('/')
def index():
    """Home page grouped by categories"""
    products = load_data(PRODUCTS_FILE)
    categories = load_data(CATEGORIES_FILE)
    # Group products by category id
    grouped = {cid: [] for cid in categories.keys()}
    unassigned = []
    for p in products.values():
        cid = p.get('category_id') or ''
        if cid and cid in grouped:
            grouped[cid].append(p)
        else:
            unassigned.append(p)
    return render_template('index.html', products=products, categories=categories, grouped=grouped, unassigned=unassigned)

@app.route('/product/<product_id>')
def product_detail(product_id):
    """Individual product page"""
    products = load_data(PRODUCTS_FILE)
    product = products.get(product_id)
    if not product:
        flash('محصول موردنظر پیدا نشد!', 'error')
        return redirect(url_for('index'))
    return render_template('product_detail.html', product=product)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        users = load_data(USERS_FILE)
        if username in users and users[username]['password'] == password:
            session['username'] = username
            session['is_superuser'] = users[username].get('is_superuser', False)
            flash('ورود با موفقیت انجام شد.', 'success')
            return redirect(url_for('index'))
        else:
            flash('نام کاربری یا رمز عبور نادرست است!', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registration page"""
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        email = request.form['email'].strip()
        
        # Validation
        if not username or not password or not email:
            flash('همه فیلدها الزامی هستند!', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('رمز عبور و تکرار آن مطابقت ندارند!', 'error')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('رمز عبور باید حداقل ۶ کاراکتر باشد!', 'error')
            return render_template('register.html')
        
        users = load_data(USERS_FILE)
        if username in users:
            flash('نام کاربری قبلاً استفاده شده است!', 'error')
            return render_template('register.html')
        
        # Create new user
        users[username] = {
            'password': password,
            'is_superuser': False,
            'email': email
        }
        save_data(USERS_FILE, users)
        
        flash('حساب کاربری با موفقیت ایجاد شد! اکنون وارد شوید.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('شما خارج شدید.', 'info')
    return redirect(url_for('index'))

@app.route('/cart')
def cart():
    """Shopping cart page"""
    if 'username' not in session:
        flash('برای مشاهده سبد خرید ابتدا وارد شوید!', 'error')
        return redirect(url_for('login'))
    
    cart_data = load_data(CART_FILE)
    user_cart = cart_data.get(session['username'], {})
    
    # Get product details for items in cart
    products = load_data(PRODUCTS_FILE)
    cart_items = []
    total = 0
    
    for product_id, quantity in user_cart.items():
        if product_id in products:
            product = products[product_id]
            # Prices are in Tomans as integers (no decimals)
            unit_price = int(float(product.get('price', 0)))
            item_total = unit_price * quantity
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total': int(item_total)
            })
            total += int(item_total)
    
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    """Add product to cart"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': 'ابتدا وارد حساب کاربری شوید!'})
    
    product_id = request.form['product_id']
    quantity = int(request.form['quantity'])
    
    cart_data = load_data(CART_FILE)
    user_cart = cart_data.get(session['username'], {})
    
    if product_id in user_cart:
        user_cart[product_id] += quantity
    else:
        user_cart[product_id] = quantity
    
    cart_data[session['username']] = user_cart
    save_data(CART_FILE, cart_data)
    
    return jsonify({'success': True, 'message': 'محصول به سبد خرید اضافه شد.'})

@app.route('/remove_from_cart', methods=['POST'])
def remove_from_cart():
    """Remove product from cart"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': 'ابتدا وارد حساب کاربری شوید!'})
    
    product_id = request.form['product_id']
    
    cart_data = load_data(CART_FILE)
    user_cart = cart_data.get(session['username'], {})
    
    if product_id in user_cart:
        del user_cart[product_id]
        cart_data[session['username']] = user_cart
        save_data(CART_FILE, cart_data)
        return jsonify({'success': True, 'message': 'محصول از سبد خرید حذف شد.'})
    
    return jsonify({'success': False, 'message': 'این محصول در سبد خرید نیست!'})

@app.route('/admin')
def admin():
    """Admin panel for superuser"""
    if 'username' not in session or not session.get('is_superuser'):
        flash('دسترسی غیرمجاز! ورود مدیر لازم است.', 'error')
        return redirect(url_for('index'))
    
    products = load_data(PRODUCTS_FILE)
    users = load_data(USERS_FILE)
    categories = load_data(CATEGORIES_FILE)
    return render_template('admin.html', products=products, users=users, categories=categories)

@app.route('/admin/products/new', methods=['POST'])
def admin_create_product():
    """Create a new product (superuser only)."""
    if not require_superuser():
        return redirect(url_for('index'))
    products = load_data(PRODUCTS_FILE)
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    price_raw = request.form.get('price', '0').strip()
    stock_raw = request.form.get('stock', '0').strip()
    image_files = request.files.getlist('images') if 'images' in request.files else []
    try:
        price = float(price_raw)
    except ValueError:
        price = 0.0
    try:
        stock = int(stock_raw)
    except ValueError:
        stock = 0
    category_id = request.form.get('category_id', '').strip()
    if not name:
        flash('نام محصول الزامی است.', 'error')
        return redirect(url_for('admin'))
    new_id = get_next_product_id(products)
    image_names = []
    for idx, image_file in enumerate(image_files[:8]):
        if image_file and image_file.filename:
            safe_name = f"{new_id}_{idx}_{image_file.filename}"
            save_path = os.path.join(UPLOAD_DIR, safe_name)
            image_file.save(save_path)
            image_names.append(safe_name)

    products[new_id] = {
        'id': new_id,
        'name': name,
        'description': description,
        'price': price,
        'images': image_names,
        'stock': stock,
        'category_id': category_id
    }
    save_data(PRODUCTS_FILE, products)
    flash('محصول با موفقیت اضافه شد.', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/products/<product_id>/edit', methods=['POST'])
def admin_edit_product(product_id):
    """Edit an existing product (superuser only)."""
    if not require_superuser():
        return redirect(url_for('index'))
    products = load_data(PRODUCTS_FILE)
    product = products.get(product_id)
    if not product:
        flash('محصول پیدا نشد.', 'error')
        return redirect(url_for('admin'))
    name = request.form.get('name', product['name']).strip()
    description = request.form.get('description', product['description']).strip()
    price_raw = request.form.get('price', str(product['price']))
    stock_raw = request.form.get('stock', str(product['stock']))
    image_files = request.files.getlist('images') if 'images' in request.files else []
    try:
        product['price'] = float(price_raw)
    except ValueError:
        pass
    try:
        product['stock'] = int(stock_raw)
    except ValueError:
        pass
    product['name'] = name
    product['description'] = description
    category_id = request.form.get('category_id', product.get('category_id', ''))
    product['category_id'] = category_id
    # append new images up to a maximum of 8
    existing = product.get('images', []) if isinstance(product.get('images'), list) else []
    for idx, image_file in enumerate(image_files):
        if len(existing) >= 8:
            break
        if image_file and image_file.filename:
            safe_name = f"{product_id}_{len(existing)}_{image_file.filename}"
            save_path = os.path.join(UPLOAD_DIR, safe_name)
            image_file.save(save_path)
            existing.append(safe_name)
    product['images'] = existing[:8]
    save_data(PRODUCTS_FILE, products)
    flash('محصول با موفقیت ویرایش شد.', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/products/<product_id>/delete', methods=['POST'])
def admin_delete_product(product_id):
    """Delete a product (superuser only)."""
    if not require_superuser():
        return redirect(url_for('index'))
    products = load_data(PRODUCTS_FILE)
    if product_id in products:
        del products[product_id]
        save_data(PRODUCTS_FILE, products)
        flash('محصول حذف شد.', 'info')
    else:
        flash('محصول پیدا نشد.', 'error')
    return redirect(url_for('admin'))

@app.route('/admin/categories/new', methods=['POST'])
def admin_create_category():
    if not require_superuser():
        return redirect(url_for('index'))
    categories = load_data(CATEGORIES_FILE)
    name = request.form.get('name', '').strip()
    if not name:
        flash('نام دسته‌بندی الزامی است.', 'error')
        return redirect(url_for('admin'))
    new_id = get_next_category_id(categories)
    categories[new_id] = {'id': new_id, 'name': name}
    save_data(CATEGORIES_FILE, categories)
    flash('دسته‌بندی اضافه شد.', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/categories/<category_id>/edit', methods=['POST'])
def admin_edit_category(category_id):
    if not require_superuser():
        return redirect(url_for('index'))
    categories = load_data(CATEGORIES_FILE)
    if category_id not in categories:
        flash('دسته‌بندی پیدا نشد.', 'error')
        return redirect(url_for('admin'))
    name = request.form.get('name', '').strip()
    if not name:
        flash('نام دسته‌بندی الزامی است.', 'error')
        return redirect(url_for('admin'))
    categories[category_id]['name'] = name
    save_data(CATEGORIES_FILE, categories)
    flash('دسته‌بندی ویرایش شد.', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/categories/<category_id>/delete', methods=['POST'])
def admin_delete_category(category_id):
    if not require_superuser():
        return redirect(url_for('index'))
    categories = load_data(CATEGORIES_FILE)
    products = load_data(PRODUCTS_FILE)
    if category_id in categories:
        del categories[category_id]
        # Unassign products from this category
        for p in products.values():
            if p.get('category_id') == category_id:
                p['category_id'] = ''
        save_data(CATEGORIES_FILE, categories)
        save_data(PRODUCTS_FILE, products)
        flash('دسته‌بندی حذف شد.', 'info')
    else:
        flash('دسته‌بندی پیدا نشد.', 'error')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    init_data()
    app.run(debug=True)

