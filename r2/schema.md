# R2 Database Schema Additions

R2 requires the R1 commerce tables in RDS MySQL plus an event-status table.

Suggested `checkout_events` fields:

```text
event_id          primary key
user_id           foreign key
status            queued | processing | completed | failed
request_received_at
event_published_at
processing_started_at
completed_at
failed_at
error_message
idempotency_key   unique
created_at
updated_at
```

The worker must use a unique event or idempotency key before creating order and payment rows. This protects against SQS redelivery.
