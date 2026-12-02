---
title: GoDaddy Makes Turning Off Auto-Renew Harder Than Turning It On
slug: godaddy-auto-renew-harder-to-turn-off-than-on
date: 2026-12-01
summary: Turning auto-renew on in GoDaddy is one prominent click. Turning it off took me six clicks, three modals, a forced survey, and a retention offer — with the black primary button always saying the opposite of what I wanted. How to do it anyway, and where to report it.
tags: [godaddy, subscriptions, auto-renew, dark-patterns, consumer-rights]
pinned: false
---

Turning auto-renew on in GoDaddy is one click. Turning it off took me six clicks, three pop-ups, a forced survey, and a sales pitch — and at every step the big black button said the opposite of what I was trying to do.

This is practitioner advice, not legal advice, and not a sponsored post. There are no affiliate links here. The steps below are the ones I checked on December 1, 2026, for a Microsoft 365 mailbox bought through GoDaddy. Names, email addresses, and the business domain have been removed — the flow is the story, not the account. If a label has moved since then, search Renewals & Billing for its name.

## TL;DR

- **Turn on:** one prominent black **Turn On Auto-Renew** button on the Renewals & Billing page. No reason, no survey, no confirmation.
- **Turn off:** expand the subscription, find the small grey **Cancel Plan** text link, pick a reason in a forced survey, get past a "Save when you stay" retention offer, then confirm. Six clicks minimum.
- **The trick:** at every step the solid black primary button is **Keep Plan** or **View Pricing and Renew**. "Continue to Cancel" / "Confirm Cancel" are pale outline buttons.
- **It does not delete your mailbox today.** Turning off auto-renew means it keeps working until the date shown, then it ends unless you manually renew.
- **Report it:** FTC at ReportFraud.ftc.gov, your state attorney general's consumer protection office, and the BBB. A copy-paste complaint is at the bottom of this post.

## What turning it on looks like

On the Renewals & Billing page there is a large banner at the top:

> "Stay protected with Auto-Renew — Never worry about losing access to your products — keep them active automatically."
> **[Turn On Auto-Renew]**

One click. That is the whole flow.

