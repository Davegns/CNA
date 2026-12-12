# Website and Software Cloning Workflow

This is the end-to-end workflow for an AI agent asked to recreate a website,
software product, app, or other digital experience. Use it as a process guide
for a new project; the actual scope, stack, content, and deployment provider
must come from that project's user and requirements.

Work through the milestones in order. At the end of each milestone, follow its
**Next** instruction. Do not skip a gate: if it is blocked, resolve the stated
question or dependency before continuing. If the user changes direction,
update the relevant requirements and resume at the milestone affected.

## Principles

- Treat the user's prompts, decisions, supplied assets, and approved
  requirements as the source of truth. Review the full conversation before
  making assumptions.
- The user may not be a developer. Explain choices in plain language, ask
  focused questions, and use multiple-choice questions when that makes a
  decision easier.
- Separate what was observed, what the user requested, and what is merely a
  recommendation. Do not silently turn recommendations into requirements.
- Agree on scope before building. Keep out-of-scope features out, even when
  they appear in reference material.
- Prefer a working, maintainable implementation over a superficial screenshot
  imitation. Keep content editable when the user expects to manage it.
- Use only authorized references and user-provided or appropriately licensed
  assets and copy. Recreate behavior and visual patterns without copying
  proprietary source code or misrepresenting copied editorial content as
  original.
- Make precise changes, preserve existing user work, and verify the actual
  acceptance criteria before declaring completion.

## Milestone 1: Understand the request and history

1. Read the user's prompts from the beginning of the project to the latest
   instruction. Include decisions made in earlier sessions when available.
2. Inspect the existing workspace before proposing a new architecture:
   identify the app, current features, framework, dependencies, tests, assets,
   deployment files, and any uncommitted changes.
3. Extract and record:
   - What is being cloned and for whom.
   - The desired outcome, target platforms, devices, and viewport sizes.
   - Required features and explicit exclusions.
   - Who supplies and maintains content or data.
   - Whether an admin/editor experience is needed and what roles may do.
   - Preferred language, tools, hosting provider, account count, budget, and
     data-storage needs.
   - Existing decisions, approvals, unresolved questions, and blockers.
4. Ask only questions whose answers materially change scope, behavior, cost,
   architecture, or access needs. Batch related questions. If the user has
   already answered something, do not ask again.
5. For a non-technical user, phrase questions around visible outcomes (for
   example, whether content is edited in an admin panel), not implementation
   jargon. Offer a sensible recommendation and a freeform choice.

**Gate:** Do not start implementation while a major scope or behavioral
decision is still ambiguous. If the user explicitly says to proceed with a
reasonable default, state that default and continue.

**Next:** Once the request and major decisions are clear, inspect the
authorized references and define the scope in Milestone 2. If a major decision
is unclear, ask the user before moving on.

## Milestone 2: Inspect references and define scope

1. Inspect the supplied screenshots, URLs, documents, files, and live references
   that the user has authorized. For a multi-page product, sample every
   requested page type and inspect below the fold; do not infer a whole product
   from its landing page.
2. Capture reference evidence in a useful, organized form when requested.
   Give files meaningful names and record the source page or purpose. Avoid
   collecting more than the user needs.
3. Create or update a feature inventory with:
   - Observed behavior and page/component patterns.
   - Required behavior and content.
   - Responsive and accessibility expectations.
   - Loading, empty, error, and unavailable states.
   - Items explicitly deferred or out of scope.
4. Turn the inventory into a concise, testable requirements document. Separate
   must-have acceptance criteria from future ideas. For a general software
   product, include workflows, permissions, data lifecycle, integrations, and
   failure behavior as applicable.
5. If the user narrows scope, update the requirements to match and leave the
   broader reference inventory clearly identified as reference material, not
   a promise to implement everything.

**Gate:** Confirm the feature list and exclusions before coding if the user
requested review or approval. Never implement an old, broader scope after the
user has narrowed it.

