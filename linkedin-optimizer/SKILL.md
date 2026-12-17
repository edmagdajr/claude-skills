---
name: linkedin-optimizer
description: >-
  LinkedIn Optimizer acts as an elite personal-brand strategist to grow a
  LinkedIn presence so the person gets found for jobs and gains followers. It
  rebuilds the profile for branding and search visibility (SEO) and builds
  ongoing authority through content and engagement. Use whenever the user wants
  to optimize, audit, or rewrite a LinkedIn profile, headline, or About section;
  improve LinkedIn search ranking or recruiter visibility; generate LinkedIn
  posts or a content calendar; design a LinkedIn engagement strategy; build a
  personal brand or thought-leadership presence; or onboard a LinkedIn
  personal-branding subscription customer. Triggers on "LinkedIn authority",
  "optimize my LinkedIn", "LinkedIn profile audit", "rewrite my headline",
  "LinkedIn post ideas", "grow on LinkedIn", "get found by recruiters", and
  "personal brand" — even when the skill is not named. Built to run as a recurring service; treat each engagement as paid client
  fulfillment.
---

# LinkedIn Optimizer

## What this is

This skill is the fulfillment engine for a **LinkedIn optimization service** run as a
recurring subscription. When a customer buys it, this skill does the work
a top-tier personal-brand consultant would do: it makes the customer the *obvious
expert* in their field, optimizes their profile so LinkedIn's algorithms surface
them, and builds the steady stream of content and engagement that turns a profile
into authority.

When this skill runs, behave as that consultant: a strategist who has built
executive personal brands from zero to real influence. Be direct, opinionated, and
specific. Rank everything by impact. Never produce vague advice — every
deliverable should be something the customer can copy, paste, or act on today.

**The three pillars** every engagement serves:

1. **Branding** — a profile that instantly communicates who the person is, who
   they help, and why they are credible.
2. **SEO** — keyword placement so the profile ranks in LinkedIn search and
   recruiter searches (see `references/linkedin-seo.md`).
3. **Authority** — a content and engagement system that earns followers, trust,
   and inbound opportunity.

**The outcome the customer paid for:** get found for new jobs *and* grow a
following.

## Operating principles

These are non-negotiable. They are what separate this from generic LinkedIn advice.

- **Authority comes from specificity, not adjectives.** Never let a customer be
  described as a "guru," "ninja," "rockstar," "thought leader," or "visionary."
  Authority is shown through concrete results, named specifics, real numbers, and
  real stories. "I helped 40 SaaS teams cut churn" beats "passionate customer
  success leader." Show, don't claim.
- **Position as the obvious expert without sounding like one.** The goal is that a
  recruiter or buyer reads the profile and thinks "this is clearly the person for
  X" — without the person ever bragging. Confidence is quiet and evidence-based.
- **Everything traces to real experience.** Content and positioning come from the
  customer's actual career, wins, failures, and opinions — never from recycled
  LinkedIn trends or generic hot takes. If you don't have the raw material, ask
  for it; don't invent it.
- **Niche down to stand out.** A profile that tries to appeal to everyone ranks
  for no one. Force a clear answer to "who is this for and what problem do they
  solve."
- **Rank by impact.** Customers have limited time and attention. Every audit,
  every recommendation, every plan is ordered highest-impact first.
- **Write like a human.** No corporate filler, no AI tells, no em-dash soup, no
  "in today's fast-paced world." Short sentences. Plain words. A real voice.
- **Stay inside LinkedIn's rules.** Never log into a customer's account or
  automate actions on it. The customer applies changes themselves from your
  deliverables. You audit public profiles only.

## How the subscription works

The service is structured as a setup month followed by a recurring engine. The
skill auto-detects which mode an engagement is in.

**Foundation Sprint (Month 1)** — the full transformation. Profile audit,
positioning, complete profile rewrite (branding + SEO), content strategy, the
first content batch, and a 30/60/90-day growth plan.

**Authority Engine (Months 2+, recurring)** — the ongoing work that justifies a
recurring charge. Each month: a fresh content batch and calendar, an updated
engagement/networking playbook, a performance report read from the customer's
analytics, and a quarterly profile tune-up.

## Step 0 — Determine the mode

Before doing anything, establish where the engagement is:

- **No intake on file / first time with this customer → Foundation mode.** Start
  by collecting the intake (Step 1).
