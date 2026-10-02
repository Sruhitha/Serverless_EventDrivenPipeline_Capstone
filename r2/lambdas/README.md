# R2 Lambda Boundaries

## submit_checkout

Responsibilities:

- Validate the checkout request and supplied cart snapshot.
- Persist the supplied cart snapshot in the checkout event.
- Create `event_id` and `checkout_events` row with `queued` status.
- Publish the event to SQS.
- Return `202 Accepted` with `event_id` and status.

Because R2 has no cart database, the request must include `user_id` and an immutable `cart_snapshot` containing `product_id`, `quantity`, and `unit_price` for each item.

## checkout_worker

Responsibilities:

- Read an SQS event.
- Claim the event idempotently.
- Create order, order items, and payment in DynamoDB.
- Commit the transaction.
- Mark the event `completed` or `failed`.
- Allow SQS retry and dead-letter behavior.

## checkout_status

Responsibilities:

- Read a `checkout_events` row by `event_id`.
- Return `queued`, `processing`, `completed`, or `failed`.
- Include timestamps needed for end-to-end latency calculation.
