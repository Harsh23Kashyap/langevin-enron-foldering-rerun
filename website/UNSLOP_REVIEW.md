# Unslop review

Method: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md, then the nine passes). Direction from UI-SPEC.md: a 2001 file room, one accent (petrol stamp ink), the dot strip as the only rich element, a manila tab per section naming its setting.

## Screenshots looked at (3 of 3 allowed)

1. Desktop home, top 2,300 pixels, from the first QA run.
2. One composite of the enlarged-text screenshots from the second QA run: phone at 250% and tablet at 200%.
3. The desktop step screenshot after "compare with farmer-d", showing the inspector and the strip.

The final build's screenshots were not opened. The fixes after image 2 were checked with a measuring script instead (private/qa-review/overlap_check.mjs): no tab overlaps the block above it, and every heading is at least body size, at 390 px and 250%, 768 px and 200%, and 1440 px and 100%.

## Signs found and what changed

- Layout, dead band: at 1440 px every folder had a wide empty strip right of a 68ch text column. The page column went from 72rem to 60rem and the text measure to 75ch.
- Type, hyphenation at desktop width: words split at line ends in a wide column. Automatic hyphens now apply only under 64rem, where 200% and 250% text needs them.
- Type, inverted hierarchy at 250% text: headings capped by viewport width came out smaller than the body text on the phone. Heading sizes now have a floor of the body size.
- Layout, overlap at 200% text: the tabs sat outside the normal flow, wrapped to two lines and covered the last line of the folder above. Tabs are now in normal flow, so a wrapped tab pushes its sheet down.
- Components, chart labels: the value label for the compared mailbox ran into its ring, and the pooled label crossed the band's edge. Labels moved right and carry a halo in the folder colour.
- Components, one accent per chart: the pooled marker shared the accent with the selected mailbox. It is now a square in the secondary text colour; only the selected mailbox takes the accent.
- Hidden elements shown: the Play button and the reduced-motion note ignored the `hidden` attribute because of their display rules. A global `[hidden]` rule fixed both; QA's reduced-motion step now passes.

## Signs checked and not present

No gradients, glows, coloured shadows or blobs; one shadow, neutral and 2 px. No emoji or icons. Weights are 400 only (Big Caslon has one weight). No uppercase tracked labels, no italic, no negative tracking. Sentence case; no exclamation marks; no trailing periods on headings, labels or buttons. One primary action on the first screen. Numbers are set in Menlo or tabular figures. No looping motion; the only motion is the user-started, 4-step playback, which pauses on hidden tabs and is removed under reduced motion. Transitions name background-color and border-color.

## Template check

Swap the product name and the page no longer fits: the tabs name the thesis, our default-setting rerun and our tuned-SVM extension, the inspector lists the 4 cohort mailboxes, and the strip is drawn from this study's per-mailbox differences.

## QA

`node qa.mjs` ran 4 times. The first run failed 4 checks (a visually hidden status line and a squeezed label column at 200% text, a QA step selector that matched the wrong disclosure, the reduced-motion path); those reports are in qa/history/. The last run, on the final build, passed 40 of 40 checks, including both Lighthouse lab runs (performance 100, accessibility 100, CLS 0).