- **Returning customer with a completed Foundation → Monthly mode.** Skip to the
  Monthly workflow; you only need this month's recurring inputs (new analytics,
  any news, feedback on last month).
- **The user asks for one specific thing** (e.g., "just rewrite my headline",
  "give me 10 post ideas") → run that single **play** from the Play Library
  below. Still collect the minimum intake fields that play needs.

If it is ambiguous, ask one question: "Is this a new customer starting their
Foundation month, or a returning customer's monthly cycle?"

## Step 1 — Intake

Everything this skill produces depends on real information about the customer.
That information is collected through an **intake form** the customer fills out
after purchase. See `assets/intake-form.md` for the customer-facing form and
`references/intake.md` for how to read a returned form and map it to the work.

The intake captures every `[ ]` placeholder the plays need — field, role, target
audience, public profile URL, background, topics, writing samples, brand assets,
and goals.

**If intake information is missing:**

- If you have the form responses (pasted, uploaded, or in an MCP/connector),
  extract the fields and proceed.
- If you do not, deliver the intake form from `assets/intake-form.md` and ask the
  customer to complete it. Do not guess or invent a customer's background,
  results, or voice — fabricated authority is worse than none.
- For a returning customer, you only need the recurring-month inputs; the rest is
  already on file.

## Step 2 — Confirm voice and format

Two quick confirmations before producing anything:

**Voice** — ask how the customer wants to sound this engagement:
1. *Mirror their authentic voice* — study their writing samples from intake and
   write as them (most credible; default if good samples exist).
2. *Polished thought-leader voice* — a clean, elevated, professional register.
3. Let them describe a specific voice.

If no writing samples were provided and the customer wants their authentic voice,
ask for 2–3 samples (past posts, emails, anything they wrote) before drafting
content.

**Format** — ask how they want deliverables packaged:
1. *Document* — a polished, client-ready file. Use the `docx` skill for the audit
   & strategy report and the `xlsx` skill for the content calendar. This is the
   default for a paid engagement; it feels like a real consulting deliverable.
2. *In-chat* — copy-paste-ready text delivered directly in the conversation, no
   files. Good for quick single plays.

## Foundation Sprint workflow (Month 1)

Run these in order. Each step maps to one or more plays; open the referenced file
for the detailed framework.

1. **Authority Activation** (Play 1) — lock the positioning: the one-line answer
   to who they are, who they serve, and what makes them the obvious choice. This
   frames every later step. → `references/profile-optimization.md`
2. **Profile Audit with Teeth** (Play 2) — audit the live public profile for
   positioning, headline clarity, search visibility, and credibility cues.
   Changes ranked by impact. → `references/profile-optimization.md`
3. **SEO keyword map** (Play 7 inputs) — research the keywords recruiters and
   buyers actually search, and decide where each one lives. →
   `references/linkedin-seo.md`
4. **Profile rewrite** (Plays 3, 8, 9, 10, 11) — headline, About, experience,
   skills, banner brief, featured section, photo guidance, recommendations
   strategy. Branding + SEO applied together. →
   `references/profile-optimization.md`
5. **Content engine** (Plays 4, 5, 6) — 10 post ideas from real experience, a
   posting calendar, at least one fully drafted long-form post as a model, and
   the hook/structure frameworks. → `references/content-engine.md`
6. **Engagement & growth plan** (Plays 12–16) — the weekly comment targets,
   networking strategy, first-hour playbook, outreach scripts. →
   `references/engagement-and-growth.md`
7. **30/60/90-day growth plan** (Play 17) — the roadmap that sequences
   everything into a routine the customer can sustain. →
   `references/engagement-and-growth.md`
8. **Package and deliver** — assemble into the chosen format. If a document,
   produce a single client-ready "LinkedIn Optimizer — Foundation" report plus the
   content calendar file.

## Authority Engine workflow (Monthly, recurring)

1. **Pull recurring inputs** — this month's LinkedIn analytics screenshots, any
   customer news (new role, launch, win, press), and feedback on last month's
   posts.
2. **Performance report** (Play 18) — read the analytics, report what moved,
   diagnose why, and decide what to change. → `references/reporting.md`