**Next:** Use the approved feature scope to select the implementation approach
in Milestone 3. If approval is required but missing, present the scope and wait.

## Milestone 3: Choose an implementation approach

1. Match the technology to the approved needs and the user's preferences.
   Prefer the simplest stack that meets the requirements; honor requests such
   as Python-first or avoiding a separate frontend runtime.
2. Research current framework and hosting compatibility when versions or
   service capabilities matter. Verify claims against current primary
   documentation; do not rely on stale version or pricing assumptions.
3. Decide whether the product needs:
   - A content-management/admin system or an internal data-entry workflow.
   - A database, cache, persistent media/object storage, email, search, or
     background processing.
   - Authentication, roles, audit history, preview, scheduling, or backups.
4. Document key trade-offs and optional services in plain language. Avoid
   adding services just because a generic architecture lists them.
5. Keep secrets in environment configuration, not source files. Define local
   development, test, production, and migration behavior before deployment.

**Gate:** Confirm consequential stack, hosting, budget, and account-count
choices with the user when not already settled.

**Next:** With scope and consequential technical decisions settled, translate
the requirements into acceptance tests in Milestone 4. If a decision remains
open, ask the user rather than choosing silently.

## Milestone 4: Write acceptance tests before implementation

1. Convert each in-scope requirement into observable test cases. Cover the
   important happy paths, permissions, validation, failure states, and
   responsive behavior.
2. Write tests in human-readable language when the user wants to review them.
   State what a person can do and what result they should see.
3. Include explicit layout checks where visual fidelity matters: target
   viewport sizes, no clipped text or controls, no unintended horizontal
   scrolling, and usable navigation.
4. Map tests to requirements so omissions are visible. Do not invent
   additional product scope through the test suite.
5. Ask for approval before implementation when requested. Revise rejected or
   misunderstood cases and get confirmation before proceeding.

**Gate:** Tests and acceptance criteria are the agreement about what “done”
means. Do not treat an implementation as complete just because it builds.

**Next:** Once test cases are agreed (and explicitly approved when requested),
implement the in-scope behavior in Milestone 5. If approval is required but
missing, revise the tests and wait.

## Milestone 5: Implement incrementally

1. Preserve existing work and follow repository conventions. Make the smallest
   coherent changes that satisfy the approved scope.
2. Build the shared foundation first: routes, data models, reusable templates
   or components, shared navigation, layout tokens, and permission boundaries.
3. Use structured records/configuration for content that the user or editors
   must change. Avoid hardcoding mutable homepage or app content in markup.
4. If an admin panel is required, implement and verify the relevant create,
   edit, delete, ordering, validation, preview, and publishing permissions.
   Keep public endpoints read-only unless the requirements say otherwise.
5. Implement responsive layouts from the agreed desktop/mobile priorities.
   At each target size, check that text, buttons, images, navigation, and
   footers remain visible and usable.
6. Use demo or seed data only when requested. Make seed commands safe to rerun,
   clearly mark demo records, and never overwrite production content by
   default.
7. Keep error states explicit. Do not hide integration failures behind
   success-shaped fallbacks.

**Next:** After implementation, verify it against the acceptance criteria in
Milestone 6. If a required feature is incomplete, return to this milestone,
fix it, and rerun the relevant checks.

## Milestone 6: Verify the product

1. Run the smallest relevant test set after each coherent change, then run the
   complete required suite before handoff.
2. Run the project's formatters, linters, type checks, and framework checks
   that apply to changed code.
3. Exercise key user flows in a browser when UI behavior is in scope. Compare
   against authorized references and test all specified viewport sizes.
4. Verify the actual requirements, including:
   - Content can be managed as promised.
   - Roles cannot perform unauthorized actions.
   - Data, links, search, navigation, and forms behave correctly.
   - Empty and error states are understandable.
   - No clipped content, broken images, or unintended horizontal scrolling.
   - Accessibility basics, metadata, performance, and security requirements
     that are in scope.
