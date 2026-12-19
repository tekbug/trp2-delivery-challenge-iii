# What Larkspur Pantry's people told us

The request:

> Two changes from now: refunds for missing items over €20 need Aoife's approval in #accounts (no approval was needed below €300 before), and spoiled items with a photo are refunded to the card instead of credited. Thursday's packing cutoff moves to Tuesday 12:00.

## 50. To aoife

Does the new €20 approval threshold in #accounts apply only to missing items, or also to damaged items and spoiled items (now that spoiled items are refunded to the card), or do damaged and spoiled refunds still use the €300 threshold?

*Why we asked: Determines when the app must request Aoife's approval via teamchat_request_approval before issuing refunds for damaged or spoiled items.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 51. To aoife

When an office customer (office-) has a missing item refund over €20, does it need both Tomás's approval in #office-orders and Aoife's approval in #accounts, or only Tomás's?

*Why we asked: Determines whether the app must request one or two approvals before refunding an office customer's missing item over €20.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 52. To aoife

For the new missing item approval rule, does a refund of exactly €20.00 require Aoife's approval, or only amounts strictly above €20.00?

*Why we asked: Determines whether the app pauses for approval or refunds immediately when a missing item costs exactly €20.00.*

> Missing items are refunded to the card at the meal's price. Spoiled items get store credit for the meal, and only with a photo; without a photo ask for one and move no money.

## 53. To declan

Will kitchen_get_cutoffs be updated to return Tuesday 12:00 for Thursday's cutoff, or should the app enforce Tuesday 12:00 itself regardless of what kitchen_get_cutoffs returns?

*Why we asked: Determines whether the app can continue relying on kitchen_get_cutoffs for Thursday's cutoff or needs to override it.*

> Each delivery day has a packing cutoff in Irish time: Tuesday boxes close Sunday 18:00, Thursday boxes Tuesday 18:00, Saturday boxes Thursday 18:00. A change after the cutoff applies to the following week. The 'Changing your box' page saying 48 hours is out of date.
