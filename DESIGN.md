---
name: JazzBandoUniversitario
description: Tutti i bandi universitari aperti in Italia, come un albo ufficiale finalmente leggibile.
colors:
  blu: "#0b3d6e"
  blu-scuro: "#072a4d"
  blu-medio: "#2f6aa3"
  su-blu: "#d7e5f3"
  timbro: "#b3261e"
  timbro-carta: "#fbeceb"
  carta: "#e6eef6"
  carta-2: "#f3f7fb"
  bianco: "#ffffff"
  inchiostro: "#1d1d1b"
  grigio: "#4f5b66"
  filetto: "#c9d6e3"
  focus-su-blu: "#f0b323"
  mappa-0: "#dfe6ed"
  mappa-1: "#b9cfe4"
  mappa-2: "#8db1d3"
  mappa-3: "#5c8dbd"
  mappa-4: "#2f6aa3"
  mappa-5: "#0b3d6e"
typography:
  display:
    fontFamily: "Titillium Web, system-ui, sans-serif"
    fontSize: "2rem"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Titillium Web, system-ui, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 700
    lineHeight: 1.2
  title:
    fontFamily: "Titillium Web, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 700
    lineHeight: 1.3
  body:
    fontFamily: "Titillium Web, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "tnum"
  body-small:
    fontFamily: "Titillium Web, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.45
  label:
    fontFamily: "Titillium Web, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 700
    lineHeight: 1.45
  protocollo:
    fontFamily: "Titillium Web, system-ui, sans-serif"
    fontSize: "0.6875rem"
    fontWeight: 400
    letterSpacing: "0.08em"
rounded:
  r: "4px"
  timbro: "3px"
  pill: "999px"
spacing:
  s1: "4px"
  s2: "8px"
  s3: "12px"
  s4: "16px"
  s5: "24px"
  s6: "32px"
  s7: "48px"
components:
  testata:
    backgroundColor: "{colors.blu}"
    textColor: "{colors.bianco}"
    padding: "24px 32px"
  cerca-input:
    backgroundColor: "{colors.bianco}"
    textColor: "{colors.inchiostro}"
    rounded: "{rounded.r}"
    height: "56px"
    padding: "0 16px 0 52px"
  chip:
    backgroundColor: "{colors.bianco}"
    textColor: "{colors.inchiostro}"
    typography: "{typography.body-small}"
    rounded: "{rounded.pill}"
    height: "34px"
    padding: "0 12px"
  chip-pressed:
    backgroundColor: "{colors.blu}"
    textColor: "{colors.bianco}"
  campo-select:
    backgroundColor: "{colors.bianco}"
    textColor: "{colors.inchiostro}"
    rounded: "{rounded.r}"
    height: "40px"
    padding: "0 12px"
  timbro:
    textColor: "{colors.blu}"
    rounded: "{rounded.timbro}"
    height: "76px"
  timbro-urgente:
    backgroundColor: "{colors.timbro-carta}"
    textColor: "{colors.timbro}"
  etichetta:
    backgroundColor: "{colors.carta}"
    textColor: "{colors.blu-scuro}"
    typography: "{typography.label}"
    rounded: "{rounded.r}"
    padding: "1px 8px"
  etichetta-tipo:
    backgroundColor: "{colors.blu}"
    textColor: "{colors.bianco}"
  primario:
    backgroundColor: "{colors.blu}"
    textColor: "{colors.bianco}"
    rounded: "{rounded.r}"
    height: "48px"
    padding: "0 16px"
  primario-hover:
    backgroundColor: "{colors.blu-scuro}"
  secondario:
    backgroundColor: "{colors.bianco}"
    textColor: "{colors.blu}"
    rounded: "{rounded.r}"
    height: "40px"
  altri:
    backgroundColor: "{colors.bianco}"
    textColor: "{colors.blu}"
    rounded: "{rounded.r}"
    height: "44px"
    padding: "0 24px"
  altri-hover:
    backgroundColor: "{colors.blu}"
    textColor: "{colors.bianco}"
---

# Design System: JazzBandoUniversitario

## Overview

**Creative North Star: "Albo ufficiale"**

The university noticeboard made legible. Every call (bando) carries what a real albo d'ateneo carries: a source and protocol number, an affixing date, and a deadline stamp. Unlike the real thing, the list is ordered by time left. The page is a dense working tool in Operate mode, not a showcase: one solid institutional-blue masthead holding the name and the search, pale "carta" bands for the work zones, near-black ink on white for the records.

Depth is paper, not light: 1px rules (filetti), a 2px blue underline under the results heading, flat fills. The one expressive device is the timbro, a double-bordered stamp with the days left in tabular figures, which turns red when a call closes within seven days and tilts slightly only in the detail panel. The world rejects the white-card job board with sidebar filters and the unreadable PA portal.

