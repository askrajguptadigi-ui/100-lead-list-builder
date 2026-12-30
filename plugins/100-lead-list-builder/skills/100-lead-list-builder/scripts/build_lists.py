#!/usr/bin/env python3
"""Turn a plan of lead lists (JSON) into checked, clickable search lists.

    python3 build_lists.py plan.json --out OUTPUT_FOLDER [--count 100] [--check]

Writes lead-lists.csv always, and lead-lists.xlsx when openpyxl is installed.
Standard library only otherwise. Makes no network calls.
Exit codes: 0 = written, 1 = the plan broke a rule (every problem is printed), 2 = bad input.
"""
import argparse
import csv
import datetime as dt
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

# Order follows the "psychologies" in the training sheet.
PSYCHOLOGIES = {
    "influencer": "Influencer",
    "community": "Community",
    "certification": "Certification or achievement",
    "google": "Google Boolean search",
    "other_sites": "5 other websites",
    "viral_post": "Viral post",
    "edtech": "Edtech",
    "linkedin_events": "LinkedIn events",
    "linkedin_groups": "LinkedIn groups",
    "buying_intent": "Buying intent keywords",
    "hiring": "Hiring",
    "industry_college": "Industries and colleges",
}
MIN_PER_PSYCHOLOGY = 3  # the training's own minimum
OPTIONAL = {"edtech", "hiring", "linkedin_events", "linkedin_groups"}
RUN_ON = {
    "linkedin_people": "LinkedIn > People",
    "linkedin_posts": "LinkedIn > Posts",
    "linkedin_events": "LinkedIn > Events",
    "linkedin_groups": "LinkedIn > Groups",
    "linkedin_jobs": "LinkedIn > Jobs",
    "google": "Google",
    "google_maps": "Google Maps",
}
LINKEDIN_PATH = {
    "linkedin_people": "people",
    "linkedin_posts": "content",
    "linkedin_events": "events",
    "linkedin_groups": "groups",
}
# LinkedIn location ids. Any place not listed is written as a manual filter, never guessed.
GEO = {
    "united states": "103644278", "usa": "103644278", "us": "103644278",
    "united kingdom": "101165590", "uk": "101165590", "canada": "101174742",
    "india": "102713980", "germany": "101282230", "france": "105015875",
    "australia": "101452733", "netherlands": "102890719", "singapore": "102454443",
    "united arab emirates": "104305776", "uae": "104305776", "mumbai": "106164952",
}
COUNTRY_WORDS = set(GEO) - {"mumbai", "us"} | {
    "ireland", "new zealand", "south africa", "spain", "italy", "saudi arabia", "qatar",
    "malaysia", "indonesia", "philippines", "nigeria", "kenya", "brazil", "mexico",
    "pakistan", "bangladesh", "sri lanka", "nepal", "japan", "europe", "asia", "global",
}
PLURAL_TITLE = re.compile(
    r"\b(managers|engineers|coaches|owners|founders|directors|consultants|professionals|"
    r"leaders|executives|developers|dentists|doctors|lawyers|trainers|analysts|architects|"
    r"designers|recruiters|marketers|agents|brokers|advisors|therapists|entrepreneurs|"
    r"specialists|freelancers|surgeons|realtors|accountants|speakers|authors)$", re.I)
YEARS = re.compile(r"\b\d+\s*(\+|to|-|–)?\s*\d*\s*\+?\s*(years?|yrs?)\b", re.I)
PLACEHOLDER = re.compile(
    r"\[|\]|<|>|\{|\}|\bxyz\b|\bTBD\b|\bTODO\b|lorem|your (city|niche|title|keyword|industry)|"
    r"\b(city|influencer|community|certification) name\b|\binsert\b", re.I)
SHARED = re.compile(r"\b(fellow (?!of\b)|we both\b|we are both\b|we're both\b|you and i\b|like me\b)|"
                    r"\b(follow|i am|i'm)\b[^.?!]*\b(too|as well)\b", re.I)
RESULT_CLAIM = re.compile(r"\b(we|i) (have )?(helped|got|doubled|cut|saved)\b", re.I)
SITE = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+(/[\w\-./]*)?$", re.I)

