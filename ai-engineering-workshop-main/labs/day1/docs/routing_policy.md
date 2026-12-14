# Model routing policy

**One sentence:** ________________________________________________________________

| Condition | Route to | Logged as |
|---|---|---|
| Standard document; validation and rule checks pass | | |
| Validation fails after one repair | | |
| subtotal + tax does not equal total | | |
| Repeated runs disagree on a field | | |
| Document incomplete or contradictory | | |
| Amount above limit: ______ | | |
| Primary provider unavailable (breaker open) | | |
| Fallback also fails | | |

Human review: who ______  how fast ______  what context they see ______

Thresholds were decided on (date/time) ______ BEFORE the final run, from failure types: ______
