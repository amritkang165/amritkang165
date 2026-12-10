# Build notes & credits

Engineering context, attribution and historical measurements for the projects in the [profile](../README.md).

## build notes, demos & measurements

**[Clippit](https://github.com/amritkang165/clippit)** — a native macOS clipboard manager with searchable local history, snippets, configurable shortcuts and on-device OCR. MIT-licensed development preview; build from source. Automated macOS checks cover the project.

**MERAWARD** — i led the three-person First Commit team and built the frontend and ward-data pipeline. the local demo uses synthetic reports and a demo outbox. SQS moves letter drafting off the request path; templates work without model access, with Bedrock as an optional integration.

the [original submission](https://github.com/amritkang165/meraward/blob/HEAD/docs/SUBMISSION.md#how-it-is-built-on-aws) reports **~2 ms for complaint intake returning `202`**, before drafting finishes, **254 backend tests**, and **100 in all four Lighthouse mobile categories on the home page**. these are historical results. [current scope + local demo](https://github.com/amritkang165/meraward#deployment-and-scope) · [original hosted demo](https://main.d1s6q0cvldi6dz.amplifyapp.com/).

**ReGit** — co-built with **Muneer Alam**. i built ingestion, branch management, commit history, semantic diffs, conflict resolution, cited search, collaboration wiring, and a browser smoke-test harness. [120 project tests](https://github.com/amritkang165/ReGit#-tests), including convergence and merge conflicts. **top 6, Gradient Rush Hackathon.** [frontend PR #15](https://github.com/Muneer320/ReGit/pull/15) · [README clarification #16](https://github.com/Muneer320/ReGit/pull/16) · [hosted demo](https://regit.vercel.app/).

**Pocki** — uses on-device OCR to prefill expenses for review and correction from payment screenshots from GPay, PhonePe, Paytm, BHIM, and Amazon Pay. parsing and storage stay on the phone. offline-first and MIT-licensed.

**Placement Week Scheduler** — on a generated reference dataset of **800 students, 35 companies, 20 rooms, and 1,123 shortlists**, seed 42 schedules **1,117 interviews (99.5%)**, with zero student clashes and 90% room utilization. after a two-hour company delay, **16 existing bookings moved (1.43% churn)**. [scenario results, including cancellations and additions](https://github.com/amritkang165/placement-week-scheduler#measured-behaviour-seed-42). **45 tests.**

## Experience & community

- **Grabware / SDE & Forward Deployed Engineer Intern** — May 2026–present. Hosting, deployment, and infrastructure for production PHP sites; migrated a subset to MERN and tested the integrations.
- **BITS Pilani / B.Sc. Computer Science** — 2025–2029 · CGPA **9.27**.
- **Hack Club / Bengaluru organizer** — Sunbeam, a global initiative spanning **40 cities**.
- **Ignite Room / events lead** — venues, volunteers, speakers, and making the room happen.
- **JattChat / private build** — exploring model availability checks, conversation state and local persistence on compatible iPhones with Apple’s system model available.

## more experiments / agents, simulations, Swift & a terminal pet

- **[exHacker](https://github.com/amritkang165/exHacker)** — a pipeline from problem statement to project plan. LangGraph · FastAPI · Next.js.
- **[iffy.ai](https://github.com/amritkang165/iffy-ai)** — a team-built consequence graph for “what if?” questions. i built interactive flowcharts, branching simulations, and saved history, with fixes across the frontend and debate backend. **top 7 finalist, ProdX @ NAVERA 26.** [flowcharts + branching](https://github.com/Muneer320/iffy-ai/commit/03c2909bb2b878792cd894aee1f07b66ed28e5f6) · [history + fixes](https://github.com/Muneer320/iffy-ai/commit/dc9e93cb8da958b7140f45c33523343a1c7d251a).
- **[TintAudit](https://github.com/amritkang165/TintAudit)** — browser-based contrast analysis in Swift compiled to WebAssembly. yes, really.
- **[Gotermi](https://github.com/amritkang165/Gotermi)** — a terminal pet that watches your coding habits and reacts. Go.

**[all repositories ↗](https://github.com/amritkang165?tab=repositories)**

- **[Gitty](https://github.com/amritkang165/gitty)** — a mobile GitHub explorer with developer tools. `React Native`

- **[WearWise](https://github.com/amritkang165/wearwise)** — a wardrobe manager with outfit suggestions. `Next.js` `Prisma`

- **[Oratio](https://github.com/amritkang165/Oratio)** — voice-enabled debates with transcription and automated judging. `WebSockets` `LLM APIs`

- **[LaunderLens](https://github.com/amritkang165/Launder-Lens)** — an experiment in graph-based transaction analysis. `Node.js`

## Current public contribution highlights

Carried forward from the [published profile record](https://github.com/amritkang165/amritkang165/blob/d89b9ad/README.md). Swift Collections, Neo.mjs, PMD and Wirelight merge states were checked against GitHub when this profile was published. Flisk entries retain the profile’s existing public record.

**Swift Collections · Contributor** · **Neo.mjs · Contributor, 2 merged PRs** · **Flisk · Organization Member, Founding Contributor #6, Green Belt**

| Project | Contribution | Source |
| :--- | :--- | :--- |
| Swift Collections | Fixed incorrect indices when spanwise zip exits early, with regression tests. | [merged PR](https://github.com/apple/swift-collections/pull/888) |
| Neo.mjs | Batched grid and table updates through the store, with table repaint handling, regression tests, and live-update checks. | [merged PR](https://github.com/neomjs/neo/pull/21118) |
| Flisk | Added `flisk stack --move` and `--remove`, with config validation, accurate JSON reports, and regression tests. | [merged PR](https://github.com/flisk-sh/flisk/pull/3828) |
| PMD | Deprecated the Java `AddEmptyString` rule without a replacement. | [merged PR](https://github.com/pmd/pmd/pull/7311) |
| Flisk | Added a JSON Schema for `service.json`, with editor guidance, validation, and contract tests for generated manifests. | [merged PR](https://github.com/flisk-sh/flisk/pull/416) |
| Flisk | Added `flisk open --print` for scripts and SSH sessions, with regression coverage for URL selection and failure cases. | [merged PR](https://github.com/flisk-sh/flisk/pull/3623) |
| Neo.mjs | Cancelled pending buffer, debounce, and throttle calls when an instance is destroyed; covered cleanup and wrapper reuse with regression tests. | [merged PR](https://github.com/neomjs/neo/pull/20723) |
| Wirelight | Documented UI demo mode so contributors can explore the app without starting a real VPN tunnel. | [merged PR](https://github.com/boatngin/wirelight/pull/34) |

## Earlier open-source highlights

**Flisk — founding contributor #6 of 100.**

- [service manifest schema / merged #416](https://github.com/flisk-sh/flisk/pull/416) — JSON Schema for service.json, including legacy fields, resource types, generated manifests and contract tests.

- [the details in the docs / merged #3535](https://github.com/flisk-sh/flisk/pull/3535) — unit tests for Unicode, printable ASCII boundaries, monospace character advance, text width and pixel rounding.

## how this sky is made

Python draws the stars, connections, and project cards as self-contained SVGs. a light enters from the left, visits each constellation star, and reveals the labels once. after the reveal, the completed constellation gently twinkles. reduced motion shows the finished sky immediately. the banner, cards, and section markers share the same silver-blue palette, with separate phone layouts and support for light and dark GitHub themes.

edit [`profile/constellation.json`](constellation.json), then run:

```sh
python3 .github/scripts/constellation.py
```

no dependencies or API tokens. the stars represent interests and projects, not GitHub star counts.
