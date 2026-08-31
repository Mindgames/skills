---
name: html-artifacts
description: "Create polished, human-readable HTML artifacts for documentation, status pages, explainers, architecture shareouts, reports, and internal pages. Use for requested HTML artifacts, pages, reports, sites, or views; Markdown-to-HTML presentation; publishing; or artifact UI and design improvements."
---

# HTML Artifacts

## Core Rule

Create a purpose-written source HTML artifact directly. Do not blindly convert
Markdown into HTML, and do not create a generator when a single direct HTML
file will do the job.

An HTML artifact is a designed communication surface for humans. It should explain what matters, show current status, and let readers go deeper only when they need implementation detail.

Default to direct, readable HTML source using semantic elements and a
minimal class surface. Prefer Pico CSS, a vendored Pico-compatible stylesheet,
or another tiny semantic CSS baseline so the page can rely on native
`header`, `main`, `section`, `article`, `nav`, `table`, `details`, `summary`,
`button`, and form styling instead of custom utility classes. Add custom CSS
only for layout, spacing, visual hierarchy, and artifact-specific components
that Pico/native HTML cannot express clearly.

## Workflow

1. Establish the audience and use case before editing.
   - Who reads it: leadership, product, engineering, ops, customers, or mixed internal team.
   - What they need first: decision, status, rollout risk, system understanding, comparison, plan, or evidence.
   - What they may need later: source paths, exact contracts, commands, issues, PRs, logs, or validation.

2. Read the relevant source material.
   - Inspect repo docs, code paths, issues, PRs, screenshots, and existing generated pages before writing.
   - Treat implementation docs and code as evidence, not as copy to paste into the page.
   - Keep source references near the bottom unless they are essential to the main story.

3. Hand-author the page structure.
   - Lead with the human framing: what this is, why it matters, and what changed.
   - Put outcome/capability/business meaning before technical details.
   - Keep dense API, code, and source-path sections lower on the page.
   - Put references, source paths, raw docs, and validation commands in a bottom reference section.
   - Write the source HTML file directly. Avoid Markdown-to-HTML generators,
     Python page emitters, JSX build steps, and template engines unless the
     artifact is part of an already-established site build.
   - Start with Pico or class-light semantic HTML before adding custom classes.

4. Add visuals when they clarify the artifact.
   - Use generated bitmap images, product screenshots, diagrams, or flowcharts when they make system behavior easier to understand.
   - Prefer visuals that show the real product/system state, lifecycle, capability map, or before/after flow.
   - Avoid decorative blobs, vague stock imagery, and fake dashboards that do not explain anything.

5. Verify locally in a browser.
   - For a standalone local HTML artifact, open the exact source file or built
     file directly in the browser from disk. Do not start a dev server, static
     server, preview server, or HTTP server just to view a local HTML artifact.
   - Use a local URL only when the artifact is part of an existing app/site build,
     depends on route handling or browser security behavior that cannot work from
     disk, or the user explicitly asks for served verification.
   - Check first viewport, middle sections, bottom references, image loading, and mobile/narrow layout.
   - Fix content ordering if non-technical readers hit implementation details too early.

6. Publish only after the local page is approved or the user asks for it.
   - Commit the hand-authored source HTML and assets.
   - If the repo publishes a generated output folder, add an explicit static-copy path so the purpose-written page is copied unchanged.
   - Wait for the deployment workflow and verify the live route in a browser.

## Page Shape

Use this order unless the artifact has a better reason to differ:

1. Top bar: artifact family, concise nav, links to index/references.
2. Hero: clear title, short explanation, key status pills, primary visual or status panel.
3. Short version: one paragraph that a busy person can understand.
4. Audience impact: what this means for each group.
5. Capabilities/outcomes: what the change unlocks or why it matters.
6. What changed: before/after comparison without too much code.
7. Runtime/system path: flowchart or staged explanation.
8. Operational state: rollout, blockers, owners, risks, next checks.
9. Technical detail: API operations, schemas, commands, source-order rules, failure semantics.
10. Review checklist: what must be true before rollout/share.
11. References: source paths, issues, PRs, docs, external references, validation commands.

If the artifact is an index/home page, start by briefly explaining the product/ecosystem before listing sections.

## Writing Rules

- Write for the least technical relevant reader first, then provide depth.
- Use exact names only when they help recognition or debugging.
- Do not make marketing copy for internal docs.
- Do not lead with code, file paths, tables, or issue lists unless the audience is explicitly only engineers.
- Name the current status plainly: active, temporary, blocked, open, done, deprecated, or compatible.
- Explain why a technical change matters to humans.
- Keep source references at the bottom unless they are central to the argument.
- Link deeper docs instead of dumping every schema or contract into the overview.
- Use concise cards for scanning, not walls of prose.
- Prefer tables for exact contract details, operation lists, rollout state, and references.
- If the user corrects content ordering, reorder the artifact around reader comprehension, not around implementation sequence.
- When showing current progress, include exact status labels and dates where useful: active, temporary, still open, verified, merged, deployed.
- Keep the artifact's visible title aligned with the real scope. If the work covers a broader migration than one library or implementation detail, use the broader title and explain the library in the body.

