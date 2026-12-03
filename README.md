# Sarab

A restaurant website built with Django 5.2. Customers can browse the menu, book a table, place pickup orders and manage their account. Staff get an admin panel and a small dashboard for daily numbers.

[![CI](https://github.com/HoseinFathi1/Sarab-Restaurant/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/HoseinFathi1/Sarab-Restaurant/actions/workflows/ci.yml)

## What it does

**For customers**

- Browse the menu, search dishes by name or description, filter by category, sort by price and paginate the results.
- Add dishes to a cart, change quantities, remove items and place a pickup order. Checkout asks for a login.
- See past orders with their items and the price paid at the time.
- Book a table between 9:00 AM and 10:00 PM, at least two hours in advance and up to 60 days ahead. Logged-in users can see and cancel their own bookings.
- Register, log in, edit the profile and reset a forgotten password by email.
- Send a message through the contact form.

**For staff**

- The admin panel covers categories, dishes, bookings, orders and contact messages. Lists have filters, search and inline editing.
- Bulk actions: confirm reservations, mark orders as in preparation, mark messages as read.
- A dashboard with revenue, average order value, best-selling dishes and today's reservations. It is only visible to users with the `orders.view_order` permission.

**For search engines**

- `robots.txt` and `sitemap.xml` are generated automatically from the current menu.

## Stack

- Python 3.12, Django 5.2
- SQLite by default, any database Django supports through `DATABASE_URL`
- Pillow for dish images
- django-environ for settings
- Bootstrap 5 on the front end
- GitHub Actions for CI

## Running it locally

You need Python 3.12 and Git.

```powershell
git clone https://github.com/HoseinFathi1/Sarab-Restaurant.git
cd <REPO>
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

On macOS or Linux, use `python3 -m venv .venv`, `source .venv/bin/activate` and `cp .env.example .env`.

Open `.env` and set `DJANGO_SECRET_KEY` to a long random string. For local development `DJANGO_DEBUG=True` is enough.

Then prepare the database and start the server:

```powershell
python manage.py migrate
python manage.py seed_menu
python manage.py createsuperuser
python manage.py runserver
```

- Site: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

`seed_menu` loads six categories and six sample dishes with images. It is safe to run more than once.

## Configuration

Settings are read from environment variables, or from a `.env` file in the project root.

| Variable | Default | Notes |
| --- | --- | --- |
| `DJANGO_DEBUG` | `False` | Set to `True` only on your own machine. |
| `DJANGO_SECRET_KEY` | none | Required when debug is off. |
| `DJANGO_ALLOWED_HOSTS` | empty | Comma-separated, for example `example.com,www.example.com`. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | empty | Needed for HTTPS deployments, for example `https://example.com`. |
| `DJANGO_SECURE_SSL_REDIRECT` | `False` | Redirects HTTP to HTTPS. |
| `DATABASE_URL` | `sqlite:///db.sqlite3` | Any URL that django-environ understands. |
| `DJANGO_EMAIL_BACKEND` | console | Use an SMTP backend in production. |
| `DJANGO_DEFAULT_FROM_EMAIL` | `Sarab <noreply@sarab.local>` | Sender address for password reset emails. |

With debug off, session and CSRF cookies are sent only over HTTPS.

## Tests

```bash
python manage.py test
python manage.py makemigrations --check --dry-run
```

The first command runs the test suite for every app. The second confirms that the migration files match the models. CI runs both on every push and pull request, along with `manage.py check`.

## Project layout

```
my_site/        settings, root URLs, WSGI and ASGI entry points
accounts/       custom user model, registration, login, profile, password reset
menu/           categories, dishes, catalogue views, seed command
reservations/   table bookings, validation, customer list and cancellation
orders/         session cart, checkout, order history, staff dashboard
restaurant/     home page, contact form, robots.txt, sitemap
core/           small shared helpers (form styling, unique slugs)
templates/      base layout and reusable partials
```

Each app has its own models, forms, views, URLs, admin configuration, templates and tests.

## Design notes

**Custom user model from the start.** The user model was introduced before any other app had a foreign key to it. Switching later is painful, so this was done first.

**Cart in the session, not in the browser.** The cart stores only dish IDs and quantities. Prices and availability are read from the database every time the cart is shown, so a customer cannot change a price from the browser.

**Prices are copied into orders.** Each order item keeps its name and unit price at the moment of purchase. Changing a dish later does not change past orders. A test covers this.

**Checkout is one transaction.** The order and its items are saved inside `transaction.atomic()`. If anything fails in the middle, no partial order is left behind.

**Booking rules live in the form.** Opening hours, lead time and booking window are checked in `ReservationForm.clean()`, so they are tested without a view or a browser.

**Queries are shaped on purpose.** Menu lists use `select_related` for categories. Order detail pages use `prefetch_related` for items. The order list annotates item counts with `Sum`. The dashboard uses `aggregate`, `values().annotate()` and `F` expressions.

**Permissions are checked in views.** Customers see only their own orders and bookings, and the cancel action returns 404 for anyone else's booking. The dashboard requires a permission rather than a hard-coded staff check, so access can be granted to a group.

**Migrations are in version control.** CI fails if a model changes without a matching migration.

## Limitations

- No online payment. Orders are for pickup and are paid in person.
- No stock tracking. Every available dish can always be ordered.
- Opening hours for bookings are constants in `reservations/forms.py`.
- Emails are printed to the console unless an SMTP backend is configured.
- Pickup time is not chosen by the customer. Staff handle it by phone or in person.
