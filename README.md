# Flask User API

A REST API for managing users (create, read, update, delete), built with Flask and SQLite.

## Setup

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The server runs at http://127.0.0.1:5000 and creates `users.db` on first start.

## Endpoints

| Method | Path | Result |
|---|---|---|
| POST | /users | 201, 400, 409 |
| GET | /users | 200 |
| GET | /users/<id> | 200, 404 |
| PUT | /users/<id> | 200, 400, 404, 409 |
| DELETE | /users/<id> | 200, 404 |

## Example

POST /users
```json
{"name": "Leyla Aliyeva", "email": "leyla@mail.com", "age": 21, "role": "student"}
```

## Status codes
400 - wrong data, 404 - user not found, 409 - email already used.
