# English Homepage Narrative Carousel Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Generate three native-English narrative images and replace the English homepage hero record with the same accessible full-width carousel pattern as the approved French site.

**Architecture:** Three English PNGs carry the visual narrative while semantic HTML captions preserve meaning outside the images. `index.html` owns the no-JavaScript fallback, `styles.css` owns the responsive stage, and a page-specific `carousel.mjs` owns navigation, autoplay and swipe while exporting pure decisions for Node tests.

**Tech Stack:** OpenAI ImageGen, static HTML, CSS, native ES modules, Node `node:test`, Python `unittest`

**Spec:** `docs/superpowers/specs/2026-11-22-homepage-carousel-en-design.md`

## Global Constraints

- Compose the image text and HTML copy natively in English; do not mechanically translate the French files.
- Match the French image family while using the exact English content approved in the spec.
- Use HTML, CSS and JavaScript only; add no Bootstrap or other dependency.
- Keep the existing English H1, supporting copy, proof pills, CTAs and all sections after the hero.
- Keep every PNG whole at 16:9; never crop labels.
- Autoplay interval is 8,000 ms and stops permanently after hover, focus or deliberate navigation.
- `prefers-reduced-motion: reduce` disables autoplay and animated transitions.
- Do not modify `lumnik-site`.

## Review Focus

- Generated English text: all labels are correctly spelled and natural, with no French residue; Task 1 visually inspects every asset.
- JavaScript unavailable: slide 1 and its caption remain visible while inert controls stay hidden; Task 2 pins the fallback.
- Mobile width: the complete image, hero copy and CTAs fit a real 390 px CSS viewport; Task 4 measures and captures it.
- Keyboard, touch and autoplay: indices wrap, short drags do nothing, and interaction stops the timer; Task 3 pins decisions and Task 4 exercises the browser.
- Reduced motion: autoplay and transition are both disabled; Tasks 2–4 cover CSS, policy and runtime behavior.

---

### Task 1: Generate and select the three English visual assets

**Files:**
- Create: `images/en/slide-01-business-domain.png`
- Create: `images/en/slide-02-declarative-plumbing.png`
- Create: `images/en/slide-03-many-ways-out.png`
- Reference only: `../lumnik-site/images/fr/slide-01-entites-metier-v2.png`
- Reference only: `../lumnik-site/images/fr/slide-02-kinds-tuyauterie-v3.png`
- Reference only: `../lumnik-site/images/fr/slide-03-metier-plusieurs-sorties-v2.png`

**Interfaces:**
- Consumes: the approved English text in the spec and the three final French images as style/composition references.
- Produces: three 16:9 PNGs with the exact semantic content required by Tasks 2 and 4.

- [ ] **Step 1: Generate slide 1 as a native-English sibling**

Use ImageGen with the French slide 1 as a composition/style reference. Require `CMMS`, `ERP`, `SPREADSHEET`, `DMS`, `KAFKA`, `LEGACY ✓ RUNNING`, `LUMNIK`, `DOMAIN · MAINTENANCE`, `ASSET A-17`, `WORK ORDER 204`, provenance tags and dim `QUALITY`, `LOGISTICS`, `FINANCE` domains.

- [ ] **Step 2: Inspect slide 1 and iterate once only if a required label, relationship or visual hierarchy is wrong**

Save the selected result as `images/en/slide-01-business-domain.png`.

- [ ] **Step 3: Generate slide 2 as a native-English sibling**

Use the French slide 2 as reference. Require the headline `YOU DECLARE. LUMNIK CONNECTS.`, the two-pane `lm` terminal, `Connector`, `Entity`, `App`, `SearchIndex`, readable Kubernetes-style YAML with `scope: maintenance`, and generated `CONNECTORS`, `ASSET`, `WORK ORDER`, `BUSINESS APP`, `AI CHAT`, `SEARCH` architecture.

- [ ] **Step 4: Inspect slide 2 and iterate once only if required text or manifest causality is wrong**

Save the selected result as `images/en/slide-02-declarative-plumbing.png`.

- [ ] **Step 5: Generate slide 3 with the real PWA visual language**

Use the French slide 3 and `../lumnik/docs/apps/img/pwa-03-detail.png` as references. Require `ONE DOMAIN. MANY WAYS OUT.`, `ASSET A-17`, `WORK ORDER 204`, a dark-plum phone screen with `Leeds plant`, `Decision required`, `Approve work order`, `Sources and differences`, plus `REST API`, `EXPORTS`, `TEXT-TO-SQL`, `IDENTITY SEARCH`.

- [ ] **Step 6: Inspect slide 3 and iterate once only if required text, PWA fidelity or output relationships are wrong**

Save the selected result as `images/en/slide-03-many-ways-out.png` and verify all three files are 16:9 PNGs.

- [ ] **Step 7: Commit the approved English assets**

```bash
git add images/en docs/superpowers/specs/2026-11-22-homepage-carousel-en-design.md docs/superpowers/plans/2026-11-22-homepage-carousel-en.md
git commit -m "feat: add English homepage narrative visuals"
```

