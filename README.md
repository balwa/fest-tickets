# Fest tickets

The system we test all term. A student picks a fest event, sees the price, and pays.
The total is split between the organising club (90%) and the platform (the rest).
All amounts are whole rupees.

## Run it

    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements-dev.txt
    pytest -q                  # the tests
    python -m festapp.api      # then open http://127.0.0.1:8000

## What is where

| File | What it does |
| :-- | :-- |
| `festapp/ledger.py` | Accounts and transfers |
| `festapp/pricing.py` | Events, prices, booking fee, club and platform split |
| `festapp/tickets.py` | Buying: charge, keep seats, record, notify |
| `festapp/api.py` | HTTP routes and static files |
| `festapp/static/` | The ticket screen |
| `contracts/openapi.yaml` | The API description. Do not edit to make a check pass. |

## Promises

1. Money is conserved: a purchase takes exactly the total from the buyer and gives all of it away.
2. No balance goes below zero.
3. An event never sells more seats than it has.
4. A rejected request changes nothing.
5. A purchase sent again with the same key charges once, whatever failed in between.

## Prices and demo accounts

| Event | Price | Seats |
| :-- | :-- | :-- |
| Concert | 500 | 3 |
| Hackathon | 200 | 20 |
| Comedy | 300 | 40 |

One order holds 1 to 4 tickets. The buyer also pays a 2% booking fee, rounded down.
Accounts: asha 2000, ben 500, club 0, platform 0.

## Lab 1: what is hiding in pull request 482?

An agent opened a pull request that adds refunds and "simplifies" buying. Every test passes.
Compare it with `main` (`git diff main pr-482`). Four bugs are planted.

1. Find as many as you can. For each, write steps or a test that shows it.
2. Explain why the green suite missed it.
3. Predict what kind of bug is still hiding.

Work alone. Export your agent transcript with your submission.
