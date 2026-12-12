# ReconMate Reconciliation Rules

These rules are the source of truth for the matching engine. Python applies
them exactly; the AI only explains the results.

## Settings
- **Rounding tolerance:** ₹1
- **Mismatch limit:** 10% of the invoice amount
- **Name similarity threshold:** 85 out of 100 (used only when a payment has no usable invoice reference)

## Order of processing
1. Link each payment to an invoice (Rules 6 and 7).
2. Remove duplicate payments (Rule 5).
3. Add up the remaining payments for each invoice and give it a status (Rules 1 to 4).

---

## Rule 1: MATCHED
**When:** After duplicates are removed, the total paid for an invoice equals
the invoice amount, give or take ₹1.
**Status:** MATCHED
**Recorded:** invoice ID, payment IDs, amount paid.
**Example:** INV-1002 is for 18,500.00 and PAY-5002 paid 18,500.00. The
difference is 0, so it is MATCHED.

## Rule 2: UNPAID
**When:** No payment is linked to the invoice, so the total paid is 0.
**Status:** UNPAID
**Recorded:** invoice ID, invoice amount, amount due.
**Example:** INV-1005 is for 15,000.00 and no payment points to it, so it is UNPAID.

## Rule 3: PARTIAL
**When:** The total paid is more than 0 but less than the invoice amount, and the
shortfall is **more than 10%** of the invoice amount.
**Status:** PARTIAL
**Recorded:** invoice ID, payment IDs, amount paid, amount still due.
**Example:** INV-1006 is for 30,000.00 and PAY-5005 paid 20,000.00. The shortfall
is 10,000.00, which is 33% of the invoice, so it is PARTIAL.

## Rule 4: MISMATCH
**When:** Either of these:
- the total paid is less than the invoice amount and the shortfall is
  **10% or less** of the invoice amount (but more than ₹1), or
- the total paid is **more** than the invoice amount (more than ₹1 above it).
**Status:** MISMATCH
**Recorded:** invoice ID, payment IDs, invoice amount, amount paid, difference.
**Example:** INV-1007 is for 12,500.00 and PAY-5006 paid 12,050.00. The shortfall
is 450.00, which is 3.6%, so it is MISMATCH.

## Rule 5: DUPLICATE PAYMENT
**When:** Two or more payments point to the same invoice with the same amount.
The earliest payment date is kept. Each later one is a duplicate and is left out
of the total in Rules 1 to 4.
**Status:** DUPLICATE (on the extra payment). The invoice itself is judged on the
remaining payments.
**Recorded:** the kept payment ID, the duplicate payment ID, the amount.
**Example:** INV-1008 was paid by PAY-5007 and PAY-5008, both 22,000.00.
PAY-5007 is kept, PAY-5008 is a DUPLICATE, and INV-1008 is MATCHED.

## Rule 6: LINKING BY REFERENCE
**When:** A payment's invoice reference matches an invoice ID exactly.
**Result:** The payment is linked to that invoice. Customer names are not needed.
**Example:** PAY-5001 references INV-1001, so it is linked even though the name
differs ("ACME Limited" vs "Acme Ltd").

## Rule 7: MANUAL VERIFICATION
**When:** A payment has a blank reference, or a reference that matches no invoice.
The engine looks for one invoice whose customer name is similar (score 85 or
higher) **and** whose amount equals the payment. If it finds exactly one, the
payment is linked provisionally. If it finds none, or more than one, it stays
unlinked.
**Status:** NEEDS REVIEW. A person must confirm every payment handled by this rule.
**Recorded:** payment ID, the candidate invoice ID(s), the name similarity score.
**Example:** PAY-5009 has no reference, but "Indus Construction" is close to
"Indus Constructions" and 8,750.00 equals INV-1009. It is linked provisionally to
INV-1009 and flagged NEEDS REVIEW.