HEADERS = [
    # the training sheet, in its own order
    "S. No.", "Keywords (For your use)",
    "Searches (paste in the search box)", "Additional Filter", "Result link",
    "Outreach Script (connection note)", "Follow up Script", "Kill?",
    "Warm outreach script", "5130 Scripts",
    # added by this skill
    "Psychology", "Open in", "Why these people", "Personalisation line",
    "Check first", "Results found", "Size check", "Messages sent", "Replies", "Colour", "Next step",
]
ADDED_FROM = 11  # 1-based column where this skill's own columns start


def clean(text):
    text = str(text or "").replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", text).strip().strip('"').strip()


def place_key(name):
    """One key per place, so that "US" and "United States" count as the same."""
    return GEO.get(name.lower(), name.lower())


def singular(text):
    return re.sub(r"ies$", "y", text) if text.endswith("ies") else re.sub(r"(ch|sh|ss|x)es$|s$", r"\1", text)


def as_list(value):
    if value is None or value == "":
        return []
    return [clean(v) for v in (value if isinstance(value, list) else [value]) if clean(v)]


def load(path):
    try:
        plan = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"Cannot read the plan: {exc}")
        sys.exit(2)
    if not isinstance(plan, dict) or not isinstance(plan.get("lists"), list):
        print("The plan must be a JSON object with a \"lists\" array.")
        sys.exit(2)
    return plan


def normalise(plan):
    rows = []
    for raw in plan["lists"]:
        raw = raw if isinstance(raw, dict) else {}
        days = raw.get("recent_days")
        rows.append({
            "name": clean(raw.get("name")),
            "psychology": clean(raw.get("psychology")).lower(),
            "run_on": clean(raw.get("run_on")).lower(),
            "terms": as_list(raw.get("terms")),
            "any_of": as_list(raw.get("any_of")),
            "site": clean(raw.get("site")).lower().removeprefix("https://").removeprefix("http://").removeprefix("www."),
            "followers_of": clean(raw.get("followers_of")),
            "location": clean(raw.get("location")) or clean(plan.get("location")),
            "filters": as_list(raw.get("filters")),
            "recent_days": days if isinstance(days, int) and not isinstance(days, bool) else None,
            "recent_raw": days,
            "why": clean(raw.get("why")),
            "hook": clean(raw.get("hook")),
            "check": clean(raw.get("check")),
        })
    return rows


def query(row, today):
    quoted = [f'"{t}"' for t in row["terms"]]
    if row["run_on"] == "google":
        parts = [f'site:{row["site"]}'] if row["site"] else []
        parts += quoted
        if row["any_of"]:
            parts.append("(" + " OR ".join(f'"{t}"' for t in row["any_of"]) + ")")
        if row["recent_days"]:
            parts.append("after:" + (today - dt.timedelta(days=row["recent_days"])).isoformat())
        return " ".join(parts)
    if row["run_on"] == "google_maps":
        return " ".join(row["terms"]) + (f' in {row["location"]}' if row["location"] else "")
    return " AND ".join(quoted)


def link(row, text):
    run_on = row["run_on"]
    q = quote(text, safe="")
    if run_on == "google":
        return "https://www.google.com/search?q=" + q
    if run_on == "google_maps":
        return "https://www.google.com/maps/search/" + q
    if run_on == "linkedin_jobs":
        url = "https://www.linkedin.com/jobs/search/?keywords=" + q
        return url + ("&location=" + quote(row["location"], safe="") if row["location"] else "")
    url = f"https://www.linkedin.com/search/results/{LINKEDIN_PATH[run_on]}/?keywords={q}"
    geo = GEO.get(row["location"].lower())
    if run_on == "linkedin_people" and geo:
        url += "&geoUrn=" + quote(f'["{geo}"]', safe="")
    if run_on == "linkedin_posts":
        url += "&datePosted=" + quote('"past-month"', safe="") + "&sortBy=" + quote('"date_posted"', safe="")
    return url


