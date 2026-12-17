---
title: GoDaddy Makes Turning Off Auto-Renew Harder Than Turning It On
slug: godaddy-auto-renew-harder-to-turn-off-than-on
date: 2026-12-01
summary: Turning auto-renew on in GoDaddy is one prominent click. Turning it off took me six clicks, three modals, a forced survey, and a retention offer — with the black primary button always saying the opposite of what I wanted. How to do it anyway, and where to report it.
tags: [godaddy, subscriptions, auto-renew, dark-patterns, consumer-rights]
image: /static/images/godaddy-auto-renew/01-turn-on-banner.png
pinned: false
---

Turning auto-renew on in GoDaddy is one click. Turning it off took me six clicks, three pop-ups, a forced survey, and a sales pitch — and at every step the big black button said the opposite of what I was trying to do.

> **Update, December 1, 2026:** I filed all three complaints below the same day I documented the flow — FTC, Virginia Attorney General, and BBB. The new "What filing is actually like" section below is what each form really asks, including the traps I hit in them.

> **Update, December 9, 2026:** GoDaddy responded through the BBB on December 8. It confirmed auto-renew is off, that no refund was sought, and that the subscription will cancel at the end of its term. It also said it was "unable to locate a GoDaddy account using the information provided" — even though the screenshots attached to the complaint identify the subscription. On the two things I actually asked for — an auto-renew opt-out at purchase, and turning it off as easily as turning it on — the response said only that the office "reviewed the feedback," with no commitment either way. I replied that I don't accept that as resolving the complaint and asked GoDaddy to state whether it will make either change. I'll update again when they answer.

> **Virginia law, in plain terms:** Va. Code §§ 59.1-207.45–207.49 requires a seller to give you a cancellation method at least as easy to use as the way you signed up, and the 2026 amendments (HB 1022 / SB 493, effective July 1, 2026) added cancellation-symmetry rules on top. One click to turn auto-renew on; six clicks, a forced survey, and a retention pitch to turn it off is the opposite of that. That is not a design opinion — it is the exact asymmetry the statute prohibits, and a violation is a prohibited practice under the Virginia Consumer Protection Act. Only a court or the Attorney General can make a final determination about a specific company, but measured against the law's own test, this flow fails it on its face.

This is practitioner advice, not legal advice, and not a sponsored post. There are no affiliate links here. The steps below are the ones I checked on December 1, 2026, for a Microsoft 365 mailbox bought through GoDaddy. Names, email addresses, and the business domain have been removed — the flow is the story, not the account. If a label has moved since then, search Renewals & Billing for its name.

## TL;DR

- **Turn on:** one prominent black **Turn On Auto-Renew** button on the Renewals & Billing page. No reason, no survey, no confirmation.
- **Turn off:** expand the subscription, find the small grey **Cancel Plan** text link, pick a reason in a forced survey, get past a "Save when you stay" retention offer, then confirm. Six clicks minimum.
- **The trick:** at every step the solid black primary button is **Keep Plan** or **View Pricing and Renew**. "Continue to Cancel" / "Confirm Cancel" are pale outline buttons.
- **It does not delete your mailbox today.** Turning off auto-renew means it keeps working until the date shown, then it ends unless you manually renew.
- **Virginia law:** the state's auto-renewal law (Va. Code §§ 59.1-207.45–207.49, as amended July 1, 2026) requires cancellation at least as easy as sign-up. This flow is the opposite of that.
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
- State law is where the teeth currently are. In Virginia, where I am, the automatic-renewal law (Va. Code §§ 59.1-207.45–207.49) requires a cancellation method at least as easy to use as the way you signed up, with amendments adding cancellation-symmetry rules effective July 1, 2026. That is the standard this flow is measured against — and the flow above is not close to meeting it. Roughly 30 states now have their own automatic-renewal laws, some stricter than the vacated federal rule. Check your own state's law before citing it — I am not a lawyer.

That is why reporting still matters even though the federal rule is gone: complaints are what build the pattern file for the next enforcement action or rulemaking.

