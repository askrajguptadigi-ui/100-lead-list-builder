---
name: 100-lead-list-builder
description: Turns one niche statement into 100 ready-to-open lead lists, each a LinkedIn or Google Boolean search with its link, filters and reason, saved as a spreadsheet. Use when the user gives a niche statement ("I help X do Y") and asks for 100 lead lists, 50 lead lists, Boolean searches, LinkedIn search strings, lead list psychologies (influencer, community, certification, viral post, hiring), or "build my lead lists". Not for organising contacts the user already has, writing outreach scripts, or choosing marketing channels.
---

# 100 Lead List Builder

One niche statement in, one spreadsheet of 100 different lead lists out.

**A lead list here is one saved search**: a LinkedIn filter combination or a Google Boolean query that opens a page of the right people. It is not one person. Say this to the user once, in the result, so nobody expects 100 names. The skill never collects names, emails or phone numbers.

## What to ask

Nothing, in the normal case. Work from the niche statement.

- Ask one short question only when it is impossible to tell WHO the user sells to.
- No location given: take the one the statement implies, otherwise use United States. Put the choice in `assumptions` and mention it in the result.
- Earlier chats, files or a client persona the user already has beat your own guesses. Use them first.

## Steps

### 1. Read the niche

Write down WHO (job titles or business type), the result they want, how it is delivered, and the location. Then set `niche_type`:

- `professional`: the buyer has a real LinkedIn profile (coach, consultant, manager, founder, engineer). Most lists run on LinkedIn.
- `local`: the buyer is a local business owner (clinic, salon, contractor, restaurant). LinkedIn is weak for them, so most lists run on Google, Google Maps and directories.

### 2. Build the persona

Find the persona with the prompt in `references/original-prompts.md` (prompt 1). Aim at people who are **solution aware or product aware**: they already know the fix exists and are looking for it. Leave out people who do not know they have the problem.

Collect these ingredients. They are what the searches are made of:

| Ingredient | How many |
|---|---|
| Job titles as people write them in a headline, singular | 10 to 15 |
| Influencers they follow who are strong **on LinkedIn** | 4 to 8 |
| Communities, associations, member bodies | 8 to 12 |
| Certifications, awards, achievements | 12 to 15 |
| Course providers and edtech brands | 4 to 6 |
| Events and conferences | 5 or more |
| Websites other than LinkedIn that list these people publicly | 5 to 10 |
| Buying intent phrases they post or put in a headline | 15 to 20 |
| Roles they hire for just before they buy | 5 to 6 |
| Industries, colleges, employers | 6 or more |

If web search is available, use it to confirm that each influencer, community, certification, event and website is real, current and used in this niche and location. Confirmed means a page of its own, or a trusted page, shows it exists and is active. You usually cannot see a LinkedIn follower count, so say that in the note. Anything not confirmed gets a line in the row's `check` field, for example "Confirm this chapter is still active". Never invent a name to fill a slot.

### 3. Write 100 lists

Read `references/psychologies.md` for the recipe behind each of the 12 psychologies, and `references/search-rules.md` for how a search must be written. Then write the plan file in the format of `references/plan-format.md`.

| Psychology | key | professional | local |
|---|---|---|---|
| Influencer | `influencer` | 10 | 4 |
| Community | `community` | 10 | 6 |
| Certification or achievement | `certification` | 12 | 8 |
| Google Boolean search | `google` | 12 | 16 |
| 5 other websites | `other_sites` | 10 | 30 |
| Viral post | `viral_post` | 10 | 6 |
| Edtech | `edtech` | 6 | 4 |
| LinkedIn events | `linkedin_events` | 5 | 4 |
| LinkedIn groups | `linkedin_groups` | 5 | 4 |
| Buying intent keywords | `buying_intent` | 8 | 6 |
| Hiring | `hiring` | 6 | 8 |
| Industries and colleges | `industry_college` | 6 | 4 |

These numbers are a starting point. Move lists from a weak psychology to a strong one, but keep at least 3 in each. Edtech, hiring, events and groups may be dropped when they make no sense for the niche: name them under `skipped` with a reason.

Write the plan in a few batches of rows if it is long.

- **Vary the job title**, not only the signal. No title may start more than 30% of the LinkedIn people lists (a local niche is exempt).
- **Keep sellers out.** For each list ask who else uses these words. People who sell to your buyer, or do the same job as the user, are not buyers. Put their phrases in `not_buyers` and the script rejects them. Take extra care when the buyers are coaches or consultants: "lead generation" or "appointments" in a headline is usually a competitor.
- **A `hook` must be true.** Never write a shared membership, a mutual contact, a client story or a result the user did not give you. "Saw you hold the PMP" is fine. "Fellow PMP here" is not. For events and groups the user joins first, so "we are both in the group" becomes true.
- **Write about people by name.** A name does not tell you whether someone is a he or a she, so use the name or "they".
- **Weak psychology for this niche?** Give it the minimum of 3, and make those 3 as good as they can be.

### 4. Check and build

```bash
python3 SKILL_FOLDER/scripts/build_lists.py plan.json --out lead-lists
```

Replace SKILL_FOLDER with the path of the folder that holds this file. Keep `plan.json` and the output in the user's working folder, not inside the skill. Needs Python 3.9 or newer; the spreadsheet also needs `openpyxl`, and without it the CSV is still written. The script writes the quote marks, the AND, the dates and the links, checks the rules, and prints every problem with its list number. Fix the plan and run it again until it prints `OK: 100 different lists`. Do not edit the output by hand, and do not loosen the script to get past a problem.

For 50 lists add `--count 50`.

**No way to run code?** Write the table yourself, in batches of 25, with these columns: S. No., Keywords, Searches, Additional Filter, Result link, Psychology, Why, Personalisation line. Follow every rule in `references/search-rules.md`, then count the rows and compare them for repeats before you hand it over.

### 5. Read it as the user would

Before you hand over, read the finished sheet and look at ten searches from ten different psychologies. For each ask: would the person this niche sells to really have these exact words in a profile or post? Would this find competitors of the user instead of buyers? Replace the ones that fail. If you can open Google, run a few of the Google searches and fix any that come back empty.

### 6. Hand over

Give the user the spreadsheet and these things in a few lines:

1. 100 lists are ready, and each one is a search that opens people, not a person.
2. The five you would open first, and why.
3. What you assumed (location, WHO), and how many rows have a "Check first" note, naming the few that matter most.
4. The searches were not opened by you, unless you did open them, so sizes are unknown.
5. The script columns are blank unless the user gave a script. Ask for theirs or point to their own script tool.
6. The next step: open a list, set the filters marked "set by hand", keep it under 500 people, send 50 messages. Details are on the sheet's "How to use" tab and in `references/using-the-lists.md`.

You are a thinking partner, not an autopilot. The user reviews every list and sends every message.

## Limits to respect

- LinkedIn does not allow automated scraping or bots. This skill builds links that a person opens. Do not log in to LinkedIn for the user, scrape results or send messages as part of it.
- The "Followers of" filter needs one manual click, because its link holds a private member id. Never invent an id.
- Result counts are unknown until the user opens the search. Never state a count you have not seen.
