# UNIDEL Online Inventory System

A simple web-based inventory management system developed for the University of Delta (UNIDEL), Agbor, as a final year project. The system enables authorized staff to manage and track university inventory items efficiently.

## Built With
- Python 3 (Flask)
- SQLite (via Flask-SQLAlchemy)
- HTML, CSS, JavaScript
- Bootstrap 5
- Flask-Login

## Features
- Secure login and logout
- Add, edit, delete and search inventory items
- Record stock received and issued
- Low stock alerts
- Reports (full stock, low stock, issued history)
- Responsive design (works on mobile and desktop)

## Default Login
- **Username:** admin
- **Password:** admin123

> Change the default password after first login.

## How to Run Locally
1. Clone the repository
```bash
   git clone https://github.com/YOUR_USERNAME/unidel-inventory.git
   cd unidel-inventory
```
2. Install dependencies
```bash
   pip install -r requirements.txt
```
3. Run the app
```bash
   python app.py
```
4. Open your browser and go to `http://127.0.0.1:5000`

## Project Structure
<pre>
inventory_system/
├── app.py
├── database.py
├── requirements.txt
├── static/
│   ├── unidel.png
│   ├── css/style.css
│   └── js/main.js
└── templates/
├── base.html
├── login.html
├── dashboard.html
├── items.html
├── add_item.html
├── edit_item.html
├── stock_movement.html
└── reports.html
</pre>

## Author
Developed by Gwam Chukwuebuka Moses

## License
This project is for academic purposes only.