# Ticket Booking Backend

## Features
- Create events with a fixed number of tickets
- Book tickets with concurrency safety
- Cancel booked tickets
- Maximum 2 tickets per user per event
- JWT-based authentication
- Safe handling of concurrent booking requests using database transactions

---

## Run with Docker

### Prerequisites
- Docker
- Docker Compose

### Start the application
```bash
docker-compose up --build
````

The API will be available at:

```
http://localhost:8000
```

---

## APIs

### Authentication

* `POST /api/token/`
  Get JWT access and refresh tokens

```bash
curl -X POST http://localhost:8000/api/token/ \
-H "Content-Type: application/json" \
-d '{"username":"admin","password":"password"}'
```

---

* `POST /api/token/refresh/`
  Refresh JWT access token

```bash
curl -X POST http://localhost:8000/api/token/refresh/ \
-H "Content-Type: application/json" \
-d '{"refresh":"<REFRESH_TOKEN>"}'
```

---

### Events

* `POST /events/`
  Create an event with a fixed number of tickets

```bash
curl -X POST http://localhost:8000/events/ \
-H "Content-Type: application/json" \
-d '{"name":"Event A","tickets":100}'
```

---

### Bookings (JWT required)

* `POST /events/{event_id}/book/`
  Book a ticket for the authenticated user

```bash
curl -X POST http://localhost:8000/events/1/book/ \
-H "Authorization: Bearer <ACCESS_TOKEN>"
```

---

* `POST /events/{event_id}/cancel/`
  Cancel a ticket for the authenticated user

```bash
curl -X POST http://localhost:8000/events/1/cancel/ \
-H "Authorization: Bearer <ACCESS_TOKEN>"
```

---

* `GET /bookings/`
  Get all bookings for the authenticated user

```bash
curl -X GET http://localhost:8000/bookings/ \
-H "Authorization: Bearer <ACCESS_TOKEN>"
```

```