## What would fix this

Reporting documents the problem; changing the law is what fixes it for the next person. Virginia already has the symmetry rule from the 2026 amendments, so the fix here is narrower than starting over — amend the existing statute (Va. Code §§ 59.1-207.45–207.49) to add the three things California already has that Virginia does not:

1. **Online signup means online cancel, explicitly.** If you subscribed online, you must be able to cancel online — no phone call, no chat loop, no multi-screen obstacle course to reach the same button.
2. **A private right of action, or per-violation penalties.** Right now enforcement depends almost entirely on the Attorney General choosing to act. California lets consumers sue directly, with up to $2,500 per violation — that is what makes companies take the rule seriously before anyone files.
3. **Reminder and consent-record rules.** A notice before an annual renewal, and a requirement that the company keep proof you actually consented to the renewal terms.

**How to push for it:** contact your Virginia House delegate and state senator — find them on the General Assembly's "Who's My Legislator" page — and the Attorney General's office, which can recommend legislation. Ask them to carry or support an amendment with the three points above. A short message works; something like this:

> I am a constituent in [district/county]. On [date], I turned off auto-renewal on a GoDaddy subscription and it took six clicks, a forced survey, and a retention offer to undo a one-click opt-in. Virginia law (Va. Code §§ 59.1-207.45–207.49, as amended July 1, 2026) already requires cancellation at least as easy as sign-up. I am asking you to support strengthening that law with (1) an explicit online-cancel requirement for online signups, (2) a private right of action or per-violation penalties, and (3) renewal reminders and consent records, as California already has. I have filed complaints with the FTC, the Attorney General, and the BBB.

**Honest expectations:** the General Assembly just acted on this in 2026, so there may be little appetite to revisit it immediately; sessions are short, most bills die in committee, and business groups lobby against these rules. Getting a hearing is already a win, and passage is usually a multi-year effort. The nearer-term win is Attorney General attention to the pattern — which is another reason the complaints above matter.

## Where to report it

File in this order, and attach your screenshots to each one. Use the same short description everywhere so the pattern is easy to match across databases.

### 1. FTC — ReportFraud.ftc.gov

The federal complaint database (Consumer Sentinel). The FTC does not usually resolve one person's complaint, but it builds the pattern file that drives enforcement. Report it as a deceptive / unfair subscription practice — auto-renewal cancellation harder than enrolment, forced survey, retention offer.

### 2. Your state attorney general — consumer protection

This is the one most likely to mediate or investigate for you. Search "[your state] attorney general consumer complaint". In Virginia, that is the Office of the Attorney General, Consumer Protection Section, via oag.state.va.us, hotline 804-786-2042.

### 3. Better Business Bureau — bbb.org

Not a regulator. GoDaddy usually replies, and the complaint is public, so it helps other customers see the pattern. Do not put anyone else's email address in the public BBB narrative — describe the product and the flow, and keep identifiers to what GoDaddy needs to find the account.

What to expect: none of these usually fixes one account on the spot. The AG may mediate; the FTC builds a case file; the BBB gets you a company reply. If GoDaddy already charged you after you tried to cancel, that is also a card dispute with your bank — a separate step, not just a complaint.

## What filing is actually like

I filed all three on December 1, 2026. The forms have their own traps, so here is what each one actually asks.

### FTC — ReportFraud.ftc.gov

- On the first question, none of the categories fit. Pick **Something else** — this is a subscription / auto-renewal practice, not a phone or shopping problem.
- The **Comments** box caps at 3,500 characters. The copy-paste text at the bottom of this post fits.
- **"Did you pay or send money?"** — answer **No** if no unwanted charge actually happened. Answering Yes makes the form ask for an amount, a payment method, and a date.
- **There is no file upload.** You cannot attach your screenshots — reference them in the comments text instead ("see attached PDF" will not attach anything, so say you documented every screen).
- You get a report number when you submit. Keep it. The FTC will not resolve your individual complaint; the report goes into the Consumer Sentinel database that law enforcement uses to spot patterns.

