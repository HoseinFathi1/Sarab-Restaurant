# Sarab Restaurant

A Django 5.2 web application for a fast-food restaurant. Visitors browse the menu, build a cart, place pickup orders, and book tables. Registered customers manage their profile, orders and reservations. Staff manage the catalogue, bookings and orders through the admin site and a permission-protected dashboard.

## Features

- **Accounts:** custom user model with unique email and phone number, registration, login, logout, profile editing and password reset by email.
- **Menu:** categories and dishes with images, text search across name and description, category filters, price sorting and pagination. Unavailable dishes are hidden from the public site.
- **Cart and checkout:** a session-backed cart that updates quantities, removes items and ignores unavailable dishes. Checkout requires login and stores the order and its items in a single database transaction, with price snapshots.
- **Reservations:** booking form with validation for opening hours, a two-hour lead time and a 60-day booking window. Customers can review and cancel their own bookings.
- **Contact:** contact form that stores messages for staff, with an admin view to mark them as read.
- **Staff dashboard:** revenue, order count and average ticket, orders by status, top dishes and today's reservations. Access requires the `orders.view_order` permission.
- **SEO basics:** `robots.txt` and a sitemap covering public pages and available dishes.
- **Admin:** list displays, filters, search, inline editing, custom actions and read-only snapshots where data must not change.

## Tech stack

Python 3.12, Django 5.2, SQLite for development (any database supported by Django through `DATABASE_URL`), Pillow for image uploads, django-environ for configuration, Bootstrap 5 for the front end, and GitHub Actions for CI.

## Project structure

```
my_site/        project settings, root URL configuration, WSGI/ASGI
accounts/       custom user model, auth flows, profile
menu/           categories, dishes, catalogue views, seed command
reservations/   bookings, validation, customer list and cancel
orders/         session cart, checkout, order history, staff dashboard
restaurant/     home page, contact form, robots.txt, sitemap
core/           shared helpers (form styling, unique slugs)
templates/      base layout and reusable partials
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then adjust the values
python manage.py migrate
python manage.py seed_menu         # optional demo menu
python manage.py createsuperuser
python manage.py runserver
```

The site is available at http://127.0.0.1:8000/ and the admin at http://127.0.0.1:8000/admin/.

## Configuration

| Variable | Purpose | Default |
| --- | --- | --- |
| `DJANGO_DEBUG` | Enables debug mode | `False` |
| `DJANGO_SECRET_KEY` | Required when debug is off | development key when debug is on |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names | empty |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Comma-separated origins for HTTPS deployments | empty |
| `DJANGO_SECURE_SSL_REDIRECT` | Redirect HTTP to HTTPS | `False` |
| `DATABASE_URL` | Database connection string | `sqlite:///db.sqlite3` |
| `DJANGO_EMAIL_BACKEND` | Email backend for password reset | console backend |
| `DJANGO_DEFAULT_FROM_EMAIL` | Sender address | `Sarab <noreply@sarab.local>` |

When debug is off, session and CSRF cookies are marked secure.

## Staff access

Create a group, grant it `orders.view_order` and the admin permissions it needs, then add staff users to it. Anyone with the permission sees the dashboard link in the navigation.

## Tests and CI

```bash
python manage.py test
python manage.py makemigrations --check --dry-run
```

The GitHub Actions workflow runs the system check, verifies that migrations match the models, and runs the test suite on every push and pull request.

## Design decisions

- **Custom user model from the first migration.** Changing `AUTH_USER_MODEL` after the first migration is painful, so accounts were introduced before any other app depended on the user table.
- **Settings from the environment.** Secrets, hosts and the database URL come from environment variables through django-environ. Production refuses to start without a secret key.
- **Session cart instead of browser storage.** The server validates every dish and quantity, so prices and availability are never trusted from the client.
- **Price snapshots on order items.** Each order item stores the unit price and name at purchase time, so later menu edits do not change past orders.
- **Transactional checkout.** The order and its items are created inside `transaction.atomic`, so a failure leaves no partial order behind.
- **Query optimisation.** Menu queries use `select_related` for categories, the order detail page uses `prefetch_related` for items, and the order list annotates item counts with `Sum`.
- **Aggregations for reporting.** The dashboard uses `aggregate`, `values().annotate()` and `F` expressions. Cancelled orders are excluded in one place.
- **Validation in the form layer.** Reservation rules live in `ReservationForm.clean`, so they are tested without the database and reused by any view that uses the form.
- **Built-in functionality first.** Django's auth views, sitemaps, Sites framework and humanize filters cover these needs, so no extra packages were added for them.

## Packages intentionally not used

- **Django REST framework:** the project has no API yet, so it was removed.
- **django-filter and django-crispy-forms:** search and form rendering are small enough to handle with plain Django and a shared partial.
- **django-taggit:** dish tags are not required for the current scope.
- **CAPTCHA and Disqus:** they add third-party dependencies and external services without a clear need for a restaurant site at this stage.
- **Debug Toolbar and django-extensions:** development tools that do not belong in the runtime requirements.
- **django-robots:** `robots.txt` is a single view.

## Known limitations

- Payments are not implemented. Orders are placed for pickup and paid in person.
- Opening hours for reservations are constants in `reservations/forms.py`.
- There is no stock tracking.
- Email is printed to the console unless an SMTP backend is configured.
