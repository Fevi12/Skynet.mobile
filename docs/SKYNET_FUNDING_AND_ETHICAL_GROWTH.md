# SKYNET funding, donations and ethical growth plan

**Owner / project creator:** Omed Mushir Nadheer  
**Status:** Manual bank transfer for project support is available using the public account number below. The project owner has explicitly chosen to publish it. Automated checkout, merchant onboarding and charitable donation collection are not represented as active.

## 1. Separate project income from charitable donations

SKYNET's current funding statement is an intention, not a promise that donations are already being collected.

**Bank transfer for project support:** Bank transfer is publicly available using the account number intentionally published by the project owner: **1202 10 04020**. This publication is an explicit owner decision. Do not publish donor personal information, credentials, card numbers, or other payment secrets. The account is for SKYNET project support; this is not automatically a charitable donation or a tax-deductible gift.

The proposed accounting waterfall is:

1. Receive project revenue only through a properly documented arrangement and identify the recipient and legal capacity clearly.
2. Pay documented operating costs, tax, payment fees, hosting, security, support and compliance costs.
3. Approve and record a reinvestment budget for future SKYNET development.
4. Calculate any genuinely remaining distributable net surplus using a published accounting period and method.
5. Transfer the approved charitable amount to named, independently verifiable Norwegian organisations supporting people experiencing poverty.
6. Publish a redacted statement with opening balance, income, fees, costs, reinvestment, transfers, closing balance, dates and recipient evidence.

Do not call a payment a charitable donation if it is actually a contribution to a privately owned software project. Keep project support, product sales, sponsorships and charitable donations as distinct categories with distinct recipients and terms. Supporters must be told clearly whether they are supporting the project or donating to a charity.

## 2. Payment provider selection

### Manual bank transfer — public account details

This is the current simple route for voluntary project support. The project owner has explicitly chosen to publish the account number on the SKYNET funding page and in this policy: **1202 10 04020**. Suggested payment reference: “SKYNET prosjektstøtte”. Do not expose donor personal information, credentials, card numbers or other payment secrets in public channels, source code, screenshots, logs or public reports.

### Vipps MobilePay Donations — preferred charity route, subject to eligibility

Vipps says its Donations product is intended for organisations permitted to collect public donations without providing goods or services in return. It supports single and recurring gifts, shareable links/QR codes and donation reporting. The Donations API is optional and requires approval/access and merchant-level credentials. It is not a generic personal payment API.

Official references:
- https://vippsmobilepay.com/nb-NO/donasjoner
- https://help.vippsmobilepay.com/nb-NO/articles/who-can-use-donations
- https://developer.vipps.no/docs/APIs/donations-api/
- https://developer.vipps.no/docs/APIs/donations-api/quick-start/

### Future automated project-support route

For voluntary support of a privately developed software project, use a provider account that explicitly permits the actual legal form, activity and payment type. Review fees, refunds, chargebacks, tax/VAT treatment, consumer disclosures, KYC and payout ownership before activation. Do not label this as a tax-deductible charitable donation.

## 3. Activation checklist — automated checkout stays disabled until complete

- [ ] Confirm who legally receives project support and in what capacity.
- [ ] Confirm whether a registered company, association or charity is required for the selected payment product.
- [ ] Confirm ownership and payout account directly with the payment provider.
- [ ] Review Norwegian tax, accounting, consumer, privacy and fundraising requirements with a qualified adviser.
- [ ] For charitable donations, select named recipient organisations and obtain permission/confirm the transfer route.
- [ ] Complete provider onboarding, KYC and any product approval.
- [ ] Configure hosted checkout or provider-issued donation link; no homemade payment form.
- [ ] Store credentials only in server-side secrets; verify webhook signatures and prevent duplicate processing.
- [ ] Publish terms, privacy notice, refund/contact route, fees, intended allocation and reporting period.
- [ ] Test in provider sandbox where available; production-only APIs must not be assumed testable.
- [ ] Activate automated payment buttons only after a real, verified provider URL and recipient are supplied.

