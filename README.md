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
