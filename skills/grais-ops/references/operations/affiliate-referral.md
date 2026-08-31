# Affiliate and Referral Operations

Load this reference for affiliate configuration, verification, or incidents
spanning the referral provider, Stripe, DNS, and website checkout attribution.

## Authority surfaces

Follow one concrete test path end to end:

- referral link or coupon and expected partner;
- partner portal configuration, analytics, and integration logs;
- Stripe object mode, metadata, and billing outcome;
- website checkout/reward handoff code or deployed evidence; and
- DNS state only when a partner portal domain is involved.

## Gates

1. Portal: partner flow and approval state match policy.
2. Attribution: the referral creates the expected lead/customer activity.
3. Billing: Stripe uses the intended mode and metadata linkage.
4. Reward: the expected reward exists with the correct status and amount.
5. Domain/mode: DNS is verified and provider test/live modes agree.

A page click is not proof of downstream attribution or reward. Stop at the
first failed gate and name the owning boundary: provider configuration,
Stripe, DNS, or website code. Provider, billing, DNS, and repo mutations need
explicit approval.
