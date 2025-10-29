Authentication Endpoints

1. User Registration

Endpoint: POST /auth/signup
Description: Register a new user account
Request Body:

{
  "username": "john_doe",
  "email": "john@almashospital.com",
  "password": "SecurePass123!"
}

Response: 201 Created

{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "id": 1,
    "username": "john_doe",
    "email": "john@almashospital.com"
  }
}

Error Response: 400 Bad Request

{
  "success": false,
  "error": "Email already exists"
}

2. User Login
Endpoint: POST /auth/login
Description: Authenticate user and receive JWT token
Request Body:
{
  "email": "john@almashospital.com",
  "password": "SecurePass123!"
}

Response: 200 OK

Json

{
  "success": true,
  "message": "Login successful",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "Bearer",
    "user": {
      "id": 1,
      "username": "john_doe",
      "email": "john@almashospital.com"
    }
  }
}

Error Response: 401 Unauthorized

Json

{
  "success": false,
  "error": "Invalid credentials"
}

Dashboard Endpoints

1. Get Dashboard Summary

Endpoint: GET /dashboard/summary
Description: Get overview statistics for the dashboard
Headers: Authorization: Bearer <token>
Response: 200 OK

{
  "success": true,
  "data": {
    "total_medicines": 250,
    "expiring_soon": 15,
    "low_stock_items": 7,
    "last_updated": "2024-10-28T10:30:00Z"
  }
}

2. Get Dashboard Alerts
Endpoint: GET /dashboard/alerts
Description: Get critical alerts for dashboard display (limited to 10 most recent)
Headers: Authorization: Bearer <token>
Response: 200 OK

{
  "success": true,
  "data": {
    "alerts": [
      {
        "alert_id": 1,
        "medicine_id": 5,
        "medicine_name": "Paracetamol 500mg",
        "batch_no": "BATCH-2024-001",
        "alert_type": "low_stock",
        "alert_message": "Paracetamol stock low – reorder required for urgent patients.",
        "current_stock": 15,
        "reorder_level": 50,
        "alert_date": "2024-10-28T09:00:00Z"
      },
      {
        "alert_id": 2,
        "medicine_id": 8,
        "medicine_name": "Cough Syrup 100ml",
        "batch_no": "BATCH-2024-CS-01",
        "alert_type": "expiry",
        "alert_message": "Cough Syrup expires in 5 days – consider immediate sales.",
        "expiry_date": "2024-11-02",
        "days_until_expiry": 5,
        "current_stock": 12,
        "alert_date": "2024-10-28T09:15:00Z"
      },
      {
        "alert_id": 3,
        "medicine_id": 12,
        "medicine_name": "Insulin 100IU",
        "batch_no": "BATCH-2024-INS-03",
        "alert_type": "low_stock",
        "alert_message": "Insulin supply critical – order immediately for sensitive conditions!",
        "current_stock": 3,
        "reorder_level": 30,
        "alert_date": "2024-10-28T08:45:00Z"
      }
    ],
    "total_count": 3
  }
}

3. Get AI Demand Forecast Summary
Endpoint: GET /dashboard/forecast-summary
Description: Get AI demand forecast summary for dashboard (top 5 medicines with trends)
Headers: Authorization: Bearer <token>
Response: 200 OK

{
  "success": true,
  "data": {
    "forecasts": [
      {
        "medicine_id": 5,
        "medicine_name": "Paracetamol 500mg",
        "current_stock": 15,
        "predicted_demand": 85,
        "trend": "increasing",
        "message": "Increasing demand in coming days"
      },
      {
        "medicine_id": 10,
        "medicine_name": "Cetirizine 10mg",
        "current_stock": 45,
        "predicted_demand": 30,
        "trend": "stable",
        "message": "Stable demand expected"
      },
      {
        "medicine_id": 7,
        "medicine_name": "Ibuprofen 200mg",
        "current_stock": 20,
        "predicted_demand": 55,
        "trend": "rising",
        "message": "Rising demand predicted"
      },
      {
        "medicine_id": 3,
        "medicine_name": "Amoxicillin 250mg",
        "current_stock": 8,
        "predicted_demand": 18,
        "trend": "decreasing",
        "message": "Decreasing demand observed"
      },
      {
        "medicine_id": 15,
        "medicine_name": "Vitamin D3 1000IU",
        "current_stock": 107,
        "predicted_demand": 120,
        "trend": "seasonal_increase",
        "message": "Seasonal increase anticipated"
      }
    ]
  }
}

