# UI spec: Langevin mixture email foldering, rerun and extension

Written before the page code.

## Audience and job

Readers who know classification but not this thesis: the author, a reviewer, a student. In one visit they should learn what the thesis tested (sorting Enron email into folders with a Langevin mixture), how our rerun with libsvm's default settings compares with Table 2.5, what changed when the SVM's C was tuned, and they should be able to pick one mailbox, read its number with its evidence path, compare it with another mailbox or the pooled result, and download a case record that a bundled checker accepts.

Because the extension's result runs against the thesis ordering, the first screen leads with the question and the thesis result. The tuned SVM result sits in its own section, framed as a difference in SVM setup.

## Direction

- Product: a study page that files every claim under the setting it was measured in.
- Character: exact, unhurried, clerical.
- World: a 2001 corporate file room, manila folders, stamp-pad ink. The Enron mailboxes are the files.
- Moment: one dot strip of the tuned linear SVM minus the Langevin mixture per mailbox, with the pooled interval as a band. It is the only rich element.
- Signature: a manila folder tab on every section heading, naming the setting its claims come from (thesis, our default-SVM rerun, our tuned-SVM extension, our checks). Nowhere else.

## Type pairing

Big Caslon for headings (one weight, set at 400 to 500 sizes only), Verdana for text, labels and controls (the screen face of the corpus's era, wide and legible at small sizes), Menlo for figures, evidence paths and the chart labels, with tabular numerals. Fallbacks: Georgia, Tahoma, ui-monospace. Heading sizes are `max(em, min(rem, vw))`: capped by the viewport so a long word never overflows, with a floor just above the body size so headings never shrink below the text at 250%.

## Palette with contrast

Tinted warm paper neutrals, one accent (stamp-pad petrol ink `#09494e`, claimed in the design registry). Ratios from `python3 -m prt contrast website/palette.json`:

- Light: text `#1e1b16` on page `#f6f3ec` 15.49; secondary `#4a453b` 8.59; muted `#5f594d` on folder `#fffdf8` 6.83; text on tab `#eadbb2` 12.48; accent ink on folder 9.96; button text on accent 9.96; chart dots `#6f685b` 5.43 (ui); control border `#8a8273` 3.74 (ui).
- Dark: text `#efe9dd` on page `#181613` 14.94; muted `#ada593` on folder `#221f1a` 6.71; accent ink `#7cc8cc` on folder 8.59; button text on accent 8.8; chart dots 5.52 (ui); control border 4.18 (ui).

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Folders pad 24 (16 on phones). Space inside a folder is smaller than space between folders. Controls are 44px tall.

## Layout archetype

File drawer split. First screen: question and thesis result on the left, one folder on the right holding our default-SVM rerun (the positive control with its denominator) and the saved mechanism example, one action that jumps to the mailbox inspector. Below, one folder per setting in this order: thesis, our rerun, how close we came, our extension, the mailbox inspector, our checks, then disclosures for method, limits and not run, evidence, sources and licenses. Every block stacks to one column under 48rem.

## Signature visualisation

The dot strip in the inspector, drawn from the per-mailbox differences in claim C5 and the pooled difference and interval in claim C2, on one common axis in points with the zero line and the 2-point margin marked. Position on a common scale is the most accurately read encoding, so no bars. The selected mailbox takes the accent, the compared one a ring, the rest neutral dots. SVG text stays under 12 characters; the axis title is HTML.

## Control states

Mailbox radios (four real cohort mailboxes) and a compare select (pooled result or another mailbox). Default, hover (surface step), focus (3px accent outline), checked (accent fill with light text), disabled not used. Play steps through the 4 mailboxes once and stops; Pause and the hidden tab stop it. The export button downloads the case record. Preferences (mailbox and compare choice) are stored under `langevin-foldering-prefs` and read in try/catch.

## Motion

Only the playback, which is user-started, finite (4 steps at 1.6 s), pausable and stopped on hidden tabs. With reduced motion the Play button is hidden and the strip is static. Transitions name their properties (background-color, border-color), 120 ms ease-out. No entrance animation.

## Copy tone

Plain declarative sentences with denominators. Claim texts come from claims.json word for word; connecting copy holds no numbers of its own. No exclamation marks, no hype, sentence case, no trailing periods on labels or buttons.

## References and the decision each informed

1. Unslop, Damir Sokolovsky, CC BY 4.0, commit 620163e (credited in THIRD_PARTY_NOTICES.md): quiet chrome with one accent, richness only in the chart, no gradients or glows, weights 400 to 500, the template check.
2. W. S. Cleveland and R. McGill, "Graphical Perception", Journal of the American Statistical Association 79(387), 1984: a dot strip on one common scale instead of bars for the per-mailbox differences.
3. WCAG 2.2 success criteria 1.4.3, 1.4.11 and 1.4.10: the contrast floors in palette.json and the 200% and 250% text layouts.
4. The physical manila file folder with a third-cut tab: the signature, a tab per section naming its setting, so a reader can always see which setting a number belongs to.
