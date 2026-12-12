# Manual Verification of Unreferenced Payments

## When it applies
A payment arrives with a blank or unknown invoice reference (no invoice number
on the payment).

## How the system helps
The system compares the customer name and the amount with open invoices. If
exactly one invoice fits, the payment is linked provisionally and flagged
NEEDS REVIEW. If none or several fit, the payment stays unlinked.

## What a person must do
1. Check the bank narration or remittance advice for the invoice number.
2. Confirm the link with the customer if the evidence is unclear.
3. Never approve a link based on the customer name alone.