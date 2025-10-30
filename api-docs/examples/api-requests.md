# API Request Examples

This document provides examples of how to make API requests to the application. The examples demonstrate the use of various tools and programming languages.

## Example 1: Using cURL

```markdown
# API Request Examples (practical)

These examples use the local development server `http://localhost:8000`. Adjust the base URL for staging/production.

Common headers

- Content-Type: application/json
- Authorization: Bearer <ACCESS_TOKEN>

1) Login (get token) — cURL

```bash
curl -X POST "http://localhost:8000/auth/login" \
    -H "Content-Type: application/json" \
    -d '{"email":"alice@example.com","password":"strong_password"}'
```

Response (200):

```json
{
    "access_token": "eyJhbGci...",
    "token_type": "bearer",
    "user": { "id": 1, "username": "alice", "email": "alice@example.com" }
}
```

2) Get medicines (authenticated) — fetch (browser)

```javascript
const token = 'eyJhbGci...';
fetch('http://localhost:8000/medicines?page=1&page_size=10', {
    headers: { 'Authorization': `Bearer ${token}` }
})
.then(r => r.json())
.then(data => console.log(data))
.catch(e => console.error(e));
```

3) Create a medicine — axios (example payload)

```javascript
const axios = require('axios');
const token = 'eyJhbGci...';

axios.post('http://localhost:8000/medicines', {
    medicine_name: 'Paracetamol',
    batch_no: 'BATCH-001',
    unit_price: 0.5,
    safety_stock: 20,
    lead_time_days: 7,
    expiry_date: '2026-12-31',
    initial_stock: 100
}, { headers: { Authorization: `Bearer ${token}` }})
.then(r => console.log(r.data))
.catch(e => console.error(e.response?.data || e.message));
```

4) Record a sale — Python (requests)

```python
import requests

token = 'eyJhbGci...'
url = 'http://localhost:8000/sales'
payload = {
        "medicine_id": 1,
        "quantity_sold": 5,
        "unit_price": 0.5
}
headers = { 'Authorization': f'Bearer {token}', 'Content-Type': 'application/json' }

resp = requests.post(url, json=payload, headers=headers)
print(resp.status_code, resp.json())
```

5) Get forecast for a medicine — cURL

```bash
curl -X GET "http://localhost:8000/forecast/medicine/1" \
    -H "Authorization: Bearer eyJhbGci..."
```

6) Example error handling (401)

If the token is missing or invalid the server returns a 401 with a JSON body, e.g.:

```json
{
    "detail": "Could not validate credentials"
}
```

Notes for frontend devs

- Use the login flow to obtain a token and attach it to subsequent requests.
- Inspect `app/schemas.py` to know exact fields for request/response models.
- For large lists use the `page` and `page_size` query params for pagination.
- Forecast and reorder endpoints may trigger heavy operations; call them from background jobs or admin UI when possible.

See `../docs/api/endpoints.md` for a compact reference and `../docs/api/authentication.md` for auth details.
```