Medicine Management Endpoints

1. Get All Medicines

Endpoint: GET /medicines
Description: Get paginated list of all medicines with their stock information
Headers: Authorization: Bearer <token>
Query Parameters:
•	page (optional): Page number (default: 1)
•	page_size (optional): Items per page (default: 10, max: 100)
•	search (optional): Search by medicine name
•	sort_by (optional): Sort field (medicine_name, current_stock, expiry_date, unit_price)
•	sort_order (optional): asc or desc (default: asc)



Response: 200 OK
{
  "success": true,
  "data": {
    "medicines": [
      {
        "medicine_id": 1,
        "medicine_name": "Paracetamol 500mg",
        "batch_no": "BATCH-2024-001",
        "unit_price": 5.50,
        "safety_stock": 50,
        "lead_time_days": 5,
        "expiry_date": "2026-01-08",
        "current_stock": 250,
        "created_at": "2024-10-01T10:00:00Z",
        "last_updated": "2024-10-28T10:00:00Z"
      },
      {
        "medicine_id": 2,
        "medicine_name": "Amoxicillin 250mg",
        "batch_no": "BATCH-2024-AMX-001",
        "unit_price": 12.00,
        "safety_stock": 30,
        "lead_time_days": 7,
        "expiry_date": "2026-07-01",
        "current_stock": 2,
        "created_at": "2024-10-01T10:00:00Z",
        "last_updated": "2024-10-28T10:00:00Z"
      }
    ],
    "pagination": {
      "current_page": 1,
      "page_size": 10,
      "total_items": 250,
      "total_pages": 25,
      "has_next": true,
      "has_previous": false
    }
  }
}

2. Get Medicine by ID

Endpoint: GET /medicines/{medicine_id}
Description: Get detailed information about a specific medicine including stock
Headers: Authorization: Bearer <token>
Path Parameters:
medicine_id: Integer ID of the medicine
Response: 200 OK
{
  "success": true,
  "data": {
    "medicine_id": 3,
    "medicine_name": "Amoxicillin 500mg Capsules",
    "batch_no": "BATCH-2024-AMX-002",
    "unit_price": 12.50,
    "safety_stock": 50,
    "lead_time_days": 7,
    "expiry_date": "2025-12-31",
    "created_at": "2024-10-01T10:00:00Z",
    "stock": {
      "stock_id": 3,
      "current_stock": 1500,
      "last_updated": "2024-10-28T10:00:00Z"
    },
    "latest_prediction": {
      "prediction_id": 45,
      "predicted_demand": 120,
      "reorder_level": 200,
      "prediction_date": "2024-10-28"
    },
    "recent_sales": [
      {
        "sales_id": 123,
        "quantity_sold": 15,
        "sales_date": "2024-10-27"
      },
      {
        "sales_id": 122,
        "quantity_sold": 12,
        "sales_date": "2024-10-26"
      }
    ],
    "active_alerts": [
      {
        "alert_id": 5,
        "alert_type": "low_stock",
        "alert_message": "Stock below reorder level",
        "alert_date": "2024-10-28T09:00:00Z"
      }
    ]
  }
}

Error Response: 404 Not Found

{
  "success": false,
  "error": "Medicine not found"
}

3. Add New Medicine
Endpoint: POST /medicines
Description: Add a new medicine to inventory (automatically creates stock record)
Headers: Authorization: Bearer <token>
Request Body:

{
  "medicine_name": "Paracetamol 500mg",
  "batch_no": "BATCH-2024-001",
  "unit_price": 5.50,
  "safety_stock": 50,
  "lead_time_days": 5,
  "expiry_date": "2024-12-31",
  "initial_stock": 250
}

Response: 201 Created

Json

{
  "success": true,
  "message": "Medicine added successfully",
  "data": {
    "medicine_id": 251,
    "medicine_name": "Paracetamol 500mg",
    "batch_no": "BATCH-2024-001",
    "unit_price": 5.50,
    "safety_stock": 50,
    "lead_time_days": 5,
    "expiry_date": "2024-12-31",
    "created_at": "2024-10-28T10:30:00Z",
    "stock": {
      "stock_id": 251,
      "current_stock": 250,
      "last_updated": "2024-10-28T10:30:00Z"
    }
  }
}

