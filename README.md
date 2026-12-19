# Kids App ASO Check — Claude plugin

**✅ Available in Claude's official plugin directory: [Kids App ASO Check](https://claude.ai/customize/plugins/id/4ef10a7f-245e-4861-837a-11dedf7d1929%40anthropic-plugin-directory?via=directory)**

Check a kids app's App Store optimization with real data, from Claude:

- **Keyword ranks, measured**: splits Title / Subtitle / Keywords the way Apple indexes them, runs a real search for each combination and scans the top 200.
- **Kids-app peer benchmark**: median and top 25% of the top 20 kids apps for a search term (ratings, screenshots, iPad, languages, update cadence, trust signals).
- **Review-rule checks**: the guidelines kids apps actually get rejected under (2.3.7, 2.3.8, 4.1(a), 1.3, 2.1, 2.3.6).

Only Apple's public iTunes API is used. No account, no API key, no data sent anywhere else.
Same engine as the free web tool: **https://rexcode.app/utility/aso_check/** (install guide: [Use in Claude](https://rexcode.app/utility/aso_check/?tab=claude))

## Install

```
/plugin marketplace add rex4ssd/kids-aso-check
/plugin install kids-aso-check@rexcode
```

Then ask Claude, for example: *"Check the ASO of https://apps.apple.com/us/app/id6789842797"*.

## Two editions in this repo

| Folder | What it is | Used by |
|---|---|---|
| repo root | Skill + bundled Python script (fast, exact) | `/plugin marketplace add rex4ssd/kids-aso-check` |
| `directory/` | Skill + method document only, no script; Claude makes the Apple requests itself | Anthropic's plugin directory |

Both follow the same method; `directory/skills/kids-aso-check/references/method.md` is the written spec.

## Run without Claude

```bash
python3 skills/kids-aso-check/scripts/kids_aso.py all 6789842797 --term "kids drum"
```

Made by [RexCode](https://rexcode.app/), a small studio shipping ad-free kids apps.

## Privacy

- The plugin collects **no** personal data and has no server of its own.
- Its only network requests go to Apple's public iTunes Search / Lookup API (`itunes.apple.com`), with the app ID, country and search terms needed for the check. No account, cookie or API key is used.
- Anything you paste (Subtitle, Keywords) stays in your Claude conversation; the plugin sends it nowhere except as search terms to Apple.
- No analytics, no tracking, no third-party services.
- Questions: lode@rexcode.app
