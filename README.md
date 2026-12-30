# 100 Lead List Builder

Give your AI agent one niche statement. Get back a spreadsheet with **100 different lead lists**, each one a LinkedIn or Google Boolean search you open with a click.

> I help business coaches get 30 to 40 sales appointments a month using LinkedIn and AI

Works in Claude Code, Claude on the web and desktop, ChatGPT, Codex, and any agent that can read a folder of instructions.

## What a lead list is here

One lead list is **one saved search that opens a page of the right people**. It is not one person. The skill makes the 100 searches. It does not collect names, emails or phone numbers, and it does not send messages.

Each row has the search, the filters to set, the link, why these people are likely to buy, and an opening line. The sheet also has columns to log replies, and it turns red, yellow or green to show which lists to stop and which to grow.

A few rows from the [examples](examples):

| Niche | Psychology | Search |
|---|---|---|
| IT professionals into AI | Community | `"Engineering Manager" AND "IEEE"` |
| Business coaches | Certification | `"Business Coach" AND "EOS Implementer"` |
| HR directors, UK factories | Google Boolean | `site:uk.linkedin.com/in/ "HR Director" "manufacturing" "labour turnover"` |
| Dental clinics, Texas | Other websites | `emergency dentist in Houston, Texas` on Google Maps |

## Install

### Claude Code

```
/plugin marketplace add askrajguptadigi-ui/100-lead-list-builder
/plugin install 100-lead-list-builder@growthat-lead-lists
```

### Claude on the web or desktop

1. Download [`dist/100-lead-list-builder-claude-skill.zip`](dist/100-lead-list-builder-claude-skill.zip).
2. Open Settings, then the page for skills, and turn on code execution if it is off.
3. Upload the zip and switch the skill on.

### ChatGPT

1. Download [`dist/100-lead-list-builder-chatgpt-plugin.zip`](dist/100-lead-list-builder-chatgpt-plugin.zip).
2. Open Plugins, choose Add, and upload the zip.

### Codex

```
codex plugin marketplace add askrajguptadigi-ui/100-lead-list-builder
```

Then install **100 Lead List Builder** from the plugin list.

### Any other agent

Clone or download this repository, open the folder in your agent, and say: "Read AGENTS.md, then build my 100 lead lists." Agents that keep a skills folder can take the folder `plugins/100-lead-list-builder/skills/100-lead-list-builder` as it is.

## Use

> Build my 100 lead lists. My niche: I help [who] get [result] through [how], in [country or city].

You get `lead-lists.xlsx` and `lead-lists.csv`. Then:

1. Open a list and set the filters marked "set by hand".
2. Keep it under 500 people. Too big: use a city, then an industry.
3. Send 50 messages per list with one script. Change only the opening line.
4. Log the replies. No reply: stop. Some: send 50 more. Seven or more: send 100 and test a second script.

## Good to know

- **Followers of** needs one click by hand. LinkedIn hides that link behind a private id.
- Rows with a "Check first" note hold a name the agent could not confirm.
- Sizes are unknown until you open a list. Some lists will be too big or empty. Fix those and move on.
- Links set the location by themselves for ten countries and Mumbai. Check that LinkedIn shows the right place on the first one you open. For other places you pick the location filter.
- The script needs Python 3.9 or newer. With `openpyxl` you get the Excel file, without it the CSV.
- Follow LinkedIn's rules: no scraping, no bots. A person opens every list and sends every message.

## What was tested

Four niches were built from only a niche statement and gave 100 different lists each: IT professionals into AI careers, dental clinic owners in Texas, business coaches, and HR directors in UK manufacturing. Three of them were tightened by hand after the first test, and the rules were updated so that the skill now catches the same mistakes. The files are in [`examples`](examples). A few Google searches were opened to see real results. The LinkedIn searches were not opened from a signed in account.

## The method

It comes from the Growthat "100 Lead List Building Challenge". [docs/training-steps.md](docs/training-steps.md) has every step with its time, and says which parts this skill added.

## Licence

[MIT](LICENSE). You may use, change and share it, also commercially, as long as the licence text stays with it.