def filter_text(row):
    out, run_on = [], row["run_on"]
    if run_on == "linkedin_people":
        if row["location"]:
            known = row["location"].lower() in GEO
            out.append(f'Locations: {row["location"]}' + (" (already in the link)" if known else " (set by hand)"))
        if row["followers_of"]:
            out.append(f'All filters > Followers of: {row["followers_of"]} (set by hand)')
    elif run_on == "linkedin_posts":
        out.append("Date posted: Past month (already in the link). Posts cannot be filtered by place")
    elif run_on == "linkedin_jobs" and row["location"]:
        out.append(f'Location: {row["location"]} (already in the link)')
    out += [f if "by hand" in f else f"{f} (set by hand)" for f in row["filters"]]
    return "; ".join(out)


def check(rows, plan, count, today):
    errors, warnings = [], []
    if len(rows) != count:
        errors.append(f"Need exactly {count} lists, the plan has {len(rows)}.")
    seen, cores = {}, defaultdict(list)
    signals, influencers, first = Counter(), Counter(), Counter()
    titles = {t.lower() for t in as_list(plan.get("job_titles"))}
    sellers = [t.lower() for t in as_list(plan.get("not_buyers"))]
    places = {r["location"].lower() for r in rows if r["location"]}
    kind = clean(plan.get("niche_type")).lower()
    if kind not in ("professional", "local"):
        errors.append("niche_type must be professional or local.")
    if len(titles) < 5:
        errors.append("\"job_titles\" needs at least 5 titles that buyers write in a profile.")
    if len(sellers) < 3:
        errors.append("\"not_buyers\" needs at least 3 phrases that mark a competitor or seller, not a buyer.")
    for n, r in enumerate(rows, 1):
        def bad(msg, n=n, r=r):
            errors.append(f"List {n} ({r['name'] or 'no name'}): {msg}")
        if r["psychology"] not in PSYCHOLOGIES:
            bad(f"psychology must be one of {', '.join(PSYCHOLOGIES)}.")
        if r["run_on"] not in RUN_ON:
            bad(f"run_on must be one of {', '.join(RUN_ON)}.")
            continue
        if not r["name"]:
            bad("needs a short name.")
        if not r["why"]:
            bad("needs \"why\": the reason these people are likely to buy.")
        if not r["hook"]:
            bad("needs \"hook\": one opening line that is true for the user.")
        elif SHARED.search(r["hook"]) and r["run_on"] not in ("linkedin_events", "linkedin_groups"):
            bad(f"the hook claims something the user may not share: {r['hook'][:60]!r}.")
        if not r["terms"] and not (r["run_on"] == "google" and r["any_of"]):
            bad("needs at least one search term.")
            continue
        words = r["terms"] + r["any_of"]
        for t in words + [r["name"], r["followers_of"], r["location"]]:
            if PLACEHOLDER.search(t):
                bad(f"placeholder left in: {t!r}.")
        if '"' in "".join(words):
            bad("leave quote marks out of terms, the script adds them.")
        for t in words:
            if re.search(r"\b(AND|OR|NOT)\b", t):
                bad(f"{t!r} holds an operator. Put each phrase in its own term.")
            for s in sellers:
                if s in t.lower():
                    bad(f"{t!r} finds sellers ({s!r} is in not_buyers), not buyers.")
            if len(t.split()) > 7:
                bad(f"{t!r} is too long, nobody has that exact phrase.")
        if len({t.lower() for t in words}) != len(words):
            bad("the same term appears twice.")
        if r["recent_raw"] is not None and (r["recent_days"] is None or not 1 <= r["recent_days"] <= 365):
            bad("recent_days must be a whole number from 1 to 365.")
        if r["any_of"] and r["run_on"] != "google":
            bad("any_of works on google only. On LinkedIn make separate lists.")
        if r["run_on"] == "linkedin_people":
            if len(r["terms"]) > 3:
                bad("use 1 to 3 terms: one job title AND one signal.")
            for t in r["terms"]:
                if YEARS.search(t):
                    bad(f"{t!r}: nobody writes years like this. Use a seniority title.")
                if t.lower() in COUNTRY_WORDS or t.lower() in places:
                    bad(f"{t!r} is a place. Use \"location\".")
                if singular(t.lower()) in titles and t.lower() not in titles:
                    bad(f"{t!r} is plural. People write the singular in a profile.")
                if re.search(r"\bprofessionals$", t, re.I):
                    bad(f"{t!r}: nobody calls themselves this. Use a job title or a real signal.")
            title = r["terms"][0].lower()
            first[title] += 1
            if PLURAL_TITLE.search(title):
                bad(f"{r['terms'][0]!r} is plural. People write the singular in a profile.")
            elif titles and title not in titles:
                bad(f"the first term {r['terms'][0]!r} is not in \"job_titles\". Start with a job title.")
            if len(r["terms"]) < 2 and not r["followers_of"] and not r["filters"]:
                bad("a job title alone is not a list. Add a signal or a filter.")
            for t in r["terms"][1:]:
                signals[t.lower()] += 1
                if re.fullmatch(r"[A-Z]{2,6} [A-Z]{2,6}", t):
                    warnings.append(f"List {n}: {t!r} looks like two short names glued together. "
                                    "Split them unless people really write it that way.")
        if re.search(r"\b(he|she|his|her|him|hers)\b", r["why"] + " " + r["hook"], re.I):
            bad("write the person's name or \"they\", not he or she.")
        if len(r["hook"]) > 200:
            bad("the hook is over 200 characters, keep it to one line.")
        if RESULT_CLAIM.search(r["hook"]):
            warnings.append(f"List {n}: the hook claims a result. Keep it only if the user gave it to you: {r['hook'][:80]!r}")
        if r["psychology"] == "influencer":
            if r["run_on"] == "linkedin_people" and not r["followers_of"]:
                bad("an influencer list needs one name in followers_of.")
            if re.search(r";| and |, (?![A-Z.]{2,5}\b)", r["followers_of"]):
                bad("one influencer per list.")
        if r["followers_of"]:
            influencers[r["followers_of"].lower()] += 1
        if r["run_on"] == "google":
            if r["site"] and not SITE.match(r["site"]):
                bad(f"site {r['site']!r} is not a plain domain or path.")
            if "linkedin.com/posts" in r["site"] and not r["recent_days"]:
                bad("a post search needs recent_days, an old post is not buying intent.")
            if len(query(r, today).split()) > 32:
                bad("over 32 words, Google ignores the rest.")
        if r["psychology"] == "google" and r["run_on"] == "google" and "linkedin.com/" not in r["site"]:
            bad("Google Boolean lists use a linkedin.com site, other sites go under other_sites.")
        if r["psychology"] == "other_sites":
            if r["run_on"] not in ("google", "google_maps"):
                bad("other_sites runs on google or google_maps.")
            elif "linkedin.com" in r["site"]:
                bad("other_sites needs a site that is not LinkedIn.")
        if r["run_on"] in ("linkedin_people", "linkedin_jobs", "google_maps") and not r["location"]:
            bad("needs a location.")
        if r["run_on"] == "google_maps" and any(p in t.lower() for t in r["terms"] for p in places):
            bad("the place is added from \"location\", leave it out of terms.")
        terms = frozenset(t.lower() for t in r["terms"])
        rest = (r["run_on"], r["site"], frozenset(t.lower() for t in r["any_of"]), r["followers_of"].lower())
        core = rest + (terms - {r["location"].lower()},)
        place = place_key(r["location"]) if r["run_on"] in ("linkedin_people", "linkedin_jobs", "google_maps") else ""
        manual = tuple(sorted(f.lower() for f in r["filters"])) if r["run_on"] == "linkedin_people" else ()
        key = rest + (terms, place, manual)
        if key in seen:
            bad(f"same search as list {seen[key]}.")
        seen.setdefault(key, n)
        cores[core].append(n)

    skipped = plan.get("skipped") or {}
    if not isinstance(skipped, dict):
        errors.append("\"skipped\" must be an object: psychology to reason.")
        skipped = {}
    per = Counter(r["psychology"] for r in rows)
    scale = min(1, count / 100)
    need = max(1, round(MIN_PER_PSYCHOLOGY * scale))
    for key in PSYCHOLOGIES:
        if key in skipped:
            if key not in OPTIONAL:
                errors.append(f"{key} cannot be skipped. Only {', '.join(sorted(OPTIONAL))} can.")
            elif not clean(skipped[key]):
                errors.append(f"Say why {key} was skipped.")
        elif per[key] < need:
            errors.append(f"{key} has {per[key]} lists, needs at least {need}"
                          + (" (or a reason under \"skipped\")." if key in OPTIONAL else "."))
    sites = {r["site"].split("/")[0] or r["run_on"] for r in rows if r["psychology"] == "other_sites"}
    if count >= 50 and len(sites) < 5:
        errors.append(f"other_sites uses {len(sites)} different sites, needs at least 5.")
    local = kind == "local"
    repeats = sum(len(v) - 1 for v in cores.values())
    cap = round(count * (0.4 if local else 0.15))
    if repeats > cap:
        errors.append(f"{repeats} lists only change the place or a filter of another list, the most is {cap}.")
    for field, label in (("hook", "opening line"), ("why", "reason")):
        for text, times in Counter(r[field].lower() for r in rows if r[field]).items():
            if times > 3:
                errors.append(f"The same {label} is used in {times} lists: {text[:60]!r}. Write one for each list.")
    people = sum(first.values())
    for title, times in first.items():
        if not local and people >= 20 and times > people * 0.3:
            errors.append(f"{title!r} starts {times} of {people} people lists, the most is {int(people * 0.3)}. Use more job titles.")
    for term, times in signals.items():
        if times > max(4, round(8 * scale)):
            errors.append(f"The signal {term!r} is used in {times} people lists. Use other signals.")
    for name, times in influencers.items():
        if times > 3:
            errors.append(f"{name!r} is used in {times} lists, the most is 3.")
    if not clean(plan.get("niche")):
        errors.append("\"niche\" is empty.")
    return errors, warnings


