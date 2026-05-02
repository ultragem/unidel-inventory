from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from database import db, User, Item, StockMovement
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'unidel_inventory_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------- CREATE TABLES & DEFAULT ADMIN ----------
with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            password=generate_password_hash('admin123'),
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()

# ---------- AUTH ROUTES ----------
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid username or password', 'danger')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# ---------- DASHBOARD ----------
@app.route('/dashboard')
@login_required
def dashboard():
    total_items = Item.query.count()
    low_stock = Item.query.filter(Item.quantity <= Item.low_stock_threshold).count()
    total_issued = StockMovement.query.filter_by(movement_type='issued').count()
    total_received = StockMovement.query.filter_by(movement_type='received').count()
    recent_movements = StockMovement.query.order_by(StockMovement.date.desc()).limit(5).all()
    return render_template('dashboard.html',
        total_items=total_items,
        low_stock=low_stock,
        total_issued=total_issued,
        total_received=total_received,
        recent_movements=recent_movements
    )

# ---------- ITEMS ROUTES ----------
@app.route('/items')
@login_required
def items():
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    query = Item.query
    if search:
        query = query.filter(Item.name.ilike(f'%{search}%'))
    if category:
        query = query.filter(Item.category.ilike(f'%{category}%'))
    all_items = query.all()
    categories = db.session.query(Item.category).distinct().all()
    return render_template('items.html', items=all_items, categories=categories, search=search, category=category)

@app.route('/add_item', methods=['GET', 'POST'])
@login_required
def add_item():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        category = request.form.get('category')
        quantity = int(request.form.get('quantity', 0))
        location = request.form.get('location')
        threshold = int(request.form.get('low_stock_threshold', 5))
        new_item = Item(
            name=name,
            description=description,
            category=category,
            quantity=quantity,
            location=location,
            low_stock_threshold=threshold
        )
        db.session.add(new_item)
        db.session.commit()
        if quantity > 0:
            movement = StockMovement(
                item_id=new_item.id,
                movement_type='received',
                quantity=quantity,
                handled_by=current_user.username,
                notes='Initial stock entry'
            )
            db.session.add(movement)
            db.session.commit()
        flash('Item added successfully!', 'success')
        return redirect(url_for('items'))
    return render_template('add_item.html')

@app.route('/edit_item/<int:item_id>', methods=['GET', 'POST'])
@login_required
def edit_item(item_id):
    item = Item.query.get_or_404(item_id)
    if request.method == 'POST':
        item.name = request.form.get('name')
        item.description = request.form.get('description')
        item.category = request.form.get('category')
        item.location = request.form.get('location')
        item.low_stock_threshold = int(request.form.get('low_stock_threshold', 5))
        db.session.commit()
        flash('Item updated successfully!', 'success')
        return redirect(url_for('items'))
    return render_template('edit_item.html', item=item)

@app.route('/delete_item/<int:item_id>')
@login_required
def delete_item(item_id):
    item = Item.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    flash('Item deleted.', 'warning')
    return redirect(url_for('items'))

# ---------- STOCK MOVEMENT ----------
@app.route('/stock_movement', methods=['GET', 'POST'])
@login_required
def stock_movement():
    all_items = Item.query.all()
    if request.method == 'POST':
        item_id = int(request.form.get('item_id'))
        movement_type = request.form.get('movement_type')
        quantity = int(request.form.get('quantity'))
        notes = request.form.get('notes')
        item = Item.query.get_or_404(item_id)
        if movement_type == 'issued':
            if quantity > item.quantity:
                flash('Not enough stock to issue!', 'danger')
                return redirect(url_for('stock_movement'))
            item.quantity -= quantity
        elif movement_type == 'received':
            item.quantity += quantity
        movement = StockMovement(
            item_id=item_id,
            movement_type=movement_type,
            quantity=quantity,
            handled_by=current_user.username,
            notes=notes
        )
        db.session.add(movement)
        db.session.commit()
        flash(f'Stock {movement_type} recorded successfully!', 'success')
        return redirect(url_for('stock_movement'))
    movements = StockMovement.query.order_by(StockMovement.date.desc()).all()
    return render_template('stock_movement.html', items=all_items, movements=movements)

# ---------- REPORTS ----------
@app.route('/reports')
@login_required
def reports():
    all_items = Item.query.all()
    low_stock_items = Item.query.filter(Item.quantity <= Item.low_stock_threshold).all()
    issued_movements = StockMovement.query.filter_by(movement_type='issued').order_by(StockMovement.date.desc()).all()
    received_movements = StockMovement.query.filter_by(movement_type='received').order_by(StockMovement.date.desc()).all()
    return render_template('reports.html',
        all_items=all_items,
        low_stock_items=low_stock_items,
        issued_movements=issued_movements,
        received_movements=received_movements
    )

# ---------- USER MANAGEMENT (admin only) ----------
@app.route('/users')
@login_required
def users():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard'))
    all_users = User.query.all()
    return render_template('users.html', users=all_users)

@app.route('/add_user', methods=['GET', 'POST'])
@login_required
def add_user():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role', 'staff')
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('add_user'))
        new_user = User(
            username=username,
            password=generate_password_hash(password),
            role=role
        )
        db.session.add(new_user)
        db.session.commit()
        flash('User added successfully!', 'success')
        return redirect(url_for('users'))
    return render_template('add_user.html')

@app.route('/delete_user/<int:user_id>')
@login_required
def delete_user(user_id):
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard'))
    user = User.query.get_or_404(user_id)
    if user.username == 'admin':
        flash('Cannot delete default admin.', 'danger')
        return redirect(url_for('users'))
    db.session.delete(user)
    db.session.commit()
    flash('User deleted.', 'warning')
    return redirect(url_for('users'))

if __name__ == '__main__':
    app.run(debug=True)