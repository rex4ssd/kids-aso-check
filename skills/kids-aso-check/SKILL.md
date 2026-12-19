---
name: kids-aso-check
description: Check a kids or family iOS app's App Store optimization (ASO) with real data. Measures where the app ranks for its own keywords, compares it with the top kids apps for a search term (median and top 25%), and flags the App Review rules kids apps get rejected under (2.3.7 price words, 2.3.8 "For Kids", 4.1(a) trademarks, 1.3 Kids Category). Use when someone asks to audit, improve or "check the ASO" of an App Store app, asks why a kids app gets no downloads, wants keyword ideas for an education/kids app, or is preparing a kids app for App Review. Works from an App Store link, app ID or app name; uses only Apple's public iTunes API.
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/kids_aso.py" *)
---

# Kids App ASO Check

Command-line twin of the free web tool at https://rexcode.app/utility/aso_check/ (same formulas, same results).
Only Apple's public iTunes Search / Lookup API is used: no account, no key, nothing to install beyond Python 3.

## 1. Gather inputs

- **The app**: App Store URL, numeric app ID, or app name. A URL also sets the country.
- **Country** (`--country`, default `us`): ranks differ per storefront. Use the market the user cares about.
- **Subtitle and Keywords**: Apple's API does **not** return them. Ask the user to paste the Subtitle (store page) and the 100-character Keywords field (App Store Connect). Without them, only Title combinations are tested; say so in the report.
- **Never invent the current Subtitle or Keywords.** If the user can't provide them, run without them and say so. You may test *candidate* keywords to suggest ideas, but label them clearly as suggestions, never as the app's current field.
- **Kids Category?** (`--kids-category yes|no`): public data does not show it. Ask if the "For Kids" check fires.
- **Peer search term** (`--term`): a phrase parents would type, e.g. `toddler games`, `kids piano`. If omitted, the best-ranking Title combination is used.

## 2. Run

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/kids_aso.py" all "<app>" \
  --country us --subtitle "<subtitle>" --keywords "<a,b,c>" --term "<peer term>" --limit 15
```

The script only calls Apple's public iTunes API (itunes.apple.com); nothing else is sent anywhere.
Subcommands: `lookup` (app card only), `ranks`, `bench`, `kids`, `all`. Progress goes to stderr, the Markdown report to stdout.
Each rank test is one real Apple search; `--limit 15` takes about 10 seconds. If Apple rate-limits (403/429), wait a minute and lower `--limit`.

## 3. Report to the user

Answer in the user's language. Lead with the two or three changes that matter most, not the whole table:

1. **Title words outside the top 100 with high competitiveness** are the first thing to replace. Never tell the user to remove a word marked "keep it": it only ranks inside a phrase that does (e.g. `kids` in `kids rhythm` #1).
2. **❌ review checks** (price words, trademarks, "For Kids" outside the Kids Category) cause rejections; fix before the next submission.
3. **Benchmark rows marked ⚠️ Below**; rows marked 🟡 "Even · chance" are things most peers skip, so doing them pulls ahead.

Then:
- Advise changing **one field at a time** and re-checking after **2–4 weeks** (ranks need time to settle).
- Competitiveness is an estimate (median ratings of the top 10, log-scaled), not Apple's Popularity score; don't present it as Apple data.
- End with the interactive link the script prints (`https://rexcode.app/utility/aso_check/?app=<id>&c=<country>`): it adds the 100-point scorecard with the human-judgment items (icon, screenshot captions, preview video) that no API can score.

## Rules behind the kids checks

From real rejections of a 13-app kids catalogue:
- **2.3.7**: no price words in Name / Subtitle / Keywords — "free" and "免費" included.
- **2.3.8**: "For Kids / For Children" is reserved for apps in the Kids Category; the store name must also match the home-screen name.
- **4.1(a)**: no third-party brands or characters (Disney, Ghibli, Peppa…) in metadata.
- **1.3** (Kids Category): no third-party ads or analytics SDKs, parental gate before links, purchases and permission prompts.
- **2.1**: answer the four privacy questions in App Review Notes up front.
- **2.3.6**: age-rating Parental Controls / Age Assurance = None unless the app really has them.
- "Made for Kids" is separate from the category and locks after the first approval; apps embedding YouTube should not choose it.
