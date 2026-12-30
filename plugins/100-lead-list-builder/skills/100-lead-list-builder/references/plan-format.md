# Plan format

One JSON file. The script adds quote marks, `AND`, `OR`, `site:`, `after:` and links, so write plain words.

```json
{
  "niche": "I help experienced IT professionals move into AI careers with a 12 week coaching program",
  "niche_type": "professional",
  "location": "United States",
  "job_titles": ["Senior Software Engineer", "Engineering Manager", "Technical Lead", "Solutions Architect", "Project Manager"],
  "not_buyers": ["Career Coach", "AI Trainer", "Recruiter"],
  "assumptions": ["No location was given, so United States was used."],
  "persona": {
    "who": "Senior software engineers and engineering managers, 8 or more years in",
    "wants": "An AI role without starting from zero",
    "symptoms": ["Taking AI courses", "Posting a new certificate", "AI in the headline"]
  },
  "skipped": {},
  "lists": [
    {
      "name": "Senior engineers who follow Andrew Ng",
      "psychology": "influencer",
      "run_on": "linkedin_people",
      "terms": ["Senior Software Engineer"],
      "followers_of": "Andrew Ng",
      "location": "India",
      "filters": ["Connections: 2nd"],
      "why": "They already learn AI from Andrew Ng, so they know the shift is needed.",
      "hook": "Saw that you follow Andrew Ng. Those courses got a lot of engineers started."
    }
  ]
}
```

## Top level

| Field | Needed | Meaning |
|---|---|---|
| `niche` | yes | The statement as the user wrote it |
| `niche_type` | yes | `professional` or `local` |
| `location` | yes | Used for every list that has none of its own |
| `job_titles` | yes | 5 or more titles as written in a profile. Every `linkedin_people` list must start with one of them |
| `not_buyers` | yes | 3 or more phrases that mark a competitor or a seller. A search holding one is rejected |
| `assumptions` | no | What you decided for the user |
| `persona` | no | Any keys with text or lists. Shown on the Persona tab |
| `skipped` | no | Psychology key to reason. Only `edtech`, `hiring`, `linkedin_events`, `linkedin_groups` |
| `outreach_script`, `follow_up_script` | no | The user's own script. `{personalisation}` is replaced by each list's `hook` |
| `lists` | yes | The rows |

## Each list

| Field | Meaning |
|---|---|
| `name` | Short label for the user |
| `psychology` | One of the 12 keys |
| `run_on` | `linkedin_people`, `linkedin_posts`, `linkedin_events`, `linkedin_groups`, `linkedin_jobs`, `google`, `google_maps` |
| `terms` | Phrases that must all match. For `linkedin_people`: 1 to 3, job title first |
| `any_of` | Google only: phrases where any one is enough |
| `site` | Google only: `linkedin.com/in/`, `linkedin.com/posts/`, `kaggle.com` |
| `recent_days` | Google only: newer than this many days. Required for `linkedin.com/posts/`; 60 to 90 suits posts |
| `followers_of` | One person, spelled as on LinkedIn |
| `location` | City or country. Leave out to use the top level one |
| `filters` | Extra filters the user sets by hand (the sheet marks them so), such as `Industry: Software Development`, `School: Coursera`, `Connections: 2nd` |
| `why` | Why these people are likely to buy |
| `hook` | Needed. One opening line for this list, true for the user. Change this per list, not the script |
| `check` | What the user should confirm first, if you could not |

On Google, a place is just another phrase: add `"India"` or `"Austin"` to `terms`.