### Your state attorney general — consumer protection

Virginia's form is the longest of the three — six sections — and it is also the only one of the three that takes uploads, so this is where your screenshots actually get attached.

- **Have your evidence ready before you start.** The form takes PDFs, images, Word and Excel files, 5 MB per file and 20 MB total.
- **Company address:** the form requires a mailing address for the company. GoDaddy's is 100 S. Mill Ave, Suite 1600, Tempe, AZ 85281, godaddy.com.
- **Amounts:** if you are not seeking money, leave the amounts at $0.00 and pick **Not Applicable / Non-monetary** for how payment was made. Do not guess a purchase date or amount you do not know.
- **The description box caps at 2,000 characters.** The copy-paste text below fits. If you want the full step-by-step flow in front of the reviewer as well, upload it as a second PDF alongside your screenshots — the form has a separate upload for a full complaint description.
- **FOIA option on the last page:** pick **"I request that my personal contact information NOT be made available for purposes of FOIA requests."** Closed complaints can be disclosed under public-records law, and your contact details are included unless you ask for them to be left out.
- **One honest caveat:** Virginia's form says the office handles goods and services for personal, family, or home use, and not transactions for business or commercial use. If your mailbox is a business one, say so plainly and file anyway — the office says it will tell you if a complaint is not theirs and forward it to the right agency. The Virginia symmetry law is still the right law to cite for the practice itself.
- You get a confirmation number when you submit. In Virginia you can send extra documents later by email to the Consumer Protection Section — quote the confirmation number.

### Better Business Bureau — bbb.org

- Pick **"I want help resolving a problem with a business."** That is the complaint route where BBB forwards it and the business has to reply. The "share my experience" option is just a review, with no response.
- On the eligibility screen, answer **No** to all of it — it is not buyer's remorse, not a price complaint, not just an apology, not a court case.
- **"Did the issue occur within the last 12 months?"** — answer **Yes**. It defaults oddly and a No marks the complaint stale.
- **The description caps at 2,000 characters.** The copy-paste text below fits.
- **Desired settlement:** pick **Other (requires explanation)** — none of the money options fit a practice change. The explanation is the request at the end of the copy-paste text: an opt-out at purchase, and a turn-off as easy as the turn-on.
- **The BBB narrative is public. The attachments are not.** The form says supporting documents are shared only with the business to resolve the complaint. So: redact the public text — no one else's email address, no domain — and attach the full, unredacted screenshots as documents. The business already has that account information; the public does not need it.
- The BBB confirmation page does not show a complaint number. It comes by email — save it when it arrives.

## Experienced this too?

If GoDaddy's auto-renew flow caught you the same way, two things help — in this order:

1. **File your own complaint.** That is what regulators act on: FTC at ReportFraud.ftc.gov, your state attorney general's consumer protection office, and the BBB. The "What filing is actually like" section above is what each form really asks.
2. **Add yourself to the anonymous tally.** Five quick questions — state, product, year, whether you were charged after trying to cancel, and an optional amount range. No name, no email, no account details, and no free-text box, so there is nowhere to paste them. The totals show, in aggregate, how many people hit the same wall, and if the count grows large enough I will hand the anonymised totals to a consumer lawyer to evaluate. It is not a complaint, and it is not a substitute for filing one.

[Anonymous tally form](/static/godaddy-auto-renew-form.html)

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
- [ ] Read "What filing is actually like" before you start — each form has its own limits (the FTC has no upload, BBB text is public, the AG has a FOIA opt-out to tick)
- [ ] FTC — ReportFraud.ftc.gov — attach screenshots
- [ ] State attorney general — consumer protection complaint — attach screenshots
- [ ] BBB — bbb.org, File a Complaint — GoDaddy — redacted version only
- [ ] Keep the confirmation / reference number from each filing
- [ ] Set a calendar reminder before the expiry date if you might want to manually renew
