# E-commerce Store (Django)

Basic e-commerce site built with **Django**, using **HTML/CSS/JavaScript** on the frontend and **SQLite** as the database.

## Features

- Product listing page
- Product detail page
- Session-based shopping cart
- Checkout and order creation
- User registration and login (Django auth)
- Simple, modern responsive UI

## Requirements

- Python 3.11+ (recommended)

Install Python dependencies:

```bash
pip install -r requirements.txt
```

## Running the project

From the project root (`E-commerce Store`):

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser  # optional, for admin
python manage.py runserver
```

Then open `http://127.0.0.1:8000/` in your browser.

## Admin

- Go to `/admin/` to manage products and orders.

