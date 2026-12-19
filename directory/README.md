# Kids App ASO Check

Check a kids app's App Store optimization with real data, from Claude.

- **Keyword ranks, measured**: splits Title / Subtitle / Keywords the way Apple indexes them, searches each combination and scans the top 200, with a keep / watch / replace verdict.
- **Kids-app peer benchmark**: median and top 25% of the top 20 kids apps for a term parents search (ratings, screenshots, iPad, languages, update cadence, trust signals).
- **Review-rule checks**: the guidelines kids apps get rejected under — 2.3.7 price words, 2.3.8 "For Kids", 4.1(a) trademarks, 1.3 Kids Category, 2.1, 2.3.6.

Built from shipping 13 ad-free kids apps. Free web version with a 100-point scorecard: https://rexcode.app/utility/aso_check/

## Try it

- "Check the ASO of [apps.apple.com/us/app/id6789842797](https://apps.apple.com/us/app/id6789842797)"
- "Why does my kids app get no downloads? Compare it with the top toddler games."
- "I'm submitting next week — will my Subtitle or Keywords get rejected?"

Claude will ask for your Subtitle and Keywords (Apple doesn't publish them) and answer in your language.

## External services

This plugin has no connectors. Its skill sends requests to **one** outside service:

| Service | What is sent | Why |
|---|---|---|
| Apple iTunes Search / Lookup API (itunes.apple.com), public, no key | App ID, two-letter country code, and search terms (words from the app's Title, Subtitle, Keywords, or a term you give) | Look up the app's public store data and measure where it ranks |

Nothing else is contacted.

## Privacy

- The plugin collects **no** personal data and has no server of its own. Nothing is stored or retained by the publisher.
- Requests to Apple carry only the items in the table above. No account, cookie, API key or personal information is used.
- Anything you paste (Subtitle, Keywords) stays in your Claude conversation, except as search terms sent to Apple.
- No analytics, no tracking, no third-party services.
- Contact: lode@rexcode.app

## Support

Issues: https://github.com/rex4ssd/kids-aso-check/issues · Made by [RexCode](https://rexcode.app/) · [MIT license](https://github.com/rex4ssd/kids-aso-check/blob/main/LICENSE) (terms of use).
