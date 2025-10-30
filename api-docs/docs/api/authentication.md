# Authentication

Authentication is based on JWT Bearer tokens. Use `/auth/signup` to register or `/auth/login` to obtain a token.

Common headers
- Authorization: Bearer <ACCESS_TOKEN>
- Content-Type: application/json

Endpoints

- POST /auth/signup
	- Body example:
		```json
		{
			"username": "alice",
			"email": "alice@example.com",
			"password": "strong_password"
		}
		```
	- Response (201):
		```json
		{
			"id": 1,
			"username": "alice",
			"email": "alice@example.com",
			"access_token": "eyJ...",
			"token_type": "bearer"
		}
		```

- POST /auth/login
	- Body example:
		```json
		{
			"email": "alice@example.com",
			"password": "strong_password"
		}
		```
	- Response (200):
		```json
		{
			"access_token": "eyJ...",
			"token_type": "bearer",
			"user": { "id": 1, "username": "alice", "email": "alice@example.com" }
		}
		```

How to use the token (frontend)

1. Save the `access_token` securely (in memory or secure storage).
2. Add header to requests that need auth:

```
Authorization: Bearer <access_token>
```

3. If a 401 is returned, redirect the user to the login flow and refresh the token.

Security notes
- Do not store tokens in localStorage for highly sensitive apps; prefer secure HTTP-only cookies or in-memory tokens with refresh flows.
- Tokens are short-lived depending on `app/auth.py` implementation — handle expiry and refresh gracefully on the client.
# This file is intentionally left blank.