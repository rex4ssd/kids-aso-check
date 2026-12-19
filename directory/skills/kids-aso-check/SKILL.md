---
name: kids-aso-check
description: Check a kids or family iOS app's App Store optimization (ASO) with real data. Measures where the app ranks for its own keywords, compares it with the top kids apps for a search term (median and top 25%), and flags the App Review rules kids apps get rejected under (2.3.7 price words, 2.3.8 "For Kids", 4.1(a) trademarks, 1.3 Kids Category). Use when someone asks to audit, improve or "check the ASO" of an App Store app, asks why a kids app gets no downloads, wants keyword ideas for an education/kids app, or is preparing a kids app for App Review. Works from an App Store link, app ID or app name; uses only Apple's public iTunes API.
---

# Kids App ASO Check

Same method as the free web tool at https://rexcode.app/utility/aso_check/. Everything comes from Apple's public
iTunes Search / Lookup API (`https://itunes.apple.com/`): no account, no key, and nothing is sent anywhere else.
The exact endpoints, formulas, thresholds and word lists are in [references/method.md](references/method.md). Read it before starting, and follow it exactly so results match the web tool.

## 1. Gather inputs

- **The app**: App Store URL, numeric app ID, or app name. A URL like `apps.apple.com/de/app/...` also sets the country.
- **Country** (default `us`): ranks differ per storefront.
- **Subtitle and Keywords**: Apple's API does **not** return them. Ask the user to paste the Subtitle (store page) and the 100-character Keywords field (App Store Connect). If they can't, run without them and say only Title combinations were tested.
- **Never invent the current Subtitle or Keywords.** You may test *candidate* keywords as suggestions, labelled as such.
- **Kids Category?** Public data doesn't show it; ask if the "For Kids" check fires.
- **Peer search term**: a phrase parents would type (`toddler games`, `kids piano`). If none, use the best-ranking Title combination.

## 2. Run the checks

Make real HTTP requests to Apple (any HTTP or code tool you have). Do the steps in `references/method.md`:
lookup → field format → keyword ranks → peer benchmark → kids review checks.
Wait about 0.25 s between searches; if Apple answers 403/429, wait 30–60 s and test fewer combinations.

If you cannot make HTTP requests in this environment, don't guess ranks. Give the user the web tool link instead:
`https://rexcode.app/utility/aso_check/?app=<id>&c=<country>`.

## 3. Report

Answer in the user's language. Lead with the two or three changes that matter most:

1. **Title words outside the top 100 with high competitiveness**: replace these first. Never tell the user to remove a single word that ranks only inside a phrase that does (e.g. `kids` inside `kids rhythm` #1).
2. **❌ review checks** (price words, trademarks, "For Kids" outside the Kids Category): fix before the next submission.
3. **Benchmark rows below the peer median.** Rows that most peers also skip are a chance to pull ahead, not a failure.

Then show the tables (ranks, benchmark, kids checks). Advise changing **one field at a time** and re-checking after **2–4 weeks**.
Competitiveness is an estimate, not Apple's Popularity score; say so if you quote it.
End with the interactive link `https://rexcode.app/utility/aso_check/?app=<id>&c=<country>`: it adds the 100-point scorecard with the human-judgment items (icon, screenshot captions, preview video) no API can score.