### Task 2: Semantic English hero and responsive visual stage

**Files:**
- Modify: `tests/site_structure_test.py`
- Modify: `index.html`
- Modify: `styles.css`

**Interfaces:**
- Consumes: Task 1’s three selected PNGs and the existing hero copy/styles.
- Produces: one `[data-carousel]` region containing three slides, previous/next controls, three dots and a polite status region for Task 3.

- [ ] **Step 1: Write failing structure and no-JavaScript tests**

Assert exact image order; one eager first image; two lazy images; meaningful dimensions/alt/captions; region/roledescription; controls/dots/status; slide 1 visible and slides 2–3 hidden; controls hidden by default and displayed only under `[data-carousel-ready]`.

- [ ] **Step 2: Run the focused tests and verify failure**

Run: `python3 -m unittest tests.site_structure_test.HomepageTest.test_homepage_hero_has_the_three_slide_accessible_carousel tests.site_structure_test.HomepageTest.test_carousel_first_slide_is_the_no_javascript_fallback -v`

Expected: FAIL because the English hero still contains the P-1008 record.

- [ ] **Step 3: Replace the hero record with native-English carousel markup**

Preserve the existing H1, supporting sentence, proof list and CTA labels. Use concise English captions, exact `1672 × 941` dimensions, `fetchpriority="high"` on slide 1 and lazy loading on slides 2–3. Reference `carousel.mjs` only from `index.html`.

- [ ] **Step 4: Add the responsive stage styles**

Port only the approved carousel-specific French rules: single-column hero, 16:9 `object-fit: contain`, external controls, mobile sizing, ready-state controls and reduced-motion overrides. Retain the English site’s existing shared visual tokens.

- [ ] **Step 5: Run the focused and full structure suites**

Run: `python3 -m unittest tests.site_structure_test.HomepageTest.test_homepage_hero_has_the_three_slide_accessible_carousel tests.site_structure_test.HomepageTest.test_carousel_first_slide_is_the_no_javascript_fallback -v && python3 -m unittest tests.site_structure_test -v`

Expected: PASS.

- [ ] **Step 6: Commit the semantic stage**

```bash
git add index.html styles.css tests/site_structure_test.py
git commit -m "feat: add English homepage carousel stage"
```

### Task 3: Carousel navigation and interaction behavior

**Files:**
- Create: `carousel.mjs`
- Create: `tests/js/carousel.test.mjs`

**Interfaces:**
- Consumes: Task 2’s `data-carousel*` elements.
- Produces: `wrapIndex`, `swipeDelta`, `allowsAutoplay`, and `initCarousel` with the same stable behavior as the French carousel.

- [ ] **Step 1: Write failing pure behavior tests**

Pin wrapping in both directions, `RangeError` for zero slides, the 48 px swipe threshold and reduced-motion autoplay policy.

- [ ] **Step 2: Run the focused Node test and verify `ERR_MODULE_NOT_FOUND`**

Run: `node --test tests/js/carousel.test.mjs`

- [ ] **Step 3: Implement the pure decisions and make the focused tests pass**

- [ ] **Step 4: Add failing runtime-contract tests before implementing `initCarousel`**

Pin the page-specific module, 8,000 ms interval, media query, ARIA-current updates, ready state, arrows, pointer events, hover and focus stop.

- [ ] **Step 5: Implement `initCarousel` minimally**

Expose one slide, update status/dots, bind buttons/dots/keyboard/swipe, start allowed autoplay, stop it permanently after interaction, return cleanup, and auto-initialize safely only in a document.

- [ ] **Step 6: Run all JavaScript and structure tests**

Run: `node --test 'tests/js/*.test.mjs' && python3 -m unittest tests.site_structure_test -v`

Expected: PASS.

- [ ] **Step 7: Commit the behavior**

```bash
git add carousel.mjs tests/js/carousel.test.mjs
git commit -m "feat: make English homepage carousel interactive"
```

### Task 4: Browser verification and final review

**Files:**
- Modify only for defects observed: `index.html`, `styles.css`, `carousel.mjs`, owning tests

**Interfaces:**
- Consumes: the complete carousel from Tasks 1–3.
- Produces: visually and behaviorally verified English homepage.

- [ ] **Step 1: Serve locally and inspect desktop plus 390 px Chromium**

Verify complete uncropped PNGs, readable hero, captions/controls, no horizontal overflow and unchanged following sections.

- [ ] **Step 2: Exercise button, dot, keyboard, swipe and autoplay states**

Verify one-step movement, wrapping, eight-second advance and permanent stop after interaction.

- [ ] **Step 3: Exercise reduced motion and no-JavaScript fallback**

Verify no autoplay/animation under reduced motion; without JavaScript, slide 1 and hero actions remain visible while controls remain hidden.

- [ ] **Step 4: Fix observed defects through RED→GREEN only**

- [ ] **Step 5: Run the final gate**

Run: `node --test 'tests/js/*.test.mjs' && python3 -m unittest tests.site_structure_test -v && git diff --check`

Expected: all tests PASS and `git diff --check` emits no output.