def table(rows, plan, today):
    script = str(plan.get("outreach_script") or "").strip()
    follow = str(plan.get("follow_up_script") or "").strip()
    out = []
    for n, r in enumerate(rows, 1):
        text = query(r, today)
        big = f'IF(P{n + 1}>500,"Too big: narrow it","Good size")' if r["run_on"] == "linkedin_people" else '"Has results"'
        note = script.replace("{personalisation}", r["hook"]) if script else ""
        line = n + 1
        out.append([
            n, r["name"], text, filter_text(r), link(r, text), note, follow,
            f'=IF(T{line}="Red","KILL","")', "", "",
            PSYCHOLOGIES[r["psychology"]], RUN_ON[r["run_on"]], r["why"], r["hook"], r["check"], "",
            f'=IF(P{line}="","",IF(P{line}=0,"Empty: loosen it",{big}))',
            "", "",
            f'=IF(OR(N(R{line})<50,S{line}=""),"",IF(N(S{line})=0,"Red",IF(N(S{line})>=7,"Green","Yellow")))',
            f'=IF(T{line}="","",IF(T{line}="Red","Stop this list",IF(T{line}="Green",'
            f'"Send 100 next week: 50 with script 1, 50 with script 2","Send 50 more next week")))',
        ])
    return out


def write_csv(path, data):
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        csv.writer(fh).writerows([HEADERS] + data)