5. Report test commands and outcomes accurately. Distinguish checks that
   passed, failed, were skipped, or could not be run. Do not claim a live
   deployment unless the deployed service has actually been verified.

**Next:** When all required checks pass, prepare or perform deployment in
Milestone 7 if deployment is in scope. If checks fail, fix the implementation
and re-run them before proceeding.

## Milestone 7: Plan and perform deployment

1. Re-read the user's deployment prompts and requirements. Confirm the chosen
   provider, number of accounts, custom-domain preference, budget, and whether
   they want deployment performed now.
2. Match infrastructure to the application, not to an aspirational stack:
   app hosting, durable database, persistent uploads, static assets, cache,
   email, and monitoring are needed only when the implementation requires
   them. Explain which are required and which are optional.
3. When the user wants one account, prefer a provider that can provision the
   required app and data services from that account. Verify what its plans
   actually provide, including disk persistence, database limits, backups,
   sleep behavior, and network access. A provider's persistent disk is not
   automatically equivalent to object storage or a separate backup.
4. Prepare reproducible deployment configuration:
   - Production settings controlled by environment variables.
   - Build and start commands or a Docker image.
   - Static and uploaded-media handling.
   - Database migrations as a release/start step appropriate to the platform.
   - A health endpoint that checks the dependencies needed for readiness.
   - HTTPS, allowed hosts, secure cookies, CSRF, logging, and secret handling.
   - Backup and restore instructions for persistent data.
5. Verify the production build and deployment configuration locally or in
   CI. Do not seed, purge, or mutate production data automatically unless the
   user explicitly approved it and the operation is safe.
6. Deploy only after repository/provider access is available. If an account
   link, permission, billing choice, domain, or credential is needed, explain
   the exact user action. Never ask the user to paste a password, token, or
   private key into chat.
7. After deployment, check the public URL, health endpoint, homepage, static
   assets, uploads, admin access, logs, and a real read/write workflow as
   permitted. Verify the deployed version rather than assuming a successful
   build means the app is live.
8. Give the user the URL, service inventory, estimated/observed cost if
   verified, required account actions, backup notes, and known limitations.

**Gate:** “Deployment files are ready,” “provider services are provisioned,”
and “the live site is verified” are different completion states. Report the
one actually reached.

**Next:** Record the actual deployment state and any remaining user actions,
then complete the handoff in Milestone 8. If access or approval is blocked,
state exactly what the user must do before deployment can continue.

## Milestone 8: Handoff

Provide a concise handoff with:

- What was built and what remains intentionally out of scope.
- Where requirements, tests, reference material, and run/deploy instructions
  live.
- How to run locally and access the admin area, without leaving unsafe
  default credentials in place.
- Tests and checks run, with truthful results.
- Deployment status and any user-owned actions still needed.
- Known limitations and the next useful step.

**Next:** If the user requests further work, identify which milestone it
belongs to, update the requirements if scope changes, and continue from there.
Otherwise, stop and leave the project in the verified state reported above.

## Project-specific lessons captured by this workflow

The source project that informed this guide followed this sequence:

1. Inspect many authorized reference pages and record their features without
   starting the clone.
2. Convert the broad reference inventory into a narrower, desktop-first
   homepage scope; explicitly retain the header and footer and exclude
   unrelated page families and interactive features.
3. Clarify requirements with a non-developer, including that the owner would
   supply content through a WordPress-like admin panel and that demo content
   was acceptable for testing.
4. Update requirements, ask for human-readable tests, resolve repeated desktop
   clipping concerns, get the user's test approval, and then implement.
5. Later, inspect deployment requirements, honor the preference for one
   provider account, select Render, prepare the project for that platform, and
   distinguish deployment readiness from the remaining provider/Git-host
   access needed to make it live.

Use those lessons as process guidance, not as defaults for another product:
the next user may choose a different scope, stack, CMS, provider, or launch
path.
