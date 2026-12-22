# Dibbo Store

> A warm, local-first online shop for neighbourhood orders.

Dibbo Store is a full-stack family-shop experience built with **Python**, **Flask**, and **SQLite**. Customers can browse products, manage a basket, place and track orders, while shop owners get inventory tools, order management, reporting, and live stock alerts.

![Dibbo Store customer storefront](https://img.shields.io/badge/app-local--first-ef8f5b?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-embedded-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

## Highlights

### For customers

- Browse products by category, search, sort, or low-stock status
- Add products to a basket with live stock limits
- Check out as a guest or create an account
- Pay with cash on delivery or bKash
- Receive an order code such as `DB-1001` and track delivery status
- View order history and cancel eligible orders within 12 hours
- Save favourite products and delivery addresses
- Report a problem with an order

### For shop owners

- Monitor revenue, costs, profit/loss, open orders, and stock levels
- Edit products, prices, cost prices, stock, visibility, and low-stock thresholds
- Restock quickly with preset quantities
- Create and manage products and promotional offers
- Update order fulfilment status and add internal notes
- Review customer problem reports
- Receive notification-bell alerts for:
  - Products reaching zero stock
  - Products at or below their low-stock threshold
  - New orders and cancellations
  - Customer problem reports

## Quick start

### Requirements

- Python 3.10 or newer
- Windows, macOS, or Linux

### 1. Clone the project

```bash
git clone https://github.com/<your-username>/dibbo-store.git
cd dibbo-store
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the app

```bash
python app.py
```

On Windows, you can also double-click [`run.bat`](run.bat).

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

The SQLite database is created and seeded automatically on first run. To reset the demo data, stop the app and delete `dibbo.db`, then start it again.

## Demo owner account

Use the seeded owner account to open the owner dashboard:

| Field | Value |
| --- | --- |
| Email | `owner@dibbostore.com` |
| Password | `dibbo1234` |

Change or remove demo credentials before deploying this application publicly. This project is configured for local development and is not production-hardened by default.

## Inviting another owner

An existing owner can open the **Owners** tab in the admin portal and create a one-time QR invitation. The link expires after 24 hours. The invitee must verify their email with a six-digit code before an owner account is created; codes expire after 10 minutes, allow five attempts, and may be resent once per minute.

Configure an SMTP server with STARTTLS and set `DIBBO_PUBLIC_URL` before creating invitations. The invitation token is placed in the URL fragment so it is not sent in HTTP requests or server access logs. Set these environment variables before starting the app:

| Variable | Purpose |
| --- | --- |
| `DIBBO_PUBLIC_URL` | Public base URL embedded in invitation QR codes (for example, `http://127.0.0.1:5000` for local testing) |
| `DIBBO_SMTP_HOST` | SMTP server hostname |
| `DIBBO_SMTP_PORT` | SMTP STARTTLS port (defaults to `587`) |
| `DIBBO_SMTP_USER` | SMTP username, if authentication is required |
| `DIBBO_SMTP_PASSWORD` | SMTP password, if authentication is required |
| `DIBBO_SMTP_FROM` | Sender email address |

For example, in Windows PowerShell:

```powershell
$env:DIBBO_PUBLIC_URL = "http://127.0.0.1:5000"
$env:DIBBO_SMTP_HOST = "smtp.example.com"
$env:DIBBO_SMTP_PORT = "587"
$env:DIBBO_SMTP_USER = "your-smtp-user"
$env:DIBBO_SMTP_PASSWORD = "your-smtp-password"
$env:DIBBO_SMTP_FROM = "shop@example.com"
python app.py
```

Keep real SMTP credentials out of source control. The app reports a setup error if email delivery is not configured.

## Project structure

```text
dibbo-store/
├── app.py               # Flask application, API routes, SQLite setup, and seed data
├── templates/
│   └── index.html       # Storefront and dashboard markup
├── static/
│   ├── app.js           # Storefront, basket, checkout, tracking, and owner UI
│   └── styles.css       # Visual theme and responsive layout
├── requirements.txt     # Python dependencies
├── run.bat              # Windows one-click launcher
└── dibbo.db             # Local SQLite database, created at runtime
```

## Application flow

```text
Browse products
      ↓
Add to basket → Checkout → Order code
                              ↓
                    Track status / manage order

Owner login → Dashboard → Inventory, orders, offers,
                         notifications, and reports
```

## Notes for development

- The backend exposes JSON endpoints under `/api`.
- The app binds to `127.0.0.1:5000` by default.
- Product and order data are stored in SQLite.
- Stock changes made by orders, cancellations, and owner edits feed the notification system.
- Historical order items preserve checkout-time pricing and cost data for reporting.

## Contributing

1. Create a feature branch.
2. Make a focused change.
3. Run the app locally and verify the affected customer and owner flows.
4. Open a pull request with a concise description and screenshots for UI changes.

## License

No license has been selected yet. Add a `LICENSE` file before distributing this project or accepting external contributions.
