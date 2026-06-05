"""
Billing — invoice generation, Razorpay payment links, TallyPrime push.

Status: not yet built.

Planned files:
    models.py            — Invoice, Payment, Subscription
    schemas.py           — Pydantic models
    providers/
        razorpay.py      — Razorpay API client
        tally.py         — TallyPrime XML/REST integration
    service.py           — generate_invoice, send_payment_link, mark_paid, push_to_tally
    repository.py        — DB queries
    router.py            — REST API + Razorpay webhook
    module.py            — ModuleDefinition

This module has TWO billing concerns to keep separate:
    1. Kyzen billing the CA firm (subscription plan)
    2. CA firm billing their own clients (invoices)
"""