## Visual And Layout Rules

- Use restrained, operational UI: readable, calm, information-dense, and not marketing-heavy.
- Use real screenshots, generated bitmap system maps, or flowcharts for complex concepts.
- Put visuals close to the concept they explain.
- Keep headings literal and broad enough for the actual scope.
- If a title over-focuses on one implementation detail, broaden it.
- Use stable spacing, responsive grids, and predictable section rhythm.
- Keep cards simple; do not nest cards inside cards.
- Prefer semantic containers styled by Pico/native HTML over custom card
  frameworks. Use a class only when it buys clear reusable layout or state.
- Avoid one-note palettes and decorative gradients/orbs.
- Keep text within containers at desktop and mobile widths.
- Do not use negative letter spacing.
- Use code styling only for exact commands, paths, method names, event names, and IDs.
- Make images load from repo-local assets and verify their paths after publishing/building.

## Technical Implementation

- A single direct source HTML file is the default artifact format.
- Use Pico CSS, a vendored Pico-compatible stylesheet, or a similarly tiny
  semantic CSS baseline when dependencies are allowed. For private/internal
  pages where CDN access is acceptable, a Pico CDN link is fine. For offline,
  long-lived, or security-sensitive artifacts, vendor the CSS locally or inline
  the small subset that is actually used.
- Keep custom CSS small and purposeful. Do not build a class-heavy design system
  inside a one-off artifact.
- Inline CSS is acceptable for portable artifacts, but prefer the smallest
  amount of CSS needed on top of Pico/native HTML.
- Use semantic HTML: `header`, `main`, `section`, `aside`, `figure`, `table`, `nav`.
- Use relative links that work from the deployed path.
- Give images useful `alt` text.
- Keep generated or built output separate from source HTML.
- Standalone local HTML artifacts should not require any running server. Prefer
  direct browser file-open checks, static HTML parsing, link/anchor checks, and
  layout inspection from the file path.
- If a repo has a build/publish step, copy the direct source HTML unchanged into
  the published output. Do not make the builder regenerate the page from
  Markdown or synthesize the artifact from a large Python/JS generator unless
  the user explicitly asks for a generated artifact family.
- If publishing to GitHub Pages or another static host, verify the deployed route, not only the local source file.
- If GitHub Pages deploys from `main`, merge/push to the branch that actually triggers Pages before giving a final public link.
- If the Pages site is private, unauthenticated `curl` may return a GitHub sign-in page. Verify with an authenticated browser and say the site is private.
- If the deployed browser view still shows old content after a successful workflow, hard-refresh before assuming the deployment failed.

## Publishing Pattern

Use this pattern for repos with generated static output:

1. Keep the source artifact in a durable source path, for example `html/contracts/page.html`.
2. Keep images in a durable assets path, for example `html/assets/*.png`.
3. Put the real page code in that source HTML file, not in the build script.
4. Update the build/publish script to copy source HTML and assets into the published output unchanged.
5. Run the build locally and check the output route directly.
6. Merge through the repo's normal path, wait for the deploy workflow, then open the live URL.

Do not place the only real copy of the artifact inside a generated output folder.
Do not hide the artifact in a generator unless the generator is the product
being built.

## Validation Checklist

Before calling the artifact done:

- The source HTML is hand-authored for the purpose.
- The artifact source is direct HTML unless there is a clear, documented reason
  to use an existing build system.
- Pico or another semantic CSS baseline is used where it reduces custom CSS and
  class noise.
- Custom CSS/classes are minimal and easy to audit.
- The first viewport states what the page is and why it matters.
- Non-technical readers see impact/capabilities before API/code details.
- Technical readers can still drill into contracts, source paths, issues, PRs, and validation near the bottom.
- Images render locally and on the built/deployed path.
- The page works at narrow and desktop widths.
- Links use correct relative paths for the deployment root.
- Local checks pass, such as `git diff --check`, HTML parsing, link/anchor
  checks, direct file-open browser inspection, and static build commands only
  when an existing build is actually in scope.
- No dev/static/preview server was started for a standalone local HTML artifact.
- If deployed behind auth, verify in an authenticated browser and say that unauthenticated checks redirect.
- The deployed page title and key headings match the reviewed source, not stale browser cache.
- The public/private accessibility state is explicit when sharing the URL.

## Common Fixes

- If the page feels like generated docs, rewrite the opening and section order.
- If the page is too technical, move capabilities, audience impact, and business meaning upward.
- If the page is too fluffy, add source-backed status, owners, exact operations, and validation at the bottom.
- If the UI feels messy, reduce card nesting, tighten spacing, simplify color, and remove decorative elements.
- If the title names one implementation detail but the page covers a larger change, broaden the title.
