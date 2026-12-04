# Retail operations review — first functional increment

The original ERPNext POS remains the transaction system. This read-only extension
provides a manager's exception review at /app/evolve-retail-operations. It does
not introduce a second ledger, calculate statutory accounting, change stock,
initiate payments or bypass the POS closing process.

## Definitions and access

- A company must be visible through Frappe's permission-aware Company list and must
  be a leaf company. Manager roles (Sales Manager, Accounts Manager, Stock Manager,
  System Manager, or Administrator) can open the page. Each panel separately requires
  the corresponding native DocType read permissions. User permissions still apply.
- Sales count submitted POS Invoice documents (including consolidated originals)
  and submitted Sales Invoice documents created using POS, excluding generated
  consolidated invoices. Returns retain their signed grand total. Amounts use
  base_grand_total, in company currency, including tax but before cash rounding;
  this is **invoice activity**, not cash collected, a tax statement or GL revenue.
  Both document sources must be readable; the report will not silently omit one.
- Closing entries use their posting date. Each readable closing document is
  checked individually before reading its payment reconciliation children and
  field-level read permissions are applied. A discrepancy is a non-zero recorded
  difference on a successfully submitted close. Draft/queued/failed closes need
  review; their counted figures are not represented as reconciled. Amounts stay
  per closing entry/payment mode, never summed across unknown currencies.
- Open shifts are a separate current-state panel (not historical as-of results).
- Low stock is a current Bin snapshot for an explicitly selected accessible,
  enabled leaf warehouse in the selected company. It includes only recorded bins
  at/below the chosen threshold, including zero/negative balances. It is not
  an item reorder forecast, and items with no Bin are not included.
- Bounds: 31 calendar days; at most 10,000 visible invoices per source, 100 closing
  entries, 100 open shifts, 500 low-stock bins. Over-limit sales totals are withheld;
  over-limit lists are explicitly marked as partial. All displayed counts refer
  to records visible to the current user, not necessarily the entire company.

## Before client rollout

1. Create an isolated Frappe 16.63.1 / ERPNext 16.62.0 development site with
   Python 3.14 and the pinned dependencies. Install the new app and verify Page import.
2. Configure two companies, multiple POS profiles, cashier/manager users, restricted
   user permissions, two warehouses, and payment modes. Use only synthetic data.
3. Submit a cash/card sale, return, cancelled invoice, direct POS Sales Invoice,
   and consolidated POS Invoice. Check the totals against native source documents.
   Switch invoice mode; verify historical records remain visible without duplication.
4. Open two shifts, close one with exact counts, submit one with a shortage/overage,
   and exercise queued/failed close states. Verify date filtering and navigation.
5. Receive stock, sell stock, transfer stock and create a negative/zero/low balance
   in test data. Confirm the selected warehouse alone is shown.
6. Test stock-only and finance-only users, denied company/warehouse, direct API
   requests without manager role, restricted document access, and field-level
   permission changes. Verify no unauthorized records or amounts are returned.
7. Test invalid dates, empty data, over-limit response, rapid refresh, mobile layout,
   and failed requests. Confirm no invoice, stock or closing entry is mutated.
8. Separately validate receipts, payment providers, offline recovery, POS hardware,
   security, backup/restore and GL/stock reconciliation.

Offline tests exercise the actual aggregation and API contract against fixture
data and the imported schemas. They do not replace the live Bench acceptance above.
