# 🛒 D-Mart Store Management System

Professional Flask CRUD application for D-Mart retail store management.

## Features
- 📊 **Dashboard** — Live stats, recent sales, low stock alerts
- 📦 **Products** — Full CRUD with category, brand, SKU, stock tracking
- 👥 **Customers** — Gold/Silver/Regular membership management
- 🏷️ **Categories** — Product category organization
- 🛒 **Billing/POS** — Point-of-sale system with cart, discount, payment methods
- 🧾 **Sales History** — Complete sale records with printable receipts
- ⚠️ **Stock Alerts** — Low stock warnings

## Tech Stack
- Backend: Python Flask
- Database: SQLite (zero config)
- Frontend: Pure HTML/CSS with Google Fonts
- No additional frameworks needed

## Setup & Run

```bash
# 1. Install Flask
pip install flask

# 2. Run the app
python app.py

# 3. Open in browser
http://localhost:5000
```

## Project Structure
```
dmart_app/
├── app.py              # Main Flask application
├── requirements.txt    # Dependencies
├── dmart.db           # SQLite database (auto-created)
└── templates/
    ├── base.html       # Base layout
    ├── dashboard.html  # Main dashboard
    ├── products.html   # Products list
    ├── product_form.html # Add/Edit product
    ├── customers.html  # Customers list
    ├── customer_form.html # Add/Edit customer
    ├── categories.html # Category management
    ├── new_sale.html   # POS / Billing
    ├── sales.html      # Sales history
    └── sale_detail.html # Sale receipt
```

## Default Data
App comes with 8 sample categories, 10 sample products, and 4 sample customers pre-loaded.

---
Built with ❤️ for D-Mart Store Operations