![The Turn On Auto-Renew banner on GoDaddy's Renewals & Billing page — one prominent black button, no survey, no confirmation](/static/images/godaddy-auto-renew/01-turn-on-banner.png)

*Screenshots in this post are cropped and redacted — email addresses and account-holder names removed.*

## What turning it off looks like

1. **Renewals & Billing > find the subscription.** Mine showed a renewal date a year out.
2. **Expand the subscription row.** This reveals **Edit Plan | Manage Payment | Cancel Plan** in small grey text at the bottom right. "Cancel Plan" is not a button — it is a text link, and it is GoDaddy's wording for turning off auto-renew.

![The expanded subscription — Cancel Plan is a small grey text link at the bottom right, next to Edit Plan and Manage Payment](/static/images/godaddy-auto-renew/02-cancel-plan-link.png)

3. **Click Cancel Plan.** Modal 1: "Before you cancel this renewal, let us know how we can do better." You must pick a primary reason before you can continue — "Continue to Cancel" is greyed out until you do. "Keep Plan" is the solid black button; "Continue to Cancel" is a pale outline button.

![The forced survey modal — you must pick a reason before Continue to Cancel becomes clickable, and Keep Plan is the black primary button](/static/images/godaddy-auto-renew/03-forced-survey-modal.png)

4. **Click Continue to Cancel.** Modal 2: "SPECIAL RENEWAL OFFER — Save when you stay — Get special pricing when you renew today." Buttons: **View Pricing and Renew** (solid black) vs **Continue to Cancel** (outline).

![The retention offer — View Pricing and Renew is the black primary button, Continue to Cancel is the outline button](/static/images/godaddy-auto-renew/04-retention-offer.png)

5. **Click Continue to Cancel again.** Modal 3: "Confirm your cancellation", with a warning triangle: you will lose access and any saved data if payment is not received by the date shown, and "Click here to delete your subscription and all saved data now."
   - That "Click here" link is a *delete-now* action, buried in warning text. It is not the same as turning off auto-renew. Do not click it unless you want the mailbox gone immediately.
   - Buttons, again: **Keep Plan** (solid black) vs **Confirm Cancel** (outline).

![The Confirm your cancellation modal — email address redacted, Keep Plan is black, Confirm Cancel is outline, and the boxed Click here link deletes the subscription now](/static/images/godaddy-auto-renew/05-confirm-cancellation.png)
6. **Click Confirm Cancel.** A toast confirms "Auto-Renew Turned Off — Your product(s) will cancel at the end of the current term."
7. **Close the feedback modal** that opens afterwards asking for the single most important improvement.

The subscription then reads "CANCELS [date]" instead of "RENEWS [date]", the auto-renew toggle is off, and the link that was "Cancel Plan" has become **Delete**.

![The final state — Auto-Renew toggle off, on a pink background](/static/images/godaddy-auto-renew/06-auto-renew-off.png)

| | Turn ON | Turn OFF |
|---|---|---|
| Clicks | 1 | 6+ |
| Screens / modals | 0 | 3, plus a feedback modal |
| Must give a reason? | No | Yes, forced survey |
| Retention offer in the way? | No | Yes, "Save when you stay" |
| Primary (black) button is… | The action you want | "Keep Plan" / "View Pricing and Renew" — the opposite |
| Wording | "Stay protected" | "Cancel Plan", then "Confirm your cancellation", then "Delete" — three labels for one action |
| Opt-out at purchase? | No — there is no auto-renew checkbox at checkout | — |

## How to turn it off anyway

GoDaddy's own help says the same thing in plainer language: if you do not want a product to automatically renew, you can cancel its subscription at any time and use the product until the end of the subscription, and you will not be charged on the next billing date. If you change your mind, you can manually renew.

1. Go to your Renewals & Billing page and select **Manage Subscriptions**.
2. In the Subscriptions list, select the product, then select **Cancel Plan**.
3. Pick a reason, then select **Continue to Cancel**.
4. Get past the retention offer by selecting **Continue to Cancel** again.
5. On **Confirm your cancellation**, check the date shown, then select **Confirm Cancel**.

Two warnings from doing this for real:

- **It is per-subscription, not per-mailbox.** If several mailboxes share one subscription, turning off auto-renew on that subscription turns it off for all of them. Only do it on the subscription you actually want to let lapse.
- **Do not confuse "Cancel Plan" with "Delete".** Cancel Plan / Confirm Cancel turns off auto-renew and lets the product run to its expiry date. Delete removes it now.

## Why this matters beyond GoDaddy

This pattern has a name: cancellation asymmetry — signing up (or opting in) is easy, cancelling (or opting out) is hard. Regulators have been chasing it for years, and the law is in an awkward middle state right now, which is worth stating plainly:

- The FTC's 2024 Click-to-Cancel Rule, which would have required cancellation to be at least as easy as sign-up, was vacated in full by the Eighth Circuit on July 8, 2025, on procedural grounds, before its main provisions took effect. It is *not* currently in effect.
- The FTC still enforces the same conduct under Section 5 of the FTC Act and the Restore Online Shoppers' Confidence Act (ROSCA), and in March 2026 it opened a new rulemaking to revive click-to-cancel. No new rule exists yet.
- State law is where the teeth currently are. In Virginia, where I am, the automatic-renewal law (Va. Code §§ 59.1-207.45–207.49) requires a cancellation method at least as easy to use as the way you signed up, with amendments adding cancellation-symmetry rules effective July 1, 2026. Roughly 30 states now have their own automatic-renewal laws, some stricter than the vacated federal rule. Check your own state's law before citing it — I am not a lawyer.

That is why reporting still matters even though the federal rule is gone: complaints are what build the pattern file for the next enforcement action or rulemaking.

## Where to report it

File in this order, and attach your screenshots to each one. Use the same short description everywhere so the pattern is easy to match across databases.

### 1. FTC — ReportFraud.ftc.gov

The federal complaint database (Consumer Sentinel). The FTC does not usually resolve one person's complaint, but it builds the pattern file that drives enforcement. Report it as a deceptive / unfair subscription practice — auto-renewal cancellation harder than enrolment, forced survey, retention offer.

### 2. Your state attorney general — consumer protection

This is the one most likely to mediate or investigate for you. Search "[your state] attorney general consumer complaint". In Virginia, that is the Office of the Attorney General, Consumer Protection Section, via oag.state.va.us, hotline 804-786-2042.

### 3. Better Business Bureau — bbb.org

Not a regulator. GoDaddy usually replies, and the complaint is public, so it helps other customers see the pattern. Do not put anyone else's email address in the public BBB narrative — describe the product and the flow, and keep identifiers to what GoDaddy needs to find the account.

What to expect: none of these usually fixes one account on the spot. The AG may mediate; the FTC builds a case file; the BBB gets you a company reply. If GoDaddy already charged you after you tried to cancel, that is also a card dispute with your bank — a separate step, not just a complaint.

## Copy-paste complaint

Adapt the brackets. Do not include anyone else's email address in a public version of this.

> On [date], I turned off auto-renew for a GoDaddy Microsoft 365 mailbox and documented every screen — see attached screenshots.
>
> Turning auto-renew ON is one click on a prominent "Turn On Auto-Renew" button on the Renewals & Billing page. Turning it OFF took at least six clicks across three modals: (1) expand the subscription to find the small "Cancel Plan" text link, (2) a forced survey "Before you cancel this renewal, let us know how we can do better" — Continue to Cancel is disabled until a reason is picked, (3) a "SPECIAL RENEWAL OFFER — Save when you stay" retention screen, and (4) a "Confirm your cancellation" screen with a warning about losing data. At every step the solid black primary button was "Keep Plan" / "View Pricing and Renew" — the opposite of the action I was trying to take — while "Continue to Cancel" / "Confirm Cancel" were pale outline buttons. There is no auto-renew opt-out checkbox at purchase.
>
> The subscription now correctly shows "CANCELS [date]" and "Auto-Renew Turned Off." I am not seeking a refund for this mailbox. I am reporting that cancellation is materially harder than enrolment.
>
> Request: investigate the flow, and require GoDaddy to (a) offer an auto-renew opt-out at purchase, and (b) make turning auto-renew off as easy as turning it on.

## What I did not publish

I documented this with full screenshots, but I am not publishing those screenshots as-is, and I would not recommend you publish yours as-is either. Mine show a third person's work email address and the account holder's name. That is useful evidence for a regulator, who needs the real account to investigate — it is not something to post publicly, where an email address can be harvested for spam and phishing.

If you publish your own version: redact email addresses and account-holder names, crop screenshots to just the modal and its buttons, and replace the domain with something like `mailbox@business-domain.example`. If the account is not yours — a boss's, a client's, an employer's — get their okay before publishing anything about it, even redacted.

## Checklist

- [ ] Turn off auto-renew on the right subscription only — check the expiry date on the Confirm screen before you click Confirm Cancel
- [ ] Screenshot every step, including the final "CANCELS [date]" / "Auto-Renew Turned Off" state
- [ ] FTC — ReportFraud.ftc.gov — attach screenshots
- [ ] State attorney general — consumer protection complaint — attach screenshots
- [ ] BBB — bbb.org, File a Complaint — GoDaddy — redacted version only
- [ ] Keep the confirmation / reference number from each filing
- [ ] Set a calendar reminder before the expiry date if you might want to manually renew
