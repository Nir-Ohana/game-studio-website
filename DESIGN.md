# Design

The site wears Shelly Jigsaw's paper look (`design/shelly-style-handoff/DESIGN_SPEC.md`, "Paper look", in the game repo). Tokens are at the top of `src/styles/global.css`; use them instead of new colors.

- **Page:** cream paper (`--page`), dark ink words (`--ink`), softer words in `--tide`. Words may sit straight on the page.
- **Cards, chips and screens:** cream card stock (`--sheet`) on a gold layer (`--shadow-card`, `--shadow-chip`). Screenshots are mounted the same way (`.phone`).
- **Buttons:** the main one is flat teal paper on a deeper teal edge (`.btn-primary`), the others are cream chips on gold (`.btn-secondary`). Rocket Rabbit and Pili Words keep their own button colors. Something chosen is teal.
- **Paper sea:** `PaperSea.astro` ends a page, and the poster, in three paper waves. What follows is the deep teal paper (`.on-deep`) with cream words. `WaveEdge.astro` joins two home page bands.
- **Made, not drawn:** the paper tiles and waves in `public/images/paper/` come from `scripts/build-paper.py`.
- **Type:** Nunito only; weight and size make the hierarchy. Nothing under 16px, body 18px.
- **Audience:** older and casual players. Touch targets of 44px or more, text contrast of 4.5:1 or more, short plain sentences.
- **Motion:** slow drifting only, and everything stands still under reduced motion.
