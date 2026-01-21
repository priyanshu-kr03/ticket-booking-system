# Architectural Decisions

## 1. Database Structure Choice

We used two core tables:

- Event: holds total_tickets and available_tickets
- Booking: represents a user's booking for a specific event

Each Booking is unique per (user, event), which allows us to enforce
the constraint of maximum 2 tickets per user per event cleanly.

The Event table acts as the single source of truth for ticket availability,
allowing atomic updates under concurrency.

---

## 2. Race Condition Handling Approaches Considered

### Considered Approaches

1. Optimistic locking (version fields)
    - Rejected due to retry complexity under heavy contention.

2. Application-level locks
    - Rejected because they do not work reliably across multiple instances.

3. Redis-based counters / locks
    - Rejected to avoid introducing additional infrastructure complexity.

### Chosen Approach

We used database transactions with row-level locking:

- `transaction.atomic()`
- `SELECT FOR UPDATE`

This guarantees:
- No overselling of tickets
- Correct behavior even when multiple requests attempt to book the last ticket

This approach is simple, reliable, and widely used in production systems.

---

## 3. Bottlenecks at 1 Million Requests per Second

The primary bottlenecks in the current design would be:

1. Database row-level locking on the Event table
2. Synchronous request handling in Django
3. Single database instance handling all writes

To scale further, the system would need:
- Database sharding by event
- Redis or in-memory counters for hot events
- Asynchronous processing
- Horizontal scaling of API servers

The current design prioritizes correctness over extreme scale, which is appropriate for this stage.