**Key Characteristics:**
- Solid institutional blue masthead; white body; azure "carta" bands for filters and selected states.
- One type family (Titillium Web 400/700), tabular figures everywhere.
- 1px filetti, no shadows.
- The timbro is the signature: double border, blue by default, red only for deadlines of 7 days or less.
- Protocol line (source in bold blue, then scheda number and affixing date) in small tracked capitals on every record.

## Colors

Institutional blue and paper azure carry the whole page; red exists only as a stamp of urgency.

### Primary
- **Blu istituzionale** (blu): the masthead, the detail panel header, the primary button, pressed chips, the type tag, the results-heading rule, links, and the timbro border. The colour of the institution.
- **Blu notte** (blu-scuro): hover for the primary and the close button, the focus ring on light surfaces, text on carta tags.
- **Blu medio** (blu-medio): hover border on chips and fields; step 4 of the map.

### Secondary
- **Rosso timbro** (timbro) with **Carta timbro** (timbro-carta) as its fill: the urgent timbro only (deadline within 7 days). Nothing else is red.

### Neutral
- **Carta azzurra** (carta): the filter band, active-filter pills, tags, the selected row.
- **Carta chiara** (carta-2): row hover, the map box, the footer.
- **Bianco** (bianco): page ground, inputs, chips at rest.
- **Inchiostro** (inchiostro): body text and titles.
- **Grigio archivio** (grigio): secondary text (place, counts, notes, field labels in the detail sheet).
- **Filetto** (filetto): every 1px rule and resting border.
- **Azzurro su blu** (su-blu): secondary text on the blue masthead and counts inside pressed chips.
- **Ambra focus** (focus-su-blu): the focus outline only, and only inside blue surfaces (masthead, detail header), where the dark-blue ring would vanish.

### Choropleth
- **Mappa 0 to 5**: a six-step single-hue blue ramp from mappa-0 (no calls) to mappa-5 (equals blu). Region strokes are white; a hovered or selected region gets a 2.5px inchiostro stroke, and other regions drop to 35% opacity once one is chosen. Counts on steps 4 and 5 turn white.

### Named Rules
**The Red Stamp Rule.** Rosso timbro marks a deadline within 7 days and nothing else: no red buttons, red errors, or red accents.

**The One Blue Rule.** Every interactive emphasis is blu or a shade of it. There is no second accent hue.

## Typography

**Display Font:** Titillium Web (with system-ui, sans-serif), self-hosted 400 and 700.
**Body Font:** Titillium Web, same family.

**Character:** One technical, slightly institutional sans-serif in two weights, with tabular numerals site-wide so counts, dates and days left line up like a register.

### Hierarchy
- **Display** (700, 2rem, line-height 1): the wordmark only, "JazzBando" in 700 followed by "Universitario" in 400. 1.625rem below 860px.
- **Headline** (700, 1.375rem, 1.2): the results count heading, the detail title (balanced wrapping), the empty-state message. The search input text uses this size too.
- **Title** (700, 1.0625rem, 1.3): record titles in the list, clamped to two lines.
- **Body** (400, 1.0625rem, 1.45): base text. Long prose such as the description is capped at 65ch.
- **Body small** (400, 0.9375rem): place lines, chips, selects, the detail sheet, the panel header.
- **Label** (700, 0.8125rem): field labels and chip-family names in blu, tags.
- **Protocollo** (400, 0.6875rem, uppercase, 0.08em tracking): the protocol line, with the source in 700 blu.

### Named Rules
**The Register Rule.** Numbers are always tabular (`font-variant-numeric: tabular-nums` on body). Counts, dates and days left must align.

**The Two Weights Rule.** Only 400 and 700 ship. Hierarchy comes from size, weight and colour, never from a third weight or a second family.

## Layout

A full-bleed three-band structure, each band with content capped at 1440px and 32px side padding: blue masthead (name and count on the left, search filling the rest), carta filter band (chip families in a wrapping row, then four selects plus "Azzera"), white body. The body is a two-column grid: the list (fluid) and a 420px right column (340px under 1100px) that sticks 16px from the top and holds the map, which the detail panel replaces.

The spacing scale is 4, 8, 12, 16, 24, 32, 48 px (s1 to s7). Rows use 16px vertical padding and a 92px timbro column. The density is high on purpose: the typical session is a quick check.

Responsive: below 860px the masthead stacks, the chip row becomes one horizontally scrolling line with a fade-out mask on the right, the right column moves above the list, the map hides behind a "Mappa per regione" toggle, and the detail panel becomes a fixed full-screen sheet. Selects go 4, then 2 (under 1100px), then 1 (under 360px), and 2 between 360 and 520px.

## Elevation & Depth

Completely flat. There are no shadows. Depth is conveyed by tone and rules: the blue masthead, the carta bands, the 1px filetto borders, and the 2px blu rule under the results heading. Sticky elements (the right column, the detail header) rely on solid fills, not shadows.

