# English Homepage Narrative Carousel — Design

**Date:** 2026-11-22  
**Status:** approved

## Intent

The English homepage should explain Lumnik before the visitor reaches the long-form sections:
existing applications remain useful, Lumnik gathers their scattered facts into business-domain
entities, declarative manifests build the plumbing, and the entities serve people and systems.

The English carousel is a sibling of the French one, not a literal translation. It keeps the same
light, structure and three-step narrative while using native English copy and anglophone examples.

## Visual sequence

1. **Existing systems become business-domain entities.** `CMMS`, `ERP`, `SPREADSHEET`, `DMS`
   and `KAFKA` feed Lumnik. ERP and Spreadsheet carry a positive `LEGACY ✓ RUNNING` badge.
   Inside `DOMAIN · MAINTENANCE`, `ASSET A-17` and `WORK ORDER 204` combine facts from several
   sources. Other domains are suggested in the background.
2. **Declarative manifests build the plumbing.** The headline is `YOU DECLARE. LUMNIK CONNECTS.`
   A Kubernetes-style `lm` terminal shows `Connector`, `Entity`, `App`, `SearchIndex` and a YAML
   manifest with `scope: maintenance`. The generated architecture ends in `BUSINESS APP`,
   `AI CHAT` and `SEARCH`.
3. **One domain serves many uses.** The headline is `ONE DOMAIN. MANY WAYS OUT.` Entities feed
   a real-looking dark-plum PWA and `REST API`, `EXPORTS`, `TEXT-TO-SQL`, `IDENTITY SEARCH`.
   The phone shows `Asset A-17`, `Leeds plant`, and `Decision required · Approve work order`.

All three images use the French visual family: midnight plum, cool violet, warm ivory-gold light,
refined 2.5D editorial diagrams, restrained glass/paper textures and no generic AI imagery.

## Homepage integration

Use the French carousel behavior and page rhythm: a shortened single-column hero followed by the
full-width visual stage. Keep the existing English H1, supporting copy, proof pills and CTAs. The
carousel provides arrows, dots, keyboard navigation, touch swipe, an eight-second autoplay that
stops after interaction, reduced-motion support and a useful first-slide fallback without
JavaScript. Controls appear only after JavaScript initializes.

Each PNG receives concise native-English alt text and an HTML caption. Images remain whole at
16:9 and are never cropped.

## Constraints and non-goals

- Native HTML, CSS and JavaScript; no Bootstrap dependency.
- English copy is composed in English, not mechanically translated.
- Do not modify the French repository.
- Do not change sections after the homepage hero.
- Preserve the shared visual language, typography and existing static-site deployment.
- Generate new English PNGs; do not paint English text over the French files.

## Verification

- Existing structural suite plus focused carousel structure and behavior tests.
- Desktop and 390 px Chromium rendering.
- Button, dot, keyboard, swipe, autoplay, hover-stop, reduced-motion and no-JavaScript checks.
