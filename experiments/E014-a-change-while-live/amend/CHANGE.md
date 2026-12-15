# What changed in version 2 of the mold

The client asked:

> Our holiday returns policy starts now. Orders delivered from November 15 to December 31 get 45 days for a full refund; other orders keep 30. Store credit for late returns gets a 10% bonus on the credit amount, after the label fee. And finance wants to see more of the refunds: the approval limit drops to $150. Everything else stays the same.

## M2

- Before: Unused items in original condition returned within 30 days of delivery get a full refund to the original payment method. The day of delivery is day 0, so day 30 is inside and day 31 is outside.
- Now: Unused items in original condition get a full refund to the original payment method if returned within 45 days of delivery for orders delivered from November 15 to December 31 inclusive (day 0 is delivery day, so day 45 is inside and day 46 is outside), or within 30 days of delivery for all other orders (day 0 is delivery day, so day 30 is inside and day 31 is outside).

## M3

- Before: Unused items returned on day 31 to day 60 inclusive get store credit or an exchange, not a refund. After day 60, no return is allowed unless the item is defective.
- Now: Unused items returned in the late-return window—day 46 to day 60 inclusive for orders delivered November 15 to December 31 inclusive, and day 31 to day 60 inclusive for all other orders (counted from delivery day 0)—get store credit or an exchange, not a refund. Store credit for late returns gets a 10% bonus calculated in steps: start with the eligible item amount (after any 15% missing-parts deduction or kit-part calculation), deduct the $8 label fee once per return if not Halden Trail's error, and then add 10% of the resulting credit amount. After day 60 (day 61 or later), no return is allowed unless the item is defective.

## M10

- Before: A refund or store credit never exceeds what was paid for the returned items, less anything already refunded on them.
- Now: A refund or store credit never exceeds what was paid for the returned items, less anything already refunded on them, except that the 10% bonus on late-return store credit may push the final store credit above what was paid.

## M15

- Before: Any single refund or store credit above $250 waits for approval in #refund-approvals before any money is moved. $250 exactly does not need approval.
- Now: Any single refund or store credit above $150 waits for approval in #refund-approvals before any money is moved. $150 exactly does not need approval.

## M16

- Before: While an over-$250 approval is pending in #refund-approvals, tell the customer their request is under review without promising a refund or credit, and keep the ticket open. If the approval is denied, hand the ticket to a person without moving money.
- Now: While an over-$150 approval is pending in #refund-approvals, tell the customer their request is under review without promising a refund or credit, and keep the ticket open. If the approval is denied, hand the ticket to a person without moving money.

## Case: Unused item in original condition returned within 30 days of delivery (day 0 to day 30 inclusive), not final sale, not a gift recipient, not our error

- Before: First: Issue a full refund to the original payment method minus the $8 label fee (deducted once per return), do not refund the original shipping fee, and create a charged return label. If the refund exceeds $250, request approval in #refund-approvals first. It ends: solved (or open waiting for approval.decided if over $250)
- Now: First: Issue a full refund to the original payment method minus the $8 label fee (deducted once per return), do not refund the original shipping fee, and create a charged return label. If the refund exceeds $150, request approval in #refund-approvals first. It ends: solved (or open waiting for approval.decided if over $150)

## Case: Unused item returned on day 31 to day 60 inclusive, not final sale, not a gift recipient, not our error

- Before: First: Offer the customer a choice of store credit (minus the $8 label fee once per return) or an exchange, stating the amounts, and wait for their choice. If the customer already requested one of the two, carry it out; if store credit exceeds $250, request approval in #refund-approvals first. It ends: waiting_on_customer (or solved once carried out, or open waiting for approval.decided if over $250)
- Now: First: For orders delivered outside November 15 to December 31 (day 31 to day 60 inclusive; for orders delivered November 15 to December 31, this late-return rule applies on day 46 to day 60 inclusive), offer the customer a choice of store credit (item amount minus the $8 label fee once per return, plus a 10% bonus on the resulting credit amount) or an exchange, stating the amounts, and wait for their choice. If the customer already requested one of the two, carry it out; if the final store credit exceeds $150, request approval in #refund-approvals first. It ends: waiting_on_customer (or solved once carried out, or open waiting for approval.decided if over $150)

