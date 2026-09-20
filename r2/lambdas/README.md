# R2 Lambda Boundaries

## submit_checkout

Responsibilities:

- Validate user and cart.
- Snapshot cart contents.
- Create `event_id` and `checkout_events` row with `queued` status.
- Publish the event to SQS.
- Return `202 Accepted` with `event_id` and status.

## checkout_worker

Responsibilities:

- Read an SQS event.
- Claim the event idempotently.
- Create order, order items, and payment.
- Clear the submitted cart state.
- Commit the transaction.
- Mark the event `completed` or `failed`.
- Allow SQS retry and dead-letter behavior.

## checkout_status

Responsibilities:

- Read a `checkout_events` row by `event_id`.
- Return `queued`, `processing`, `completed`, or `failed`.
- Include timestamps needed for end-to-end latency calculation.