def write_xlsx(path, data, rows, plan):
    from openpyxl import Workbook
    from openpyxl.formatting.rule import CellIsRule
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    ws = wb.active
    ws.title = "100 Lead Lists" if len(rows) == 100 else "Lead Lists"
    ws.append(HEADERS)
    for line in data:
        ws.append(line)
    head, own = PatternFill("solid", fgColor="1F3864"), PatternFill("solid", fgColor="4A6FA5")
    for i, cell in enumerate(ws[1], 1):
        cell.fill = own if i >= ADDED_FROM else head
        cell.font = Font(bold=True, color="FFFFFF")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    widths = [6, 32, 52, 38, 16, 34, 26, 8, 20, 16, 22, 18, 44, 40, 26, 10, 18, 10, 9, 10, 30]
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width
    for line in ws.iter_rows(min_row=2):
        for cell in line:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        url = line[4].value
        line[4].value, line[4].hyperlink = "Open search", url
        line[4].font = Font(color="0563C1", underline="single")
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    area = f"T2:T{len(data) + 1}"
    for word, colour in (("Red", "F4B6B6"), ("Yellow", "FFE699"), ("Green", "B7DFB0")):
        ws.conditional_formatting.add(area, CellIsRule(operator="equal", formula=[f'"{word}"'],
                                                       fill=PatternFill("solid", bgColor=colour)))
    info = wb.create_sheet("Persona")
    info.append(["Niche statement", clean(plan.get("niche"))])
    info.append(["Location used", clean(plan.get("location"))])
    for note in as_list(plan.get("assumptions")):
        info.append(["Assumption", note])
    for key, value in (plan.get("persona") or {}).items():
        info.append([key.replace("_", " ").capitalize(), ", ".join(as_list(value))])
    for key, reason in (plan.get("skipped") or {}).items():
        info.append([f"Skipped: {PSYCHOLOGIES.get(key, key)}", clean(reason)])
    how = wb.create_sheet("How to use")
    for step in HOW_TO:
        how.append([step])
    for sheet, wide in ((info, (28, 110)), (how, (120,))):
        for i, width in enumerate(wide, 1):
            sheet.column_dimensions[get_column_letter(i)].width = width
        for line in sheet.iter_rows():
            for cell in line:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(path)