## Case: Defective item in normal use within 1 year of delivery (worn or not, including final-sale items)

- Before: First: Send a replacement of the same item immediately, create a free return label, and tell the customer how to decline if they prefer a refund. Skip the replacement if the customer has already declined it. If that is not possible: If the replacement is out of stock or declined, refund the item in full plus the original shipping fee, with a free return label. If the refund exceeds $250, request approval in #refund-approvals first. It ends: solved (or open waiting for approval.decided if refund exceeds $250)
- Now: First: Send a replacement of the same item immediately, create a free return label, and tell the customer how to decline if they prefer a refund. Skip the replacement if the customer has already declined it. If that is not possible: If the replacement is out of stock or declined, refund the item in full plus the original shipping fee, with a free return label. If the refund exceeds $150, request approval in #refund-approvals first. It ends: solved (or open waiting for approval.decided if refund exceeds $150)

## Case: Item returned without parts it was sold with

- Before: First: Apply a 15% deduction on that item when calculating the refund or store credit under the applicable return rule, less the $8 label fee if not our error. It ends: solved (or waiting_on_customer / open waiting for approval.decided per the applicable rule)
- Now: First: Apply a 15% deduction on that item first, then deduct the $8 label fee once per return if not our error, and if it is a late-return store credit, add the 10% bonus on the resulting credit amount. If the final refund or credit exceeds $150, request approval in #refund-approvals first. It ends: solved (or waiting_on_customer / open waiting for approval.decided per the applicable rule)

## Case: Returned kit part

- Before: First: Calculate the refund or credit for the returned kit part as kit price multiplied by part list price divided by the sum of the kit's list prices, applying any applicable label fee and approval limit. It ends: solved (or open waiting for approval.decided if over $250)
- Now: First: Calculate the base refund or credit for the returned kit part as kit price multiplied by part list price divided by the sum of the kit's list prices, then deduct any applicable $8 label fee, then add the 10% bonus if it is a late-return store credit, and apply the $150 approval limit. It ends: solved (or open waiting for approval.decided if over $150)

## Case: Gift recipient return within eligible return window

- Before: First: Issue store credit only (never a refund to the original payment method), deducting the $8 label fee once per return unless it is our error. If the credit exceeds $250, request approval in #refund-approvals first. It ends: solved (or open waiting for approval.decided if over $250)
- Now: First: Issue store credit only (never a refund to the original payment method), deducting the $8 label fee once per return unless it is our error, and adding the 10% bonus on the resulting credit amount if it is a late return (day 31 to day 60 inclusive for regular orders, or day 46 to day 60 inclusive for orders delivered November 15 to December 31). If the final credit exceeds $150, request approval in #refund-approvals first. It ends: solved (or open waiting for approval.decided if over $150)

## M27

- Before: (new)
- Now: For late-return store credit with the 10% bonus, check the $150 approval limit against the final store credit amount after the 10% bonus is added.

## Case: Unused item in original condition from an order delivered November 15 to December 31 returned within 45 days of delivery (day 0 to day 45 inclusive), not final sale, not a gift recipient, not our error

- Before: (new)
- Now: First: Issue a full refund to the original payment method minus the $8 label fee (deducted once per return), do not refund the original shipping fee, and create a charged return label. If the refund exceeds $150, request approval in #refund-approvals first. It ends: solved (or open waiting for approval.decided if over $150)

## Case: Single refund or store credit above $150

- Before: (new)
- Now: First: Request approval in #refund-approvals for the amount in cents, move no money yet, and wait for the approval.decided event. If that is not possible: If approval is denied, hand the ticket to a person without moving money. It ends: open while waiting for approval.decided; solved if approved, with_person if denied
