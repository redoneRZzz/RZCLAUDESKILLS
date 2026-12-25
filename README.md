# RZCLAUDESKILLS

46 skills for [Claude Code](https://code.claude.com/docs): content, social media, MT5 trading tools, SEO and Android apps.

A skill is a folder with a `SKILL.md` file that teaches Claude a task. You start it by typing `/skill-name`, or by asking for the task in your own words.

- **15 RZ skills**, written for [be4tradingforex.com](https://www.be4tradingforex.com/) and Android apps.
- **31 SEO skills** from the open-source [claude-seo](https://github.com/AgriciDaniel/claude-seo) project.

## Install

Get the files:

```text
git clone https://github.com/redoneRZzz/RZCLAUDESKILLS.git
cd RZCLAUDESKILLS
```

Copy one skill (macOS, Linux or Git Bash):

```bash
mkdir -p ~/.claude/skills
cp -r skills/rzplaystore-listing ~/.claude/skills/
```

Copy one skill (Windows PowerShell):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse skills\rzplaystore-listing "$HOME\.claude\skills\"
```

To install everything, copy `skills/*` instead. This overwrites skills that have the same name.

Then start a new Claude Code session and type `/` to see your skills.

## Configure

Several RZ skills are templates from a real workflow. Before using one, open its `SKILL.md` and replace these placeholders:

| Placeholder | Replace with |
|---|---|
| `<SKILLS_DIR>` | Your skills folder, for example `C:/Users/you/.claude/skills` |
| `<PROJECT_DIR>` | Your website project folder |
| `<VIDEOS_DIR>` | Where rendered videos are saved |
| `<ANALYSES_DIR>` | Where app reports are saved |
| `<MEMORY_DIR>` | Claude's memory folder for the project |
| `<BROWSER_DEVICE_ID>` | Your browser id in Claude in Chrome |
| `<YOUTUBE_CHANNEL_ID>` | Your YouTube channel id |
| `<MQL5_USERNAME>` | Your MQL5.com login name |
| `<EDITORIAL_EMAIL>` | Your contact email |
| `<AD_SLOT_ID>` | Your AdSense ad slot |

Also replace the website, Page and channel names with yours. Some scripts read environment variables: `SITE_PROJECT_DIR`, `ADSENSE_PUB_ID` and `REDIRECT_CHECK_PATH`.

Some skills mention private helper scripts that are not in this repository. Each README says so under "You need".

## RZ skills

### Content

| Skill | What it does | Example |
|---|---|---|
| [rzbe4-post](skills/rzbe4-post) | Proposes, writes and publishes a new article, after a duplicate check. | `/rzbe4-post` |

### Social media

| Skill | What it does | Example |
|---|---|---|
| [rzfacebook-post](skills/rzfacebook-post) | Posts an article on a Facebook Page, then its image on Instagram. | `/rzfacebook-post RSI` |
| [rzfacebook-reel](skills/rzfacebook-reel) | Turns an article into an animated 1080x1920 Reel and publishes it. | `/rzfacebook-reel stop-loss mistakes` |
| [rzfacebook-message](skills/rzfacebook-message) | Reads the Page inbox, sorts messages and drafts replies. | `/rzfacebook-message` |
| [rzyoutube-short](skills/rzyoutube-short) | Uploads a rendered Reel as a public YouTube Short. | `/rzyoutube-short reel_stoploss.mp4` |
| [rzsocialposte](skills/rzsocialposte) | Promotes one article on Facebook, Instagram, YouTube and TikTok in one run. | `/rzsocialposte` |

### Trading

| Skill | What it does | Example |
|---|---|---|
| [rzbacktestingstrategy](skills/rzbacktestingstrategy) | Codes an MT5 Expert Advisor from written rules, analyses the backtest and publishes the results. | `/rzbacktestingstrategy https://example.com/my-strategy/` |
| [rzmql5-codebase](skills/rzmql5-codebase) | Submits an original indicator, EA or script to the MQL5.com Code Base. | `/rzmql5-codebase` |

### SEO and revenue

| Skill | What it does | Example |
|---|---|---|
| [rztopicalauthority](skills/rztopicalauthority) | Checks Search Console, Bing, the inbox and backlink follow-ups in one run. | `/rztopicalauthority` |
| [rzadsoptimiser](skills/rzadsoptimiser) | Analyses AdSense revenue and ad placement, then builds one action plan. | `/rzadsoptimiser` |
| [rzseositeaudit](skills/rzseositeaudit) | Audits a whole site for SEO and scores it against the previous audit. | `/rzseositeaudit` |
| [rzsemrush-benchmark](skills/rzsemrush-benchmark) | Benchmarks any website against its competitors in Semrush. | `/rzsemrush-benchmark example.com` |

### Android apps

| Skill | What it does | Example |
|---|---|---|
| [rzapp-growth-analysis](skills/rzapp-growth-analysis) | Explains why a Google Play app gets many or few installs. | `/rzapp-growth-analysis My App Name` |
| [rzstatapp](skills/rzstatapp) | Quick stats check for an Android app: Play Console and Firebase sign-ups. | `/rzstatapp My App Name` |
| [rzplaystore-listing](skills/rzplaystore-listing) | Generates a complete Google Play listing in every language the app supports. | `/rzplaystore-listing` |

Some of these skills are written in French; Claude follows them in any language.

## SEO skills

| Skill | What it does | Example |
|---|---|---|
| [seo](skills/seo) | Entry point: routes a request to the right SEO skill. | `/seo audit https://example.com` |
| [seo-audit](skills/seo-audit) | Full website audit with a health score. | `/seo audit https://example.com` |
| [seo-page](skills/seo-page) | Deep analysis of one page. | `/seo page https://example.com/post/` |
| [seo-technical](skills/seo-technical) | Technical audit: crawling, indexing, security, speed. | `/seo technical https://example.com` |
| [seo-content](skills/seo-content) | Content quality and E-E-A-T review. | `/seo content https://example.com/post/` |
| [seo-content-brief](skills/seo-content-brief) | Writes a brief for a new or existing page. | `/seo content-brief "best running shoes"` |
| [seo-cluster](skills/seo-cluster) | Groups keywords into topic clusters using search results. | `/seo cluster plan "email marketing"` |
| [seo-competitor-pages](skills/seo-competitor-pages) | Creates "X vs Y" and "alternatives to X" pages. | `/seo competitor-pages generate` |
| [seo-programmatic](skills/seo-programmatic) | Plans pages generated at scale, without thin content. | `/seo programmatic plan` |
| [seo-plan](skills/seo-plan) | SEO strategy and roadmap by business type. | `/seo plan saas` |
| [seo-flow](skills/seo-flow) | Prompts for the Find, Leverage, Optimize, Win method. | `/seo flow find "email marketing"` |
| [seo-geo](skills/seo-geo) | Prepares content for AI Overviews, ChatGPT and Perplexity. | `/seo geo https://example.com` |
| [seo-sxo](skills/seo-sxo) | Checks whether a page matches what searchers want. | `/seo sxo https://example.com/post/ "target keyword"` |
| [seo-schema](skills/seo-schema) | Detects, validates and writes Schema.org markup. | `/seo schema https://example.com` |
| [seo-sitemap](skills/seo-sitemap) | Checks or generates XML sitemaps. | `/seo sitemap https://example.com` |
| [seo-hreflang](skills/seo-hreflang) | Checks and generates hreflang tags. | `/seo hreflang https://example.com` |
| [seo-images](skills/seo-images) | Image SEO: alt text, size, format, loading. | `/seo images https://example.com` |
| [seo-image-gen](skills/seo-image-gen) | Generates social and blog images with AI. | `/seo image-gen og "Guide to email marketing"` |
| [seo-local](skills/seo-local) | Local SEO: Google Business Profile, citations, reviews. | `/seo local https://example.com` |
| [seo-maps](skills/seo-maps) | Map rankings, reviews and nearby competitors. | `/seo maps grid "dentist" "Austin, TX"` |
| [seo-ecommerce](skills/seo-ecommerce) | Product pages, Google Shopping and Amazon visibility. | `/seo ecommerce https://example.com` |
| [seo-drift](skills/seo-drift) | Saves an SEO snapshot and detects later changes. | `/seo drift baseline https://example.com` |
| [seo-google](skills/seo-google) | Search Console, PageSpeed, CrUX and GA4 data. | `/seo google crux https://example.com` |
| [seo-backlinks](skills/seo-backlinks) | Backlink profile, toxic links and gaps. | `/seo backlinks setup` |
| [seo-bing](skills/seo-bing) | Bing Webmaster data and IndexNow submission. | `/seo bing links https://example.com` |
| [seo-ahrefs](skills/seo-ahrefs) | Backlinks and keywords from Ahrefs. | `/seo ahrefs metrics https://example.com` |
| [seo-dataforseo](skills/seo-dataforseo) | Live search results, keywords and backlinks. | `/seo dataforseo competitors example.com` |
| [seo-firecrawl](skills/seo-firecrawl) | Crawls and maps a full site. | `/seo firecrawl map https://example.com` |
| [seo-profound](skills/seo-profound) | Tracks brand mentions in AI answers with Profound. | `/seo profound citations "My Brand"` |
| [seo-seranking](skills/seo-seranking) | AI visibility and rankings with SE Ranking. | `/seo seranking ai-visibility "My Brand"` |
| [seo-unlighthouse](skills/seo-unlighthouse) | Runs Lighthouse on many pages. | `/seo unlighthouse https://example.com` |

For the full SEO setup, with its subagents and extensions, use the original [claude-seo](https://github.com/AgriciDaniel/claude-seo) installer.

## Safety

- Never commit API keys, passwords, service-account files or customer messages.
- Skills that publish act on your real accounts. Read the drafts before you approve them.
- Trading content is educational only, not financial advice.

## Licence

- The `rz*` skills are under the [MIT licence](LICENSE): you can use, change and share them if you keep the copyright notice.
- The `seo*` skills are third-party work with their own notices: see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
