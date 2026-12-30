# Ohana Studios website

The studio site at [ohana-studios.me](https://ohana-studios.me): showcases for Shelly Jigsaw, Rocket Rabbit and Pili Words, plus Shelly Jigsaw's privacy policy and terms of service.

The shared layout follows Shelly Jigsaw's paper look (cream paper page, cream cards on a gold edge, teal paper buttons, a paper sea at the foot, dark readable text, Nunito). Rocket Rabbit has its own pixel art and sunny accent. The header and site icons use the Ohana Studios paper-cut sunrise heart. Tokens are at the top of `src/styles/global.css`.

## Pages

The homepage is one long page that leads with Shelly Jigsaw: a poster on cream paper with two screens and Shelly swimming in a paper sea whose waves drift slowly and stand still under reduced motion (`src/components/PaperSea.astro`), then a fan of Shelly's screens on the deep teal paper and four short reasons to play. The other pages end in the same paper sea, with the footer on its floor. Rocket Rabbit and Pili Words follow as full-width bands in their own colors, joined by wave edges drawn at build time (`src/components/WaveEdge.astro`). The shared header uses the sunrise heart studio mark, and the layout adapts to narrow phone screens. Browser demos load only after the player chooses to play.

| URL | Source |
| --- | --- |
| `/` | `src/pages/index.astro` |
| `/shelly-jigsaw/` | `src/pages/[game].astro` and shared game layout |
| `/rocket-rabbit/` | `src/pages/[game].astro` and shared game layout |
| `/pili-words/` | `src/pages/[game].astro` and shared game layout |
| `/shelly-jigsaw/privacy/` | `src/pages/shelly-jigsaw/privacy.astro` (Google Play and AdMob privacy policy URL) |
| `/shelly-jigsaw/terms/` | `src/pages/shelly-jigsaw/terms.astro` (Google Play Terms of Service URL) |
| any wrong address | `src/pages/404.astro` |
| `/privacy` | Redirects to the Shelly Jigsaw policy (`astro.config.mjs`) |
| `/app-ads.txt` | `public/app-ads.txt` (AdMob authorized sellers) |

The homepage links to every dedicated game page and retains its game section anchors. Shelly Jigsaw links to both stores. Rocket Rabbit and Pili Words are labeled **In development · Android**; add a store link only when public availability is confirmed. The existing `/privacy` redirect remains specific to Shelly Jigsaw.

The contact email is set once in `src/site.ts`.

## Game content and assets

- **Shelly Jigsaw** — `C:/dev/puzzle-game`, refreshed December 22, 2026 from revision `30e0ed54` (Nir-Ohana/puzzle-game#1215). The eight screens were captured from that build with a throwaway returning-player profile, the way `tools/store_screenshots.gd` stages the store set, at 1080 × 2340. The app icon comes from `design/store-listing/icon-play-512.png`, and Shelly on the poster from `design/brand/shelly_art/poses_paper/shelly_wave.png`. The paper tiles and waves in `public/images/paper/` are cut from the game's own paper sheets: `python -I -B scripts/build-paper.py C:/dev/puzzle-game`.
- **Rocket Rabbit** — `C:/Users/Nir/orca/rocket-rabbit`, refreshed September 28, 2026 from revision `4e926dc`. Features checked against the README, `Characters.gd`, `Zones.gd` and the cosmetics catalog. Fresh screenshots were captured with `tools/capture_screenshots.tscn` (`00_menu`, `01_start`, `94_friends`, `92_shop_hats`) using a temporary player profile. The older screenshots in `docs/design/screenshots/` predate the pixel art. The app icon and feature art come from `docs/store/`.
- **Pili Words** — `C:/dev/venn-puzzle`, added October 5, 2026, brought up to date December 22, 2026. Features checked against the puzzle catalog (216 levels in 18 chapters; the page says "over 200"), the friends, keepsakes and bonus star. Screenshots are 540 × 1170, scaled from `sh tools/capture_screens.sh 1560` there (`halfway`, `naming`, `chapter-done`, `levels`, `friend-speaks`, `dress-up`), which plays with empty saves; the app icon is the game's `assets/branding/app_icon.png`.
- **Studio branding** — the paper-cut sunrise heart, rendered November 25, 2026 with the local Krea 2 workflow (Nir-Ohana/puzzle-game#947). The 1024 × 1024 source is `docs/brand/ohana-sunrise-heart-source.png`; the favicon, app icons, header mark (`public/images/logo-mark.webp`) and default share image (`public/images/ohana-studios.png`) are cut from it with a 3% inset.

Web assets are copied into `public/images/`; the site has no runtime dependency on either game checkout. Screenshots are 540 × 1170 WebP images. Rocket Rabbit uses lossless WebP to preserve its pixel art.

## Browser demos

| Demo | Folder | Built by |
| --- | --- | --- |
| Shelly Jigsaw | `public/play/` | `puzzle-game`: `scripts/export_web.sh`, CI artifact `web-demo` |
| Rocket Rabbit | `public/rocket-rabbit-play/` | `rocket-rabbit`: `scripts/export_web.sh`, CI artifact `web-demo` |
| Pili Words | `public/pili-words-play/` | `pili-words`: the "Web Demo" preset, via its `tools/export_web.sh`. It has no CI, so the build committed here is the one that ships |

Every demo uses one slim Godot web template (no 3D, no networking, XR or video): about 23.7 MB of wasm, 7.3 MB gzipped, against 39.5 MB and 10.2 MB for the stock template. The **Build slim Godot web template** workflow (`.github/workflows/godot-web-template.yml`, run by hand) builds it and publishes it as the `godot-web-<version>-slim` release of this repo; each game's export script downloads it from there. Rebuild it when the games move to a new Godot version, and add a module back if a game starts using it.

`deploy.yml` installs each game's newest `web-demo` artifact from `main` with `scripts/install-demo.sh`, on every push and nightly. The games are private, so this needs the `GAME_DEMOS_TOKEN` secret: a fine-grained token with Actions: read on `puzzle-game`, `rocket-rabbit` and `pili-words`. A game without a readable artifact keeps the demo committed in `public/`.

To install a local build by hand:

```sh
sh scripts/install-demo.sh ../puzzle-game/scratch/web_build play
```

`install-demo.sh` gives the game pack a content-hashed filename, so returning visitors load the new version, and replaces the demo folder as a whole. The games' export scripts call it unless given `--no-publish`.

Pili Words' demo is the first chapter, with its own ending. Its page keeps the game a 9 by 16 column in a wide window. `node tests/verify-pili-demo.cjs` checks it in Chrome the same way as Rocket Rabbit's below.

Rocket Rabbit's demo starts a run directly, with the game's touch arrows and BLAST button enabled for every browser. Players can hold an arrow and BLAST together, or slide a steering finger between arrows. Arrow keys / A-D and Space also work. Tilt remains available in the Android game; the web build turns the motion sensors off. The portrait demo keeps its proportions on short screens. Both demos offer a new-tab link after loading, and a full-screen button where the browser supports it.

For a browser smoke check with an installed Playwright and Chrome:

```powershell
$env:PLAYWRIGHT_PATH = 'C:/path/to/node_modules/playwright-core'
$env:CHROME_PATH = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
node tests/verify-demo.cjs
```

Start the local site first. This checks deferred game loading, startup, touch and keyboard input, portrait frame proportions and page overflow across desktop and three phone sizes. Screenshots are written to a temporary evidence directory for visual inspection.

## Develop

```sh
npm ci
npm run dev      # http://localhost:4321
npm run check    # Astro and TypeScript diagnostics
npm run build    # static site in dist/
npm run test:seo # checks the built HTML, sitemap and robots.txt
```

## Deploy

Pushing to `main` builds and publishes to GitHub Pages (`.github/workflows/deploy.yml`). The custom domain comes from `public/CNAME`.

## SEO

Canonical URLs use trailing slashes. The sitemap integration generates `/sitemap-index.xml` and `/sitemap-0.xml`; `/robots.txt` advertises the sitemap. Unique metadata and JSON-LD describe the studio and each game. Fonts are served locally, and images use WebP and responsive sizes. See [SEO verification and indexing status](docs/seo.md).