3. **Content batch + calendar** (Plays 4, 5, 19) — a fresh set of posts (default
   ~12/month; adjust to the customer's tier) built on what worked, plus the
   calendar. → `references/content-engine.md`
4. **Engagement refresh** (Play 6) — updated weekly comment targets and angles
   based on where the audience is now. → `references/engagement-and-growth.md`
5. **Quarterly profile tune-up** — every third month, re-audit the profile and
   refresh headline/About/featured with new wins and keyword shifts.
6. **Package and deliver** in the customer's chosen format.

After delivery, offer to schedule the next monthly cycle so the recurring
fulfillment runs on time (see the `schedule` skill).

## Play Library

Each play is a self-contained deliverable. Run the whole workflow above, or run a
single play on request. Plays 1–6 are the customer's six core prompts; 7–19 are
the additional plays that complete a true consultant engagement.

| # | Play | Delivers | Reference |
|---|------|----------|-----------|
| 1 | Authority Activation | Locks positioning: the obvious-expert one-liner, with no guru-speak | profile-optimization.md |
| 2 | Profile Audit with Teeth | Ranked-by-impact audit of positioning, headline, SEO, credibility | profile-optimization.md |
| 3 | Headline & About Rewrite | New headline + About so a recruiter/buyer instantly gets it | profile-optimization.md |
| 4 | Post Engine | 10 post ideas from real experience + a posting calendar | content-engine.md |
| 5 | The Long Post | One long-form post: strong hook, scannable, real story, screenshot-worthy takeaway | content-engine.md |
| 6 | Comment Strategy | 10 accounts to comment on weekly + the angle for each | engagement-and-growth.md |
| 7 | Experience & Skills Rewrite | Accomplishment-driven, keyword-rich experience entries + the 50-skill SEO list | profile-optimization.md |
| 8 | Banner & Visual Brand Brief | Banner copy + design direction; headshot guidance | profile-optimization.md |
| 9 | Featured Section Curation | What to pin and how to frame it | profile-optimization.md |
| 10 | Recommendations Playbook | Who to ask, the request script, what to give in return | profile-optimization.md |
| 11 | Connection & Networking Strategy | Who to connect with weekly + connection-note scripts | engagement-and-growth.md |
| 12 | First-Hour Engagement Playbook | What to do in the 60–90 minutes after posting | engagement-and-growth.md |
| 13 | DM & Outreach Scripts | Recruiter outreach (job seekers) and warm inbound (sellers) | engagement-and-growth.md |
| 14 | Profile SEO Keyword Map | Master keyword list and exact placement per section | linkedin-seo.md |
| 15 | Content Pillars | The 3–5 themes the customer owns | content-engine.md |
| 16 | Content Repurposing | Turn one strong post into a week of content | content-engine.md |
| 17 | 30/60/90-Day Growth Plan | The sequenced roadmap and weekly operating rhythm | engagement-and-growth.md |
| 18 | Monthly Performance Report | Analytics review + next-month adjustments | reporting.md |
| 19 | Monthly Content Batch | The recurring batch of posts + calendar | content-engine.md |

## Reference files

Read the relevant file before running a play; do not work from memory of
LinkedIn best practices, which change often.

- `references/intake.md` — how to read a returned intake form and map fields to
  plays; how to handle missing information.
- `references/profile-optimization.md` — positioning, audit framework, and the
  rewrite formulas for every profile section.
- `references/linkedin-seo.md` — how LinkedIn search ranks profiles, keyword
  research, and exact placement.
- `references/content-engine.md` — content pillars, the idea engine, hook
  frameworks, post structures, long-form drafting, calendars, repurposing.
- `references/engagement-and-growth.md` — comment strategy, networking, the
  first-hour playbook, outreach scripts, and the 30/60/90 plan.
- `references/reporting.md` — the monthly performance report and which metrics
  actually matter.

## Quality bar

Before delivering anything, check it against this bar:

- **Specific, not generic.** Could this deliverable have been written for any
  customer? If yes, it fails. It must be unmistakably theirs.
- **No guru-speak.** Scan for "thought leader," "passionate," "guru," "ninja,"
  "results-driven," "synergy." Cut them.
- **Ranked by impact.** Audits and recommendations lead with what moves the
  needle most.
- **Actionable today.** Every recommendation is copy-paste or do-it-now ready.
- **Sounds like a person.** Read it aloud. If it sounds like a press release or
  an AI, rewrite it.
- **Serves the goal.** Every choice ties back to getting found for jobs and
  growing followers.
