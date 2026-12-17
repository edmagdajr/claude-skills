# Claude skills for marketing work

Five skills I use with Claude for marketing and website work. A skill is a folder of instructions, and sometimes scripts, that Claude loads when a task calls for it, so the work is done the same way every time.

I'm a marketer with no coding background. These were built by describing the job to Claude, running it on real work and tightening the instructions each time the result fell short.

| Skill | What it does | Includes |
|---|---|---|
| [seo-aeo-checklist](seo-aeo-checklist) | Scores any website 0 to 100 for search engines and AI answer engines across nine weighted categories, then writes a client report and an internal work plan. | Two Python scripts, scoring rubric |
| [linkedin-optimizer](linkedin-optimizer) | Rebuilds a LinkedIn profile for positioning and search, then runs a monthly content and engagement cycle. Nineteen plays that can run together or one at a time. | Intake form, six reference guides, calendar template |
| [nap-consistency](nap-consistency) | Audits a local business's name, address and phone across its site and listings, separates formatting differences from real mismatches, and generates LocalBusiness schema. | Two Python scripts, four reference guides |
| [ada-compliance](ada-compliance) | Audits a site against WCAG 2.1 AA, scores it, and fixes it in code with every fix checked so it does not cost search rankings. | Audit script, fix playbook, SEO guardrail |
| [mobile-tablet-optimization](mobile-tablet-optimization) | Finds and fixes phone and tablet layout problems, then verifies at real breakpoints. | Audit script, responsive checklist |

## How to use one

1. Download the skill's folder.
2. Zip it and add it to Claude as a skill, or place it in your Claude Code skills folder.
3. Ask for the job in plain words, such as "audit this site's SEO" or "check our address is consistent everywhere". Claude loads the skill from its description.

The scripts use only the Python standard library, so there is nothing to install. They make live requests to the site you name, and the audit skills are written to wait until you name a target and say go.

## What to know before relying on them

- Every example business, address and phone number in these files is a placeholder.
- Automated accessibility checks catch roughly a third of WCAG issues. The ada-compliance skill lists the rest as manual items and says so in its report. Nothing here is legal advice.
- LinkedIn and search engines change how they rank things. The skills tell Claude to verify platform details that matter to a deliverable instead of trusting what is written here.
- Some skills mention companion skills that are not in this repository: `local-seo-optimizer`, `ada-widget-installer` and `github-backup`, plus Claude's built-in `docx` and `xlsx` skills. Each skill works without them.

## More

Free marketing tools, apps and guides built the same way: [marketing-toolkit](https://github.com/edmagdajr/marketing-toolkit) and [claude.ai/u/digitalmarketer](https://claude.ai/u/digitalmarketer).

Built by Ed Magda Jr. Growth Marketing Leader Who Builds With Claude.
