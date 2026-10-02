# R2 DynamoDB Table Design

R2 uses one on-demand DynamoDB table named `cloudorder-r2`. The original MySQL application remains the R1 baseline.

Table keys:

- Partition key: `PK` (String)
- Sort key: `SK` (String)
- `user_id` and `product_id` are stored as strings so numeric and UUID-style identifiers are both supported.

Item layout:

```text
EVENT#<event_id> / META       checkout status and immutable cart_snapshot
EVENT#<event_id> / ORDER      link to the created order
ORDER#<order_id> / META       order header
ORDER#<order_id> / ITEM#<n>   order item
ORDER#<order_id> / PAYMENT    payment record
```

The Submit Lambda writes the event item conditionally, then publishes the SQS message. The Worker Lambda conditionally changes `queued` to `processing`, then uses `TransactWriteItems` for the order, items, payment, and completed event update.

```text
PK, SK, event_id, user_id, status, payment_method, cart_snapshot,
created_at, processing_started_at, completed_at, error_message, order_id
```

The worker must use `event_id` before creating order and payment rows. A completed or already-processing event is ignored on SQS redelivery. The SQS message contains the immutable `cart_snapshot` used for order creation.
