# R2 Database Schema Additions

R2 requires the R1 commerce tables in RDS MySQL plus an event-status table.

The two deployed Lambda functions use this `checkout_events` table. The submit Lambda creates the row before publishing to SQS, and the worker updates it as processing advances.

```text
event_id              primary key
user_id               foreign key
status                queued | processing | completed | failed
payment_method
created_at
processing_started_at
completed_at
error_message
```

The worker must use `event_id` before creating order and payment rows. A completed event is ignored on SQS redelivery. The SQS message contains the immutable `cart_snapshot` used for order creation.
