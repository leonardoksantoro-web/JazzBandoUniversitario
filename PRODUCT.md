# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Static HTML/CSS/JS, no build step and no backend of its own (user's choice, 2026-12-15). The data comes from an n8n webhook (scraping always on). A snapshot in `data/bandi.js` makes the page work offline, opened from file://. Planned deploy: GitHub Pages.

## Users

The primary users are PhD students and post-docs looking for their next position: a post-doc, a fixed-term researcher post (RTT/RTD), a research contract, a PhD place. They have little time. They know their field (SSD/GSD) and often want a specific region. A secondary audience is adjunct lecturers, tutors and graduates aiming for a PhD.

## Product Purpose

JazzBandoUniversitario gathers in one place the active calls (bandi) of every Italian university, public and private. Today these calls are scattered across hundreds of portals and noticeboards. The product succeeds when a researcher finds the call that fits them before it expires, without visiting 90 websites.

## Positioning

- It is free and open source, and its scraping runs automatically from several sources (MUR portal, PICA Cineca, bandiuniversita.it).
- bandiuniversita.it, its predecessor, is filled in by hand (about 40 active calls). JazzBandoUniversitario shows about 1,450.
- Expired calls disappear on their own: a call that expired on the 14th is no longer listed on the 15th.

## Operating Context

- The typical session is a quick check between other tasks, on a laptop or a phone.
- The user picks the type of contract, narrows by region, field or university, opens the detail and goes to the official call.
- The authoritative document is always the PDF or page of the call on the university's site. The product links to it and does not replace it.

## Capabilities and Constraints

- Filters: free-text search, call type, region (also from a clickable map of Italy), university, department, CUN area.
- Detail: title, university, department, area, SSD, contact person when present, contact email, publication date, deadline and time, places available, link to the call.
- Known limit: the contact person (first and last name) is almost always only inside the call's PDF. The product shows it only when the source provides it, and never makes it up.
- The department is present in only about 20% of the data.
- Research bodies (CNR, INAF, INFN) and AFAM institutions appear on the MUR portal. They have no region on the map.
- Language: Italian.

## Brand Commitments

- The name is JazzBandoUniversitario, part of the user's "Jazz" family of projects (see JazzCRM).
- Visual identity: the shared Jazz family system in DESIGN.md, "L'etichetta del disco" (owner decision 2026-12-18): Blue Note blue #0f4c9c, blue sidebar with the app switcher, round record-label mark, catalogue number JAZZ 001.

## Evidence on Hand

- Real data: `data/bandi.json`, 1,450 active calls on 2026-12-15.
- There are no testimonials, usage numbers or partnerships. Do not invent any.

## Product Principles

1. The deadline comes first: every call shows how much time is left.
2. Make it findable in a few gestures: type, place, field.
3. Stay faithful to the source: every call leads to the official document, and missing data is said to be missing.
4. Free and open: no account, no tracking.

## Accessibility & Inclusion

WCAG 2.1 AA: full keyboard navigation, including the map, which also has an equivalent region list.
