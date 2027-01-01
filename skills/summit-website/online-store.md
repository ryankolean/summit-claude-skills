# Online store

Every client store starts from one of the setups below, not a fresh decision. Read at 3 Decide to
pick the setup and again at 8 Launch for the checks. Provider prices change: never quote them, link
the provider's pricing page ([Shopify](https://www.shopify.com/pricing),
[Stripe](https://stripe.com/pricing), [Square](https://squareup.com/us/en/pricing)). Provider
screens change too: where this file says "confirm in the provider's docs", do that before promising it.

## Choose the setup

Ask in this order. The first yes wins.

1. Does the client already use Square in person and want one place for sales? Use **Square's own
   payment links or online store**. The client builds it in their Square account and we link to it
   from the site. No Summit setup; which Square tool fits: confirm in Square's docs.
2. Do they need live stock counts, shipping labels, staff logins, or more than about 50 products?
   Use **Shopify behind the site**.
3. Do buyers need to put several different items in one cart? Use **small shop with a cart**.
4. Anything else (a few items, deposits, subscriptions, pre-orders): use **pay links**.

A custom store is only for something none of these can do, and it is quoted separately. Record the
answer and the reason in `decisions/design-doc.md`.

## Rules (every setup)

- The client opens and owns the account and enters their own bank and tax details. We never create
  the account, sit in on bank entry, or hold their login.
- Ryan is added with Stripe's Developer role or as a Shopify collaborator, nothing higher. Stripe's
  Developer role can create API keys and cannot invite team members, change the account owner, or
  add and edit the account's bank details
  ([Stripe user roles](https://docs.stripe.com/get-started/account/teams/roles)).
- Card details are only typed on the provider's hosted page. Our pages never render a card field.
- No key ever sits in a site repo. Keys live in the host's environment settings or Worker secrets.
- The client registers for, files and pays sales tax. Tax collection stays off until they have a
  registration. Point them to their accountant; we do not advise on where they owe tax.

## Stop and ask Ryan

Before promising anything if the store sells: alcohol, tobacco, CBD, weapons, supplements or
medicine, food shipped across state lines, or digital goods sold abroad.

## Shopify behind the site

**Who it suits:** live stock counts, shipping labels, staff logins, or more than about 50 products.
Basic plan, Storefront Web Components on our pages, checkout on Shopify. Check the pricing page to
see that Basic covers the staff logins and shipping features this client needs.

**Account owner:** the client. Ryan works as a collaborator.

**Steps:**
1. Trial and plan: the client starts a free trial at shopify.com with their own email, then picks
   Basic under Settings > Plan. Choosing a paid plan is what activates checkout. Work done in the
   trial carries over ([free trial](https://help.shopify.com/en/manual/intro-to-shopify/pricing-plans/free-trial)).
2. Money: the client sets up the payment provider and enters business and bank details themselves.
3. Collaborator access: the client opens Settings > Users (or Users & permissions) > Security and
   copies the 4-digit collaborator request code. Ryan sends a collaborator request from his Shopify
   Partner account with that code. The client opens the request under Settings > Users > Requests,
   reviews the role and clicks Accept request. Collaborators do not count toward the user limit,
   access expires after 90 days without a login, and removal is permanent
   ([collaborator accounts](https://help.shopify.com/en/manual/your-account/users/security/collaborator-accounts)).
4. Products: title, photos, price, variants, weight and tracked inventory for each item.
5. Shipping: Settings > Shipping and delivery. Each profile needs zones and rates; a buyer outside
   every zone is told no rate is available
   ([shipping rates](https://help.shopify.com/en/manual/fulfillment/setup/shipping-rates/setting-up-shipping-rates)).
6. Tax: leave collection off until the client has a registration, then the client turns it on for
   the places they are registered. Shopify does not remit sales tax unless the store is enrolled in
   its managed filing ([US taxes](https://help.shopify.com/en/manual/taxes/us/us-tax-set-up)).
7. Policies: Settings > Policies. Return and refund, privacy, terms of service, shipping and contact
   information. Saved policies are linked in the checkout footer
   ([store policies](https://help.shopify.com/en/manual/checkout-settings/refund-privacy-tos)).
   Link the same pages from our footer.
8. Embedding: load `https://cdn.shopify.com/storefront/web-components.js`, wrap the shop markup in
   `<shopify-store store-domain="...">`, and use `<shopify-context>`, `<shopify-data>`,
   `<shopify-money>`, `<shopify-media>`, `<shopify-variant-selector>` and `<shopify-cart>`. The buy
   button sends the buyer to checkout on Shopify. No access token is needed; a public access token
   from the Headless channel is only for inventory counts or custom product data, and it goes in
   the host's environment, not the repo
   ([getting started](https://shopify.dev/docs/api/storefront-web-components/getting-started),
   [overview](https://shopify.dev/docs/storefronts/headless/additional-sdks/web-components)). The
   older library, [Buy Button JS](https://shopify.dev/docs/storefronts/headless/additional-sdks/buy-button),
   still works on sites that have it, but Shopify recommends Storefront Web Components for all
   sites: do not start a new site on Buy Button JS. Shopify support does not cover the components.
9. Test order: the client turns on Shopify Payments test mode (Settings > Payments > Manage > Enable
   test mode) or tests one checkout session, places an order from our page, then turns test mode
   off. Then one real order, cancelled and refunded by the owner; processor fees may apply
   ([test orders](https://help.shopify.com/en/manual/checkout-settings/test-orders)).

**What the client manages:** products, stock, orders, refunds, shipping, staff, policies, taxes, plan.

**What it does not cover:** a cart or checkout on our domain, or Summit handling orders.

## Small shop with a cart

**Who it suits:** buyers put several different items in one cart and no Shopify reason applies.

**Account owner:** the client, on their own Stripe account. Ryan has the Developer role.

**Steps:**
1. Confirm `@summit/shop` and the checkout Worker are released. Both must exist before this setup
   is offered; if they do not, offer pay links or Shopify.
2. The client opens the Stripe account, enters bank and tax details, and invites Ryan as Developer.
3. Add products and prices in a Stripe sandbox first, then in live mode. Sandbox and live objects
   are separate ([API keys](https://docs.stripe.com/keys)).
4. Add `@summit/shop` to the site and deploy the checkout Worker. The Worker holds the secret key
   as a Worker secret and sends the buyer to Stripe's hosted page to pay.
5. Tax: off until the client has a registration. Stripe Tax returns zero tax where no registration
   is added ([Stripe Tax setup](https://docs.stripe.com/tax/set-up)).
6. Place a sandbox order, then switch every key to live and run "Before launch".

**What the client manages:** products, prices, orders, refunds, shipping, taxes, the Stripe account.

**What it does not cover:** live stock counts, shipping labels, staff logins, large catalogs.

## Pay links

**Who it suits:** a few items, deposits, subscriptions, pre-orders. One thing bought at a time.

**Account owner:** the client, on their own Stripe account. Ryan has the Developer role.

**Steps:**
1. Confirm the pay links template is released. It must exist before this setup is offered.
2. The client opens the Stripe account, enters bank and tax details, and invites Ryan as Developer.
3. Create one payment link per item in the Dashboard. Each is a Stripe-hosted page, can sell a
   product or a subscription, and can limit the number of purchases
   ([Payment Links](https://docs.stripe.com/payment-links)).
4. Put the live links in the site content through the template. Sandbox links never ship.
5. Tax: off until the client has a registration, as above.
6. Run "Before launch".

**What the client manages:** links, prices, limits, refunds, receipts, taxes, the Stripe account.

**What it does not cover:** a cart, stock beyond a per-link limit, weight-based shipping, staff logins.

## Before launch

Every line passes, for every setup, before 8 Launch step 6. `<out>` is the build output.

- [ ] Live mode is on: provider test mode off, live products, live links, live keys in the host.
- [ ] No test links or test keys in the built site: `grep -rnE "(pk|sk|rk)_test_" <out>` prints
      nothing, no link is a sandbox link, and `git grep -nE "(sk|rk)_(live|test)_"` prints nothing.
- [ ] One real order placed and refunded by the owner, on their own card, from the live site.
- [ ] The order email arrives for the buyer and for the owner.
- [ ] Refund, shipping, privacy and contact pages are linked from the site and from checkout.
- [ ] A sold-out item cannot be bought: set stock or the purchase limit to zero and try.
- [ ] The site's content security policy allows only what the setup needs. Shopify: the components
      script from `cdn.shopify.com`, plus only the hosts the console shows it calls. Stripe: nothing
      on pages that only link out. Load the preview with the policy on and add nothing else.
- [ ] Tax collection matches the client's registrations, or is off.
- [ ] Ryan's access is still Developer or collaborator, and no Summit login owns anything.