Error Response: 400 Bad Request

json
{
  "success": false,
  "error": "Validation error",
  "details": {
    "unit_price": "Must be a positive number",
    "expiry_date": "Cannot be in the past"
  }
}

4. Update Medicine Details
Endpoint: PUT /medicines/{medicine_id}
Description: Update medicine information (full update - all fields required)
Headers: Authorization: Bearer <token>
Path Parameters:
medicine_id: Integer ID of the medicine
Request Body:
Json

{
  "medicine_name": "Paracetamol 500mg Tablets",
  "batch_no": "BATCH-2024-001-UPDATED",
  "unit_price": 6.00,
  "safety_stock": 60,
  "lead_time_days": 5,
  "expiry_date": "2025-01-31"
}

Response: 200 OK

Json

{
  "success": true,
  "message": "Medicine updated successfully",
  "data": {
    "medicine_id": 5,
    "medicine_name": "Paracetamol 500mg Tablets",
    "batch_no": "BATCH-2024-001-UPDATED",
    "unit_price": 6.00,
    "safety_stock": 60,
    "lead_time_days": 5,
    "expiry_date": "2025-01-31",
    "created_at": "2024-10-01T10:00:00Z"
  }
}

5. Partially Update Medicine (PATCH)
Endpoint: PATCH /medicines/{medicine_id}
Description: Update specific fields of a medicine (partial update)
Headers: Authorization: Bearer <token>
Path Parameters:
•	medicine_id: Integer ID of the medicine

Request Body: (Only include fields you want to update)
Json

{
  "unit_price": 6.50,
  "safety_stock": 70
}

Response: 200 OK
Json

{
  "success": true,
  "message": "Medicine updated successfully",
  "data": {
    "medicine_id": 5,
    "updated_fields": ["unit_price", "safety_stock"],
    "unit_price": 6.50,
    "safety_stock": 70
  }
}

6. Delete Medicine
Endpoint: DELETE /medicines/{medicine_id}
Description: Delete a medicine from inventory (also deletes associated stock, sales, predictions, and alerts)
Headers: Authorization: Bearer <token>
Path Parameters:
•	medicine_id: Integer ID of the medicine
Response: 200 OK
Json

{
  "success": true,
  "message": "Medicine deleted successfully"
}

Error Response: 404 Not Found

Json

{
  "success": false,
  "error": "Medicine not found"
}

7. Get Expiring Medicines
Endpoint: GET /medicines/expiring
Description: Get list of medicines expiring within specified days
Headers: Authorization: Bearer <token>
Query Parameters:
•	days (optional): Days threshold (default: 30)
•	page (optional): Page number
•	page_size (optional): Items per page
Response: 200 OK
json
{
  "success": true,
  "data": {
    "medicines": [
      {
        "medicine_id": 8,
        "medicine_name": "Amoxicillin 250mg",
        "batch_no": "BATCH-2024-AMX-001",
        "current_stock": 8,
        "expiry_date": "2024-11-02",
        "days_until_expiry": 5,
        "unit_price": 12.00,
        "total_value": 96.00
      },
      {
        "medicine_id": 15,
        "medicine_name": "Ibuprofen 200mg",
        "batch_no": "BATCH-2024-IBU-003",
        "current_stock": 20,
        "expiry_date": "2024-11-20",
        "days_until_expiry": 23,
        "unit_price": 8.50,
        "total_value": 170.00
      }
    ],
    "pagination": {
      "current_page": 1,
      "page_size": 10,
      "total_items": 15,
      "total_pages": 2
    },
    "summary": {
      "total_expiring_value": 2250.00
    }
  }
}

Stock Management Endpoints

1. Get All Stock Information

Endpoint: GET /stock
Description: Get stock information for all medicines
Headers: Authorization: Bearer <token>
Query Parameters:
•	low_stock_only (optional): boolean - Filter medicines with stock below safety_stock
•	page (optional): Page number
•	page_size (optional): Items per page
Response: 200 OK
Json

