# API Request Examples

This document provides examples of how to make API requests to the application. The examples demonstrate the use of various tools and programming languages.

## Example 1: Using cURL

```bash
curl -X GET "https://api.example.com/v1/resource" -H "Authorization: Bearer YOUR_TOKEN"
```

## Example 2: Using Fetch API (JavaScript)

```javascript
fetch("https://api.example.com/v1/resource", {
    method: "GET",
    headers: {
        "Authorization": "Bearer YOUR_TOKEN"
    }
})
.then(response => response.json())
.then(data => console.log(data))
.catch(error => console.error('Error:', error));
```

## Example 3: Using Axios (JavaScript)

```javascript
const axios = require('axios');

axios.get("https://api.example.com/v1/resource", {
    headers: {
        "Authorization": "Bearer YOUR_TOKEN"
    }
})
.then(response => console.log(response.data))
.catch(error => console.error('Error:', error));
```

## Example 4: Using Python (requests library)

```python
import requests

url = "https://api.example.com/v1/resource"
headers = {
    "Authorization": "Bearer YOUR_TOKEN"
}

response = requests.get(url, headers=headers)
print(response.json())
```

## Example 5: Using Postman

1. Open Postman.
2. Set the request type to GET.
3. Enter the URL: `https://api.example.com/v1/resource`.
4. In the Headers tab, add a key `Authorization` with the value `Bearer YOUR_TOKEN`.
5. Click Send to make the request.