HOW_TO = [
    "One row is one lead list: a saved search that opens a page of people. It is not one person.",
    "1. Sign in to LinkedIn, click Open search, then set the filters marked (set by hand).",
    "2. Type the number of results in Results found. Under 500 people is best. Too big: choose a city, then an industry or 2nd degree.",
    "3. Read the first page yourself. If the people are wrong, fix or delete the row.",
    "4. Pick ONE outreach script and use it for every list. Change only the personalisation line.",
    "5. Send 50 messages per list, about 30 to 35 a day and 200 a week in total, in small batches.",
    "6. After 2 to 3 days fill in Messages sent and Replies. The colour appears once 50 are sent.",
    "7. Red (0 replies): stop. Yellow (some replies): send 50 more next week. Green (7 or more): send 100 next week, 50 with script 1 and 50 with script 2.",
    "8. The winning list with the winning script is the one to scale.",
    "9. Build one new list a day.",
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--out", default="lead-lists-output")
    ap.add_argument("--count", type=int, default=100)
    ap.add_argument("--check", action="store_true", help="only check the plan, write nothing")
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today(), help=argparse.SUPPRESS)
    args = ap.parse_args()
    plan = load(args.plan)
    rows = normalise(plan)
    errors, warnings = check(rows, plan, args.count, args.today)
    for w in warnings:
        print("LOOK AT:", w)
    if errors:
        print(f"\n{len(errors)} problem(s) to fix in the plan:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    per = Counter(r["psychology"] for r in rows)
    print(f"OK: {len(rows)} different lists.")
    print("  " + ", ".join(f"{PSYCHOLOGIES[k]} {per[k]}" for k in PSYCHOLOGIES if per[k]))
    marked = [str(n) for n, r in enumerate(rows, 1) if r["check"]]
    print(f"  {len(marked)} lists have a note in \"Check first\"" + (": " + ", ".join(marked) if marked else "."))
    if not str(plan.get("outreach_script") or "").strip():
        print("  No outreach_script in the plan, so the script columns are blank. Tell the user.")
    if args.check:
        return
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    data = table(rows, plan, args.today)
    write_csv(out / "lead-lists.csv", data)
    print("Wrote", out / "lead-lists.csv")
    try:
        write_xlsx(out / "lead-lists.xlsx", data, rows, plan)
        print("Wrote", out / "lead-lists.xlsx")
    except ImportError:
        print("openpyxl is not installed, so only the CSV was written. It opens in Google Sheets and Excel.")


if __name__ == "__main__":
    main()