{
  "success": true,
  "data": {
    "stock_items": [
      {
        "stock_id": 1,
        "medicine_id": 5,
        "medicine_name": "Paracetamol 500mg",
        "batch_no": "BATCH-2024-001",
        "current_stock": 15,
        "safety_stock": 50,
        "is_low_stock": true,
        "stock_status": "critical",
        "reorder_level": 50,
        "last_updated": "2024-10-28T10:00:00Z"
      },
      {
        "stock_id": 2,
        "medicine_id": 3,
        "medicine_name": "Omeprazole 20mg",
        "batch_no": "BATCH-2024-OME-001",
        "current_stock": 5,
        "safety_stock": 30,
        "is_low_stock": true,
        "stock_status": "critical",
        "reorder_level": 40,
        "last_updated": "2024-10-28T09:45:00Z"
      }
    ],
    "pagination": {
      "current_page": 1,
      "page_size": 10,
      "total_items": 7,
      "total_pages": 1
    }
  }
}

2. Get Stock by Medicine ID
Endpoint: GET /stock/medicine/{medicine_id}
Description: Get stock information for a specific medicine
Headers: Authorization: Bearer <token>
Path Parameters:
medicine_id: Integer ID of the medicine
Response: 200 OK
Json

{
  "success": true,
  "data": {
    "stock_id": 5,
    "medicine_id": 5,
    "medicine_name": "Paracetamol 500mg",
    "batch_no": "BATCH-2024-001",
    "current_stock": 15,
    "safety_stock": 50,
    "is_low_stock": true,
    "last_updated": "2024-10-28T10:00:00Z",
    "stock_history_7days": [
      {"date": "2024-10-22", "stock": 85},
      {"date": "2024-10-23", "stock": 72},
      {"date": "2024-10-24", "stock": 58},
      {"date": "2024-10-25", "stock": 43},
      {"date": "2024-10-26", "stock": 31},
      {"date": "2024-10-27", "stock": 22},
      {"date": "2024-10-28", "stock": 15}
    ]
  }
}

3. Update Stock Quantity (PATCH)
Endpoint: PATCH /stock/{medicine_id}
Description: Update stock quantity for a medicine (after receiving new stock or adjusting inventory)
Headers: Authorization: Bearer <token>
Path Parameters:
•	medicine_id: Integer ID of the medicine
Request Body:

Json

{
  "quantity": 100,
  "operation": "add",
  "note": "New stock received from supplier"
}
Note: operation can be:
•	"add": Add to current stock (for new deliveries)
•	"subtract": Remove from stock (for damage/expired items)
•	"set": Set to exact quantity (for manual corrections)
Response: 200 OK
Json

{
  "success": true,
  "message": "Stock updated successfully",
  "data": {
    "stock_id": 5,
    "medicine_id": 5,
    "medicine_name": "Paracetamol 500mg",
    "previous_stock": 15,
    "new_stock": 115,
    "operation": "add",
    "quantity_changed": 100,
    "last_updated": "2024-10-28T10:40:00Z"
  }
}

Error Response: 400 Bad Request
Json

{
  "success": false,
  "error": "Invalid operation",
  "details": {
    "operation": "Operation 'subtract' would result in negative stock. Current: 15, Requested: 20"
  }
}

4. Get Low Stock Items
Endpoint: GET /stock/low-stock
Description: Get all medicines with stock below their safety_stock level
Headers: Authorization: Bearer <token>
Query Parameters:
•	page (optional): Page number
•	page_size (optional): Items per page
Response: 200 OK
Json

{
  "success": true,
  "data": {
    "low_stock_items": [
      {
        "stock_id": 1,
        "medicine_id": 5,
        "medicine_name": "Paracetamol 500mg",
        "batch_no": "BATCH-2024-001",
        "current_stock": 15,
        "safety_stock": 50,
        "shortage": 35,
        "reorder_level": 50,
        "predicted_demand_7days": 85,
        "shortage_risk": "high",
        "recommended_order_quantity": 120,
        "unit_price": 5.50,
        "estimated_order_value": 660.00
      },
      {
        "stock_id": 3,
        "medicine_id": 12,
        "medicine_name": "Insulin 100IU",
        "batch_no": "BATCH-2024-INS-01",
        "current_stock": 3,
        "safety_stock": 30,
        "shortage": 27,
        "reorder_level": 30,
        "predicted_demand_7days": 25,
        "shortage_risk": "critical",
        "recommended_order_quantity": 80,
        "unit_price": 45.00,
        "estimated_order_value": 3600.00
      }
    ],
    "pagination": {
      "current_page": 1,
      "page_size": 10,
      "total_items": 7,
      "total_pages": 1
    },
    "summary": {
      "total_low_stock_items": 7,
      "total_estimated_order_value": 8500.00
    }
  }
}




