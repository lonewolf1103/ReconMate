# Expected Results (answer key for the sample data)

The engine, run on `invoices.csv` and `payments.csv` with the rules in
`docs/reconciliation_rules.md`, must produce exactly these results.

## Per invoice

| Invoice  | Linked payments        | Paid      | Status   | Note |
|----------|------------------------|-----------|----------|------|
| INV-1001 | PAY-5001               | 25,000.00 | MATCHED  | Name differs (Acme Ltd vs ACME Limited), linked by reference |
| INV-1002 | PAY-5002               | 18,500.00 | MATCHED  | |
| INV-1003 | PAY-5003               |  9,200.00 | MATCHED  | |
| INV-1004 | PAY-5004               | 42,000.00 | MATCHED  | Name differs (Pvt Ltd added), linked by reference |
| INV-1005 | none                   |      0.00 | UNPAID   | 15,000.00 due |
| INV-1006 | PAY-5005               | 20,000.00 | PARTIAL  | 10,000.00 still due (33% short) |
| INV-1007 | PAY-5006               | 12,050.00 | MISMATCH | 450.00 short (3.6%) |
| INV-1008 | PAY-5007 (PAY-5008 duplicate) | 22,000.00 | MATCHED | PAY-5008 left out of the total |
| INV-1009 | PAY-5009 (provisional) |  8,750.00 | MATCHED  | Linked by name and amount, flagged NEEDS REVIEW |

## Per payment flags

| Payment  | Flag          | Reason |
|----------|---------------|--------|
| PAY-5008 | DUPLICATE     | Same invoice and amount as PAY-5007 |
| PAY-5009 | NEEDS REVIEW  | No invoice reference; linked by name similarity and amount |

## Summary counts
- Invoices: 6 MATCHED (one with a review flag), 1 UNPAID, 1 PARTIAL, 1 MISMATCH
- Payments: 1 DUPLICATE, 1 NEEDS REVIEW