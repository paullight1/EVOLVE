# Hotel operations — first functional increment

Install **Evolve Hotel Operations** (`evolveoperations`) from the authenticated
QloApps Modules and Services screen as a super administrator after the standard
Hotel Reservation System has been installed. Use the Hotel Reservation System →
Hotel Operations menu. Existing installs must copy the new module folder or
rebuild the Evolve Docker image before installing it. It is separate from the
branding module; the CLI branding configurator does not install admin tabs
because QloApps requires a logged-in employee for tab access initialization.

## Workflow

- Choose an active hotel granted to your profile and a business date; the
  current QloApps shop context and employee shop grants also restrict orders.
- Reception sees assigned overlapping stays awaiting check-in and checked-in
  stays due to depart on or before the selected date. Refunded bookings are
  excluded through QloApps' native refund subquery.
- Checkout creates a native QloApps booking-status history event. The board
  derives a turnover task from that event, without changing native booking data.
  Staff with edit access to the operations tab can start cleaning, mark cleaned,
  then confirm inspection. Each transition stores employee ID and database
  timestamp in an append-only table with one record per checkout/stage.
- A reverted checkout is not a current task. A new checkout event gets its own
  task. Inactive, occupied or superseded rooms cannot advance. Concurrent or
  repeated submissions cannot duplicate a stage or skip prerequisites.
- Completed tasks from the selected date and older unfinished tasks are visible.
  Current operational status is used even for historical dates; this is not an
  historical occupancy report. Checkout history, not a scheduled date, is the
  source of turnover tasks. Legacy bookings without checkout history require
  separate manual reconciliation. Upstream date fields and database timestamps
  must be configured in the property's timezone.
- Each panel has an explicit 200-row cap. Change the date or resolve older
  actionable tasks if a panel is truncated. The board does not show guest names,
  ID documents, contact information or financial amounts.

## Security and data

Grant the module tab's View/Edit rights only to appropriate employee profiles
and configure native hotel access. Read-only users cannot advance tasks; a POST
with the employee's native admin token is required. Operations never modifies
room availability, check-in/out, payments or invoices. Inspection is a task
record, **not** a booking or availability lock. It does not replace a property
operator's native room-release procedure. Do not deploy alongside a separate
housekeeping system without deciding which is authoritative.

The audit table `<prefix>evolve_turnover_event` is included in the normal database
backup and deliberately retained on module uninstall. Follow the property's
retention policy before removing it. No public endpoint or new guest data is
created. Preserve OSL source and attribution.

## Acceptance

The included native PHP/MariaDB fixture test covers SQL scope, arrivals,
departures, refunds, stage ordering, duplicate/replayed actions, cross-hotel
and cross-shop rejection, checkout reversal/re-checkout, occupied/inactive and
superseded rooms, result caps, audit preservation and invalid inputs. The
fixture uses the actual extension store, not a running QloApps instance.
The admin module and controller additionally need a live installation test:
install tab, grant restricted employee permissions, authenticate, check CSRF
failure, navigate the board, perform a real synthetic booking and checkout,
complete and inspect the task, test a second employee, and verify no native
booking/payment changes. Validate on mobile, backup/restore and actual room
availability before client rollout. Restaurant-to-folio, deposits, kitchen
inventory, room service and integrated financial reconciliation remain separate
development work.