The static page does not collect payments or automatically process bank transfers. Supporters initiate a normal bank transfer themselves using the published account number.

## 4. Public impact report

Publish a simple quarterly report:
- gross project support and product revenue (separate categories);
- payment fees, refunds, taxes and operating costs;
- reinvestment approved and spent;
- charitable transfers, named recipients and transfer dates;
- unallocated balance and next reporting date.

Never publish donor names, phone numbers, account numbers or unredacted receipts. Publish aggregate totals and redact transaction identifiers.

## 5. Ethical public relations and growth

The project can learn from Edward Bernays' *Propaganda* (1928) as a historical study of public relations, agenda-setting, events and the way institutions shape public attention. SKYNET will use the transparent parts of professional PR — clear positioning, demonstrations, public events, credible third-party review and consistent messaging — while rejecting covert influence, fake grassroots campaigns, fabricated testimonials, undisclosed sponsorships, fear-based pressure and impersonation.

### Launch system
1. **Positioning:** one clear sentence: “SKYNET is a source-aware, privacy-conscious software platform for local knowledge, mobile tools and practical situational awareness.”
2. **Proof before claims:** publish short screen recordings, reproducible demos, test results, changelogs, known limitations and a public capability matrix.
3. **Open development:** publish issue templates, roadmap priorities, licence notices, security reporting instructions and release notes.
4. **Community:** invite voluntary feedback from developers, accessibility testers, privacy/security reviewers and relevant non-profit partners.
5. **Useful content:** publish tutorials, technical comparisons, architecture diagrams, offline-first demos and monthly progress reports.
6. **Earned media:** offer journalists a factual press kit with screenshots, verified milestones, creator attribution and clear contact details.
7. **No manipulation:** never buy fake stars, fake reviews, fake users, fake endorsements or fabricated impact statistics. Disclose paid promotion and conflicts of interest.

## 6. Milton Friedman-inspired operating discipline

Use the ideas as an analytical framework, not as a claim that Friedman endorsed SKYNET:
- **Incentives:** make contributors' roles, rewards, ownership and decision rights explicit.
- **Competition:** compare providers and open-source alternatives; avoid vendor lock-in.
- **Information:** show costs, quality, reliability, latency and limitations so users can make informed choices.
- **Results:** measure user value, not hype — successful builds, defect rates, accessibility, uptime, source citation accuracy, privacy incidents, user retention with consent and documented social transfers.
- **Budget discipline:** spend in small stages; require a working demo and measurable acceptance criteria before expanding scope.
- **Voluntary participation:** no dark patterns, coercive donation prompts or hidden recurring payments.

## 7. Suggested dashboard metrics

| Metric | How to report |
|---|---|
| Build reliability | Successful/total CI runs over a stated period |
| Test coverage | Measured coverage with command and date |
| Knowledge quality | Citation precision and unsupported-answer rate on a fixed test set |
| Privacy | Permission inventory, retention policy, incidents and remediation |
| Accessibility | Keyboard/screen-reader checks and known gaps |
| Cost | Hosting, APIs, hardware and maintenance per month |
| Community | Verified contributors and resolved issues, not purchased stars |
| Social impact | Actual transfers, recipient, date and redacted proof |

## 8. Source notes

- Edward L. Bernays, *Propaganda* (1928), used as a historical PR source; not an endorsement of covert manipulation.
- Milton Friedman, writings on incentives, competition, prices as information and judging institutional arrangements by outcomes; adapted here as project-management principles, not as a claim of endorsement.
- Vipps MobilePay official Donations documentation and eligibility guidance.
- Innsamlingskontrollen's guidance on transparency and approved organisations: https://www.innsamlingskontrollen.no/for-givere/
- Norwegian Tax Administration guidance on donations and crowdfunding: https://www.skatteetaten.no/en/person/taxes/get-the-taxes-right/bank-and-loans/crowdfunding/

This document is project planning, not legal, tax or financial advice. Confirm the actual arrangement before receiving money.
