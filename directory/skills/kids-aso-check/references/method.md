# Method (identical to rexcode.app/utility/aso_check/)

## A. Apple endpoints

- Lookup by ID: `https://itunes.apple.com/lookup?id=<ID>&country=<cc>`
- Search: `https://itunes.apple.com/search?term=<url-encoded term>&country=<cc>&entity=software&limit=<n>`
  (`entity=iPadSoftware` or `macSoftware` for iPad-only or Mac apps). Results are in `results[]`, in store order.
- Fields used: `trackId`, `trackName`, `artistName`, `contentAdvisoryRating`, `userRatingCount`, `averageUserRating`,
  `screenshotUrls`, `ipadScreenshotUrls`, `supportedDevices`, `languageCodesISO2A`, `currentVersionReleaseDate`,
  `description`, `sellerUrl`, `genres`.
- An app ID is the digits after `/id` in an App Store URL. A name search may return several apps: show the choices.

## B. Field format warnings

- Title or Subtitle over 30 characters; Keywords over 100.
- Keywords with a space next to a comma (`a, b` wastes a character; write `a,b`), or the full-width comma `，`. Spaces inside a phrase (`practice pad`) are fine: same length as `practice,pad`.
- Keywords repeating a word already in Title or Subtitle; Subtitle repeating a Title word (Apple combines fields, repeats waste characters).
- Keywords under 80 of 100 characters: room for long-tail terms.

## C. Keyword ranks

**Tokens**: lowercase, split on anything that is not a letter or digit. Keep a CJK run whole. Drop tokens shorter than 2 and these stop words:
a, an, the, and, or, of, for, to, in, on, with, your, you, my, it, is, are, be, app, free, best, new, pro, plus, lite, hd, by, at, from, de, la, le, les, el, und, et, der, die, das, für, mit, pour, des, du, avec. Remove duplicates.

**Combinations to test, in this order** (skip duplicates; stop at 15 unless the user asks for more):
1. adjacent Title pairs ("word1 word2"), source **T**
2. each Title token, **T**
3. adjacent Subtitle pairs, **S**
4. each of the first 3 Title tokens × each of the first 3 Subtitle tokens (when different), **T×S**
5. each Subtitle token, **S**
6. each Keywords entry (split on commas, trimmed, length ≥ 2), **K**

For each combination search with `limit=200`. **Rank** = 1-based position of the app's `trackId` in `results`, or none (">200").

**Competitiveness (0–100)**:
- `med` = median `userRatingCount` of the first 10 results (missing = 0; even count = mean of the middle two)
- `strength` = clamp((log10(med + 1) − 2) / 5, 0, 1)
- `breadth` = min(number of results / 200, 1)
- competitiveness = round(strength × 85 + breadth × 15)
- Labels: <25 low, <45 mid, <65 high, otherwise very high.

**Verdict**:
- rank 1–10 → ✅ Keep · 11–50 → 🟡 Watch · 51–200 → ⚠️ Consider swapping
- not ranking, source T / S / T×S: competitiveness ≥ 40 → ❌ Remove, otherwise ⚠️ Not ranking
- not ranking, source K: competitiveness < 45 → 🔵 Low-competition chance, otherwise 🔵 Long-tail spare

**Protected words**: a single word marked Remove / Not ranking / Consider swapping that appears inside a phrase ranking ≤ 50 must be kept ("keep it: 'kids rhythm' ranks #1"). Exclude protected words from removal advice.

**Diagnosis**: list top-10 combinations (keep these when editing the Title); Title combinations outside the top 100 that are not protected (replace the highest-competitiveness one first, then wait 2–4 weeks); low-competition chances (move one into the Subtitle).

## D. Peer benchmark

Search the peer term with `limit=50`. Peers = results rated `4+`, excluding the app itself. If at least 8 of them look like kids apps (kids words below in the name or first 300 characters of the description), use only those; otherwise use all 4+ results and say so. Take the first 20. Fewer than 5 → ask for a broader term. Also report the app's own position in the 50 results.

For each metric compute the peer **median** and **top 25%** (75th percentile; for days-since-update, fewer is better, so use the 25th percentile). Use linear interpolation between sorted values.

| Metric | Value | Better |
|---|---|---|
| Number of ratings | `userRatingCount` | higher |
| Average rating | `averageUserRating` (only if it has ratings) | higher |
| iPhone screenshots | count of `screenshotUrls` | higher |
| iPad screenshots | count of `ipadScreenshotUrls` | higher |
| Languages | count of `languageCodesISO2A` | higher |
| Days since update | today − `currentVersionReleaseDate` | lower |
| Description length | characters of `description` | higher |

Result: reaches top 25% → 🏆 Top; reaches median → ✅ Above; otherwise ⚠️ Below.

