# API Endpoints Documentation

This document outlines the various API endpoints available in the application, including their methods, paths, and descriptions.

## Endpoints

### 1. User Authentication

- **Method:** POST
- **Path:** `/api/auth/login`
- **Description:** Authenticates a user and returns a token.

### 2. Get User Profile

```markdown
# API Reference — Endpoints (concise)

This page lists the main endpoints frontend developers will call. All endpoints live under the server root (e.g. `http://localhost:8000`).

Authentication
- POST /auth/signup — Register a new user
	- Body: { username, email, password }
	- Response: { id, username, email, access_token, token_type }

- POST /auth/login — Login and receive JWT token
	- Body: { email, password }
	- Response: { access_token, token_type, user }

User
- GET /user/profile — Get current user profile (Auth required)
- PUT /user/profile — Update current user profile (Auth required)
- GET /user/notifications — Get user notifications (Auth required)

Medicines
- GET /medicines — List medicines (pagination, search, sorting)
	- Query params: page, page_size, search, sort_by, sort_order
	- Response: { success: true, data: { medicines: [...], pagination: {...} } }
- GET /medicines/{medicine_id} — Get medicine details
- POST /medicines — Create medicine (Auth required)
- PUT /medicines/{medicine_id} — Update medicine
- DELETE /medicines/{medicine_id} — Delete medicine

Sales
- POST /sales — Record a new sale (Auth required)
	- Body: { medicine_id, quantity_sold, sold_at (optional), unit_price (optional) }
	- Response: sales record
- GET /sales/medicine/{medicine_id} — Get sales history for a medicine
- GET /sales/reorder-recommendations — AI-based reorder recommendations
- POST /sales/validate-reorder — Validate a reorder decision (params: medicine_id, order_quantity)

Inventory
- GET /inventory/status — Get inventory status (optional medicine_id)
- GET /inventory/expiring-soon — Items expiring soon (days_ahead)
- GET /inventory/low-stock — List low stock medicines
- GET /inventory/{medicine_id}/movements — Stock movements history
- PUT /inventory/bulk-update — Bulk update stock levels (Auth required)

Forecast
- GET /forecast/summary — Forecast summary for all medicines
- GET /forecast/medicine/{medicine_id} — Forecast for one medicine
- POST /forecast/update-all — Recompute and update forecasts for all medicines
- POST /forecast/medicine/{medicine_id}/save — Save forecast for a medicine
- GET /forecast/alerts-with-forecast — Low stock alerts enriched with forecast

Alerts
- GET /alerts — List alerts (filter by alert_type)
- GET /alerts/{alert_id} — Get alert details
- POST /alerts/{alert_id}/action?action=reorder|recall|dispose|ignore — Take action on alert
- POST /alerts/generate — Trigger alert generation

Notes
- Authenticated endpoints require an `Authorization: Bearer <token>` header.
- Observe request/response models in `app/schemas.py` for exact fields and types.
- For quick examples, see `../examples/api-requests.md`.
```