# API Responses

This document outlines the possible responses from the API, including status codes and response formats.

## Response Format

All responses from the API are returned in JSON format. The structure of the response will generally include the following fields:

- `status`: The status of the response (e.g., "success", "error").
- `data`: The data returned by the API, if applicable.
- `message`: A message providing additional information about the response.

## Status Codes

| Status Code | Description                          |
|-------------|--------------------------------------|
| 200         | OK                                   |
| 201         | Created                              |
| 204         | No Content                           |
| 400         | Bad Request                          |
| 401         | Unauthorized                         |
| 403         | Forbidden                            |
| 404         | Not Found                            |
| 500         | Internal Server Error                |

## Example Responses

### Success Response

**Status Code:** 200 OK

```json
{
  "status": "success",
  "data": {
    "id": 1,
    "name": "Example Item"
  },
  "message": "Item retrieved successfully."
}
```

### Error Response

**Status Code:** 404 Not Found

```json
{
  "status": "error",
  "data": null,
  "message": "Item not found."
}
```

### Unauthorized Response

**Status Code:** 401 Unauthorized

```json
{
  "status": "error",
  "data": null,
  "message": "Authentication required."
}
```