Two yes/no metrics, shown as "% of peers that have it":
- **Age word in Title** (for the app itself: Title + Subtitle)
- **Trust signal above the fold** (first 3 non-empty description lines, max 250 characters)

App has it: 🏆 Top if under 50% of peers do, else ✅ Above. App lacks it: 🟡 Even · chance if under 50% of peers have it, else ⚠️ Below.

Overall: count rows not Below. ≥ total − 1 → 🏆 Above the kids-app benchmark; ≥ half → 👍 Close; otherwise 🔧 Below.

## E. Kids review & trust checks

Statuses: ✅ pass · ❌ fail · ⚠️ warn · ➖ not applicable. "Metadata" = Title + Subtitle + Keywords. "Fold" = first 3 non-empty description lines, max 250 characters. Match whole words, case-insensitive.

1. **Age rating 4+**: `contentAdvisoryRating` is `4+`, else ⚠️.
2. **No price words in metadata (Guideline 2.3.7)**: free, discount, sale, cheap, "N% off", kostenlos, gratis, Rabatt, gratuit, gratuite, promo, réduction, 免費, 免费, 折扣, 特價, 限免, 優惠 → ❌. "Free" counts, but not inside a hyphenated compound: "ad-free" is about ads, not price, and is allowed.
3. **"For Kids" only in the Kids Category (2.3.8)**: "for kids / children / toddlers / babies / little ones", "für Kinder", "pour (les) enfants", 兒童專用, 給孩子的, 給小孩的, 專為孩子 in metadata. Not used → ✅; used and in Kids Category → ✅; used and not → ❌; unknown → ⚠️ ask.
4. **No third-party trademarks (4.1(a))** in metadata or fold: Ghibli, Disney, Pixar, Pokémon, Peppa, Paw Patrol, Bluey, Cocomelon, Sesame Street, Minecraft, LEGO, Barbie, Marvel, Frozen, Mickey, Hello Kitty, Sanrio, Baby Shark, Pinkfong, Roblox, Nintendo, Mario, Sonic, Thomas the Tank, and Chinese forms (吉卜力, 迪士尼, 寶可夢, 皮卡丘, 佩佩豬, 粉紅豬, 汪汪隊, 樂高, 漫威, 冰雪奇緣, 米奇, 凱蒂貓, 三麗鷗, 鯊魚寶寶) → ❌.
5. **Age or stage word in Title/Subtitle**: toddler, preschool(er), pre-k, kindergarten, baby/babies, infant, grade N, ages N, "3-5 (years)", Kleinkind, Vorschule, Kita, Grundschule, "ab N Jahren", "N Jahre", tout-petits, maternelle, primaire, "dès N ans", "N ans", 幼兒, 幼童, 學齡前, 幼稚園, 幼兒園, 大班, 國小, 一年級, "N 歲". In Title/Subtitle → ✅; only in Keywords or fold → ⚠️; nowhere → ❌.
6. **Trust signal in the fold**: no ads, ad-free, without ads, no in-app purchases, no data collected, collects no data, no tracking, offline, no account, no sign-up, kid-safe, COPPA, werbefrei, ohne Werbung, keine Werbung, keine Daten, sans publicité, sans pub, sans achats intégrés, sans compte, aucune donnée, hors ligne, 無廣告, 沒有廣告, 不收集, 不追蹤, 離線, 免註冊, 無內購. In fold → ✅; only later in the description → ⚠️ (move it up); nowhere → ❌.
7. **Description mentions a parental gate**: parental gate, parent zone/area/lock/controls, grown-ups, Elternsperre, Elternbereich, verrou parental, espace parents, 家長閘, 家長區. Yes → ✅; no and in Kids Category → ⚠️; otherwise ➖.
8. **iPad support with iPad screenshots**: no iPad in `supportedDevices` → ⚠️; iPad with ≥ 3 iPad screenshots → ✅; iPad with fewer → ❌.
9. **Developer website**: `sellerUrl` present → ✅, else ⚠️.

Kids words for the peer filter: kid(s), children, child, toddler(s), baby/babies, preschool, kindergarten, little ones, boys and girls, family, Kinder, Kleinkind, enfant(s), tout-petits, maternelle, 兒童, 儿童, 幼兒, 孩子, 小朋友, 寶寶, 親子.

**Manual checklist** (not in public data; list for the user to confirm):
- No third-party ads or analytics SDKs, no data sent to third parties (1.3). Firebase Analytics and Amplitude count.
- Parental gate before outbound links, purchases and permission requests (1.3).
- App Review Notes answer the four privacy questions up front (2.1).
- No embedded YouTube or arbitrary web pages; if there are, don't choose Made for Kids.
- Age-rating Parental Controls / Age Assurance = None unless the app really has them (2.3.6).
- "Made for Kids" and the category are separate settings; Made for Kids locks after the first approval.
- Store name and home-screen name match (2.3.8).
- Screenshot captions speak to parents: what the child learns, why it is safe.
