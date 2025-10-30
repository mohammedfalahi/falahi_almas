# API Endpoints Documentation

This document outlines the various API endpoints available in the application, including their methods, paths, and descriptions.

## Endpoints

### 1. User Authentication

- **Method:** POST
- **Path:** `/api/auth/login`
- **Description:** Authenticates a user and returns a token.

### 2. Get User Profile

- **Method:** GET
- **Path:** `/api/user/profile`
- **Description:** Retrieves the profile information of the authenticated user.

### 3. Update User Profile

- **Method:** PUT
- **Path:** `/api/user/profile`
- **Description:** Updates the profile information of the authenticated user.

### 4. List All Users

- **Method:** GET
- **Path:** `/api/users`
- **Description:** Retrieves a list of all users in the system.

### 5. Delete User

- **Method:** DELETE
- **Path:** `/api/user/{id}`
- **Description:** Deletes a user by their ID.

### 6. Create New User

- **Method:** POST
- **Path:** `/api/users`
- **Description:** Creates a new user in the system.

### 7. User Logout

- **Method:** POST
- **Path:** `/api/auth/logout`
- **Description:** Logs out the authenticated user and invalidates the token.