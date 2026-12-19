# Security Testing

## Invalid Password Login Attempt

**Endpoint:** POST /auth/login

**Objective:** Verify that a registered user cannot authenticate using an incorrect password.

**Test date:** December 19, 2026 (UTC)

### Actual Request

```powershell
curl.exe -i -X POST http://127.0.0.1:5000/auth/login -H "Content-Type: application/json" --data-raw '{\"email\":\"test@example.com\",\"password\":\"totally-wrong-password\"}'
```

### Actual Response

```http
HTTP/1.1 401 UNAUTHORIZED
Server: Werkzeug/3.1.9 Python/3.15.2
Date: Sat, 19 Dec 2026 02:48:21 GMT
Content-Type: application/json
Content-Length: 70
Connection: close

{"code":"INVALID_CREDENTIALS","message":"Invalid email or password."}
```

### Result: PASS

- Incorrect password rejected.
- HTTP 401 Unauthorized returned.
- Generic error message returned.
- No JWT issued.