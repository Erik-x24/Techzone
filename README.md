# Gaming Chair Store

A simple web application for a gaming chair store built with Python Flask.

## Features

- **Product Catalog**: Browse gaming chairs with descriptions and prices
- **Individual Product Pages**: Detailed view of each product
- **User Authentication**: Login/logout system
- **Shopping Cart**: Add/remove products from cart
- **Admin Panel**: Superuser access to manage products and users
- **File-based Storage**: Data stored in JSON files (no database required)

## Quick Start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python app.py
   ```

3. Open your browser and go to: `http://localhost:5000`

## Demo Account

- **Username**: admin
- **Password**: admin123
- **Role**: Superuser (access to admin panel)

## Project Structure

```
my_web_project/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── README.md          # This file
├── templates/         # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── product_detail.html
│   ├── login.html
│   ├── cart.html
│   └── admin.html
└── data/              # Data storage (created automatically)
    ├── users.json
    ├── products.json
    └── cart.json
```

## Features Overview

### For Regular Users:
- Browse all gaming chairs
- View detailed product information
- Add products to shopping cart
- Login/logout functionality

### For Superusers:
- All regular user features
- Access to admin panel
- View all products and users
- Manage store data

## Data Storage

The application uses JSON files for data storage:
- `data/users.json`: User accounts and authentication
- `data/products.json`: Product catalog
- `data/cart.json`: Shopping cart data

## Customization

You can easily customize:
- Product information in `app.py` (init_data function)
- Styling in `templates/base.html`
- Add new features by extending the Flask routes

## Requirements

- Python 3.6+
- Flask 2.3.3
- No additional dependencies required!