### Named Rules
**The Paper Rule.** Separation uses 1px filetti or a tonal band, never a shadow or a blur.

## Shapes

Gently squared corners at 4px (r) on inputs, buttons, tags, panels and active-filter pills. Two exceptions carry meaning: the type chips are full pills (999px), which marks them as toggles, and the timbro has a 3px corner with a 3px double border, like a rubber stamp. The timbro rotates -2deg only in the detail panel; in the list it stands straight. Icons are inline SVG line glyphs, 2px stroke with round caps, sized 1.1em in currentColor.

## Components

### Buttons
Plain and institutional.
- **Primary ("Vai al bando ufficiale"):** solid blu, white 700 text, 48px min-height, 4px corners, a trailing external-link icon; hover blu-scuro. One per detail.
- **Secondary ("Scheda su MUR"):** white with a 1px filetto border, blu text at body-small, 40px; the border turns blu on hover.
- **Outline ("Mostra altri", "Mappa per regione"):** white, 1px blu border, blu 700 text; "Mostra altri" inverts to solid blu on hover.
- **Text ("Azzera i filtri"):** blu underlined text, no fill.
- **Close (detail header):** transparent on blu, 1px white border at 50% alpha, icon plus "Chiudi"; hover blu-scuro.

### Chips
- **Style:** white pill, 1px filetto border, 34px tall, body-small, with a count in grigio at label size. Grouped in families, each led by a blu 700 label (Dottorato, Ricerca, Ruolo, Didattica, Altri).
- **State:** pressed (`aria-pressed="true"`) is solid blu with white text and an su-blu count; hover sets the border to blu-medio; disabled sits at 45% opacity.
- **Active filters ("attivo"):** 28px, 4px corners, carta fill, filetto border, label size; the border turns blu on hover; clicking removes the filter.

### Tags (etichette)
Small 4px-cornered labels below each record. The type tag is solid blu with white text. Region and SSD tags are carta with blu-scuro text.

### Inputs / Fields
- **Search:** 56px white field set directly on the blue masthead, no border, 4px corners, headline-size text, blu search icon inset on the left. 48px and body size on mobile.
- **Selects and the department field:** 40px, 1px filetto border, 4px corners, body-small; hover border blu-medio. Labelled above in blu 700 label type.
- **Focus:** a 3px blu-scuro outline at 2px offset everywhere; inside blue surfaces it switches to ambra (focus-su-blu).

### Record row (riga)
A full-width button: a timbro column (92px, 72px on mobile) and a text stack of title (2-line clamp), university and department in grigio, the protocol line, then tags. Separated by a 1px filetto bottom rule with no card. Hover is carta-2 and the selected row (`aria-current`) is carta.

### Timbro (signature)
The deadline stamp. A 76px-tall box (64px on mobile) with a 3px double blu border, showing the days left (or "oggi") in 700 at 1.75rem with tight tracking, and the date (dd/mm) below at 0.6875rem. Deadlines within 7 days add `.urgente`: timbro-red border and text on a timbro-carta fill. In the detail panel it grows to 112 by 92px and tilts -2deg next to "Scade il … alle …". It is decorative (`aria-hidden`); the same facts are given in text nearby.

### Map of Italy (mappa)
An SVG choropleth of regions in the right column, inside a carta-2 box with a 1px filetto border. The fill follows the six mappa steps, with bold counts placed on each region. A five-swatch legend runs from "meno" to "più bandi". Clicking a region filters by it; clicking again clears the filter.

### Detail panel (dettaglio)
A white panel with a 1px filetto border that replaces the map in the right column and scrolls on its own. It has a sticky blu header carrying the protocol line and "Chiudi". The body holds the balanced headline, the tilted timbro with the deadline sentence, the actions, and a two-column definition sheet (128px term column in grigio, filetto rules). Missing source data is shown in italic grigio ("manca"), never invented. It is a full-screen sheet on mobile.

### Navigation
There is no navigation bar. The masthead is the only chrome; the footer is a carta-2 band of label-size grigio notes on source and authority.

## Do's and Don'ts

### Do:
- **Do** put every record behind a timbro, red only when 7 days or fewer remain.
- **Do** give every record its protocol line: source in bold blu, scheda number, affixing date.
- **Do** separate with 1px filetto rules and carta bands; keep the 2px blu rule as the one heavy line, under the results heading.
- **Do** keep numbers tabular and type in Titillium Web 400/700 only.
- **Do** switch the focus ring to ambra on blue surfaces, so focus stays visible there.
- **Do** show missing data as missing ("manca", italic grigio), never as a guess.

### Don't:
- **Don't** use rosso timbro for anything but the urgent deadline stamp.
- **Don't** add shadows, blurs or floating cards; records are rows on paper, not white cards.
- **Don't** move filters into a sidebar; they live in the carta band under the masthead.
- **Don't** tilt the timbro in the list; the -2deg rotation belongs to the detail panel only.
