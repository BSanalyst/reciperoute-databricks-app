# RecipeRoute Build Plan

## Phase 0: Project Scaffold

Goal: Create a clean repository and Databricks App-compatible application shell.

Deliverables:

- Streamlit application entry point.
- `app.yaml`.
- `requirements.txt`.
- database connection service.
- five workflow screens/tabs.
- SQL directory structure.
- basic test structure.

No full functionality is required yet.

---

## Phase 1: Working Vertical Slice With Seed Data

Goal: Prove the signature product journey using seeded recipes and one configured shop.

Required journey:

1. Display seeded recipes.
2. Create or select a shopping trip.
3. Select at least two recipes.
4. Set requested servings.
5. Display aggregated ingredient requirements.
6. Allow pantry deductions.
7. Choose a seeded supermarket.
8. Generate aisle-ordered shopping route using SQL.
9. Save/display the final checklist.
10. Correct one item's store location.
11. Regenerate the route and visibly show the updated position.

Required seed content:

- At least three recipes.
- At least twelve canonical shopping items.
- One store with six or more walking sections.
- One deliberately misplaced item corrected during the demo.

Excluded from Phase 1:

- URL scraping;
- AI parsing;
- free-text ingredient parsing;
- authentication;
- pricing;
- Genie;
- Lakeflow Jobs.

---

## Phase 2: Manual Recipe Creation

Goal: Make the app useful beyond demo data.

Deliverables:

- Create a new recipe manually.
- Enter recipe name and base servings.
- Add structured ingredient rows using existing shopping items.
- Save recipe.
- Include newly created recipe in a trip.

---

## Phase 3: URL Metadata and Reuse

Goal: Allow online recipes to be recorded and reused without repeated extraction.

Deliverables:

- Optional source URL on recipe.
- Normalised URL logic.
- Warn when an existing saved recipe has the same URL.
- Reuse saved recipe.

Still excluded unless separately verified:

- live webpage retrieval;
- automatic ingredient extraction.

---

## Phase 4: Optional URL Import Feasibility Spike

Goal: Determine whether selected recipe websites can be accessed from Databricks Free Edition App networking.

Deliverables:

- Document tested URL(s).
- Document success/failure.
- Add live extraction only if reliable and appropriate.

This phase must not block the contest MVP.

---

## Phase 5: Contest Polish

Deliverables:

- Attractive mobile-friendly shopping route.
- Clear README setup instructions.
- Sample data installation.
- Demo script.
- Short Community article.
- 2–5 minute walkthrough video.
