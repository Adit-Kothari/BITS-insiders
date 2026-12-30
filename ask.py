"""Answer one question in a sentence or two, with its source.

python ask.py "cse cutoff goa"
python ask.py "mess timings" --campus hyderabad
python ask.py "is attendance compulsory" --why      also show how it chose

With data/embeddings.npz and a Gemini key in .env, the answer is written by Gemini
from the project's own data (see rag.py). Add --simple for the version below, which
needs neither:
  1. Numbers and dates come from data/facts.csv, never from search.
  2. Everything else: find the best passage, then keep only the sentences that
     match the question.
  3. If the best passage does not cover the question, say so.
"""
import argparse
import csv
import re
import sys

from search import Search, load, words

MIN_COVERAGE = 0.7         # share of the question an answer must cover
MAX_ANSWER = 380           # characters
CANDIDATES = 8             # passages checked before giving up
CAMPUSES = ("pilani", "goa", "hyderabad")

# ---------- 1. Facts: numbers and dates ----------

BRANCHES = [               # (words in the question, programme name in facts.csv)
    (r"cse?|comp(uter)? sci(ence)?|computers?", "B.E. Computer Science"),
    (r"mnc|math(ematic)?s (and|&) comput\w+", "B.E. Mathematics and Computing"),
    (r"ece|electronics (and|&) communication", "B.E. Electronics and Communication"),
    (r"electronics (and|&) computer", "B.E. Electronics and Computer"),
    (r"eee|electrical( (and|&) electronics)?", "B.E. Electrical and Electronics"),
    (r"eni|e&i|instru\w*|electronics (and|&) instru\w+", "B.E. Electronics and Instrumentation"),
    (r"mech(anical)?", "B.E. Mechanical"),
    (r"chemical", "B.E. Chemical"),
    (r"manu(facturing)?", "B.E. Manufacturing"),
    (r"civil", "B.E. Civil"),
    (r"environment\w*", "B.E. Environmental and Sustainability"),
    (r"pharmaceutical", "B.E. Pharmaceutical"),
    (r"b\.? ?pharm\w*|pharmacy", "B.Pharm."),
    (r"eco(nomics)?", "M.Sc. Economics"),
    (r"semiconductors?|nanoscience", "M.Sc. Semiconductor and Nanoscience"),
    (r"m\.?sc\.? math\w*", "M.Sc. Mathematics"),
    (r"physics", "M.Sc. Physics"),
    (r"chemistry", "M.Sc. Chemistry"),
    (r"bio(logy|logical( sciences)?)?", "M.Sc. Biological Sciences"),
]
LATEST = "2026-27"
OTHER_COLLEGES = r"iits?|nits?|iiits?|vit|manipal|srm|dtu|nsut|iisc|iisers?|bitsom|dubai|mumbai"


def rupees(value):
    """291500 -> Rs. 2,91,500"""
    digits, groups = str(int(float(value))), []
    digits, last = digits[:-3], digits[-3:]
    while digits:
        groups.insert(0, digits[-2:])
        digits = digits[:-2]
    return "Rs. " + ",".join([*groups, last])


def nice_date(text):
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    return re.sub(r"(\d{4})-(\d\d)-(\d\d)",
                  lambda m: f"{int(m[3])} {months[int(m[2]) - 1]} {m[1]}", text)


class Facts:
    def __init__(self, path="data/facts.csv"):
        with open(path, encoding="utf-8", newline="") as file:
            self.rows = list(csv.DictReader(file))

    def get(self, metric, **where):
        return [r for r in self.rows if r["metric"] == metric
                and all(r[key] == value for key, value in where.items())]

    def answer(self, question, campus):
        """Return (answer, source rows), or None when this is not a facts question."""
        q = question.lower()
        has = lambda pattern: re.search(rf"\b({pattern})\b", q)
        branch = next((name for pattern, name in BRANCHES if has(pattern)), None)

        if has(OTHER_COLLEGES):
            return "I only cover the Pilani, Goa and Hyderabad campuses of BITS, so I can't answer about other colleges.", []
        if (has(r"will i|can i|chances?|enough|possible") and has(r"\d{2,3}")
                and (branch or has("marks|score|bitsat")) and not has("pcm|12th|board|percent|years?")):
            return self.no_prediction(branch, campus)
        if has(r"cut ?-?offs?") or (branch and has("marks|score|bitsat")):
            return self.cutoff(branch, campus)
        if has(r"packages?|ctc|salary|salaries|lpa") or (has("placements?|placed") and has(
                "average|median|highest|percentage|percent|rate|how many|statistics|stats")):
            return self.placements(q, has, branch, campus)
        if has(r"mess|breakfast|lunch|dinner|snacks") and has("timings?|times?|when|open"):
            return self.mess(has, campus)
        if has(r"curfew|in-?time|gate|come back|get back") and has("hostel|campus|gate|curfew"):
            return self.curfew(campus)
        if has(r"ps|practice school|ps-?(1|2|i|ii)") and has("long|duration|months?|weeks?|stipend|paid|pay"):
            return self.practice_school(has)
        if has(r"when|dates?|deadline") and has("bitsat|apply|application|session|exam|result|form"):
            return self.dates(has)
        if has(r"girls?|female|gender|women") and has("ratio|how many|percentage|percent|number"):
            return self.ratio()
        if has(r"fees?|costs?|expenses?|how much") and not has(
                "refunds?|withdraw\\w*|loans?|scholarships?|waivers?|foreign|nri|application|exam|mba|ph\\.?d|m\\.?tech|m\\.?e|inst+al+ments?"):
            return self.fees(has, campus)
        return None

    def cutoffs(self, branch, campus):
        rows = [r for r in self.get("bitsat_cutoff", year=LATEST) if r["programme"] == branch]
        return [r for r in rows if not campus or r["campus"].lower() == campus]

    def cutoff(self, branch, campus):
        if not branch:
            return "Which branch? Ask for example: \"cse cutoff goa\".", []
        rows = self.cutoffs(branch, campus)
        if not rows:
            return f"I have no {LATEST} cutoff for {branch} at {campus.title()}.", self.cutoffs(branch, None)
        marks = ", ".join(f"{r['campus']} {r['value']}" for r in rows)
        return f"{branch}, {LATEST} final cutoff: {marks} (out of 390). Cutoffs change every year.", rows

    def no_prediction(self, branch, campus):
        text = "I can't predict admission."
        rows = self.cutoffs(branch, campus) if branch else []
        if rows:
            marks = ", ".join(f"{r['campus']} {r['value']}" for r in rows)
            return f"{text} For comparison, the {LATEST} final cutoff for {branch} was: {marks}.", rows
        return f"{text} Name a branch and I can show its past cutoff.", []

    def placements(self, q, has, branch, campus):
        if branch:
            rows = self.get("average_ctc_by_branch", programme=branch)
            text = f"BITS does not publish recent placement figures by branch, so I can't answer for {branch}."
            if rows:
                text += (f" The only figure I have is old: a {rows[0]['value']} LPA average in {rows[0]['year']}, "
                         "reported by a student newspaper.")
            return text, rows
        if has("highest|maximum|top"):
            return "I don't have a reliable source for the highest package.", []
        if has("percentage|percent|rate|how many"):
            wanted = "2023-24"
            if campus == "hyderabad":
                rows = self.get("placement_rate_first_degree", campus="Hyderabad")
                if rows:
                    return f"At Hyderabad, {rows[0]['value']}% of registered first-degree students were placed in {rows[0]['year']}.", rows
            total = self.get("graduated_on_time", year=wanted)[0]
            placed = self.get("students_placed", year=wanted)[0]
            study = self.get("chose_higher_studies", year=wanted)[0]
            return (f"In {wanted}, {placed['value']} of {total['value']} four-year graduates were placed and "
                    f"{study['value']} chose higher studies (all campuses together)."), [placed]
        median = self.get("median_ctc", year="2024-25")[0]
        average = self.get("average_ctc", year="2024-25")[0]
        early = self.get("median_ctc", year="2026-27")[0]
        text = f"In 2024-25 the average was {average['value']} LPA and the median {median['value']} LPA."
        local = self.get("median_ctc", campus="Hyderabad", year="2023-24") if campus == "hyderabad" else []
        if local:
            mean = self.get("average_ctc", campus="Hyderabad", year="2023-24")[0]
            return (f"At Hyderabad in 2023-24 the average was {mean['value']} LPA and the median {local[0]['value']} LPA. "
                    + text.replace("In 2024-25", "For BITS overall in 2024-25")), [local[0], median]
        return (f"{text} For 2026-27 only early figures exist: a {early['value']} LPA median in phase 1, "
                "and early figures run higher than full-year ones."), [median, early]

    def mess(self, has, campus):
        if campus not in (None, "hyderabad"):
            return f"I only have official mess timings for Hyderabad, not {campus.title()}.", []
        meals = ["breakfast", "lunch", "snacks", "dinner"]
        asked = [m for m in meals if has(m)] or meals
        rows = [self.get(m)[0] for m in asked]
        times = ", ".join(f"{r['metric']} {r['value'].replace('-', ' to ')}" for r in rows)
        return f"Hyderabad mess timings: {times}.", rows

    def curfew(self, campus):
        if campus not in (None, "hyderabad"):
            return f"I only have the official return time for Hyderabad, not {campus.title()}.", []
        rows = self.get("return_to_campus_by")
        return ("At Hyderabad you must be back on campus by 22:30. You can go out between 06:00 and 20:30 "
                "with a day pass."), rows

    def practice_school(self, has):
        one = has("ps-?1|ps-?i|1|i")
        if has("stipend|paid|pay"):
            rows = self.get("ps2_average_stipend")
            return ("BITS gives an average PS-II stipend of about Rs. 58,000, without saying which year or "
                    "whether it is per month. It states no stipend for PS-I."), rows
        rows = self.get("ps1_duration") if one else self.get("ps2_duration")
        name = "PS-I" if one else "PS-II"
        return f"{name} lasts {rows[0]['value']} {rows[0]['unit']}.", rows

    def dates(self, has):
        second = has("session[- ]?(2|ii)|second session")
        if has("apply|application|form|deadline|last date"):
            row = self.get("session_2_application" if second else "session_1_application_deadline")[0]
            name = "The BITSAT 2027 Session 2 application window is" if second else "The last date to apply for BITSAT 2027 Session 1 is"
            return f"{name} {nice_date(row['value'])}. Dates can change, so check the official page.", [row]
        if has("results?|allotment"):
            row = self.get("iteration_1_result")[0]
            return f"The first admission list for BITSAT 2027 is due on {nice_date(row['value'])}. Dates can change.", [row]
        rows = self.get("session_1_exam") + self.get("session_2_exam")
        return (f"BITSAT 2027: Session 1 is {nice_date(rows[0]['value'])} and Session 2 is "
                f"{nice_date(rows[1]['value'])}. Dates can change, so check the official page."), rows

    def ratio(self):
        boys, girls = self.get("ug_students_male")[0], self.get("ug_students_female")[0]
        b, g = int(boys["value"]), int(girls["value"])
        return f"About {g / (b + g):.0%} are girls: {g:,} girls and {b:,} boys in four-year programmes (NIRF 2025).", [girls]

    def fees(self, has, campus):
        one = lambda metric, **where: self.get(metric, **where)[0]
        if has("minors?"):
            row = one("minor_programme_fee")
            return f"A minor costs {rupees(row['value'])} for {row['year']}, paid in two equal instalments.", [row]
        if has("hostel"):
            row = one("hostel_semester_1")
            return f"Hostel fee is {rupees(row['value'])} per semester in {row['year']}. It rises every year.", [row]
        if has("admission fee"):
            row = one("admission_fee")
            return f"The admission fee is {rupees(row['value'])}, paid once ({row['year']}).", [row]
        if has("caution|deposit"):
            row = one("caution_deposit")
            return f"The caution deposit is {rupees(row['value'])}, refundable after dues ({row['year']}).", [row]
        if has("mess|food"):
            row = one("mess_electricity_advance_per_semester")
            return (f"You pay a mess and electricity advance of {rupees(row['value'])} per semester ({row['year']}). "
                    "The actual bill depends on use."), [row]
        if has("ps(-?(1|2|i|ii))?|practice school|summer"):
            row = one("summer_term_fee_batch_2026", year="2027-28")
            return f"PS-I is charged as a summer term: {rupees(row['value'])} for students admitted in 2026.", [row]
        tuition = one("tuition_semester_1")
        if has("tuition|semester"):
            return f"Tuition is {rupees(tuition['value'])} per semester in {tuition['year']}. It rises every year.", [tuition]
        total = one("estimated_total_cost_4_years")
        return (f"About {rupees(total['value'])} for four years including hostel and mess, for the 2026 batch. "
                f"This is Hyderabad's official estimate; tuition is the same at all three campuses."), [total]


# ---------- 2. Search: everything else ----------

# Applicants and official documents use different words for the same thing. Each
# row is one idea: a passage containing any of its words covers that idea.
# Embedding search will replace this list.
SAME_IDEA = [set(row.split()) for row in """
food mess meal dining canteen eat
wifi internet
fest festival
club society
teacher professor faculty
sport football gym game
job placement
compulsory mandatory optional necessary
share shared double roommate occupancy single
change transfer switch
branch programme discipline
doctor medical hospital
loan
buy provide provided bought
good rate rated like better
girl female
class lecture
reservation quota
minimum eligibility eligible
12th board
time twice attempt attempted appeared both
latenight midnight night
rule regulation
""".strip().splitlines()]
PHRASES = [(r"wi[- ]?fi", "wifi"), (r"air[- ]?condition(ed|ing|er)?s?", "ac"), (r"\ba\.c\.?(?=\W)", "ac"),
           (r"late[- ]night|all[- ]night", "latenight"), (r"class 12|12th[- ]grade", "12th"),
           (r"no attendance", "attendance"), (r"practice school", "ps"), (r"\bps[- ]?i?i\b", "ps")]
COURSE_WORDS = r"course|courses|syllabus|subject|subjects|elective|electives|semester|curriculum|study in|[A-Z]{2,5} ?F\d{3}"
PARTNERS = r"RMIT|Buffalo|\bUB\b|UBITS|Iowa|\bISU\b|Rensselaer|\bRPI\b|Centrale|\bCSP\b|2\+2|foreign universit"
OPINION = r"good|bad|like|worth|better|experience|review|life|daily|routine|vibe|crowd|honest"
FILLER = set("bits bit campus college student any there give get got tell about much many i am was were please "
             "want know would should some work yes no life best own its it's not but also have has had pilani goa "
             "hyderabad so than then year study course subject learn taught".split())


def normal(text):
    for pattern, replacement in PHRASES:
        text = re.sub(pattern, replacement, text, flags=re.I)
    return text


def ideas_in(question):
    """The question as a list of ideas, each a set of words that mean the same."""
    ideas = []
    for word in words(normal(question)):
        idea = next((group for group in SAME_IDEA if word in group), {word})
        if word not in FILLER and idea not in ideas:
            ideas.append(idea)
    return ideas


def sentences(text):
    text = re.sub(r"\n(?=(\||- |\(?[a-z0-9]{1,2}[.)] ))", "\n\n", text)       # rows and list items stand alone
    parts = [" ".join(part.split()) for part in text.split("\n\n")]
    return [s for part in parts for s in re.split(r"(?<=[a-z0-9)%][.?!])\s+(?=[A-Z])", part) if s]


class Answerer:
    def __init__(self):
        search = load()
        self.facts = Facts()
        keep = [c for c in search.chunks if "About this source" not in c["heading"]
                and not re.search(r"\b(Dubai|Mumbai)\b", c["heading"])
                and len(re.findall(r"\b\d{1,3} [A-Z][a-z]+", c["text"])) < 10]      # recruiter lists mixed into text
        self.search = Search([{**c, "heading": normal(c["heading"]), "text": normal(c["text"]), "original": c}
                              for c in keep])

    def rarity(self, idea):
        return max((self.search.rarity(word) for word in idea if self.search.containing[word]),
                   default=self.search.rarity("a word found nowhere"))

    def coverage(self, ideas, text):
        """How much of the question this text covers, from 0 to 1. Rare words count more."""
        found = set(words(normal(text)))
        weights = [self.rarity(idea) for idea in ideas]
        return sum(w for w, idea in zip(weights, ideas) if idea & found) / (sum(weights) or 1)

    def allowed(self, chunk, question, campus):
        if campus and chunk["campus"] not in (campus, "all", "not_stated"):
            return False
        if chunk["category"] in ("courses", "programmes") and not re.search(COURSE_WORDS, question):
            return False
        if chunk["kind"] == "course_list":
            return False
        if re.search(PARTNERS, chunk["heading"] + chunk["text"]) and not re.search(PARTNERS, question, re.I):
            return False
        refund = r"refund|withdraw|forfeit"
        return bool(re.search(refund, question, re.I)) or not re.search(refund, chunk["text"], re.I)

    def best(self, question, campus):
        ideas = ideas_in(question)
        if not ideas:
            return []
        flat = [word for idea in ideas for word in idea]
        opinion = re.search(rf"\b({OPINION})\b", question, re.I)
        ranked = []
        for i, chunk in enumerate(self.search.chunks):
            keyword_score = self.search.score(i, flat)
            if not keyword_score or not self.allowed(chunk, question, campus):
                continue
            covered = self.coverage(ideas, chunk["heading"] + " " + chunk["text"])
            heading = chunk["heading"].split(" > ")[-1]
            focus = min(1, 2 * len(ideas) / (len(words(heading)) or 1))         # long headings match by luck
            in_heading = self.coverage(ideas, heading) * focus
            if re.match(r"what (is|are)\b", question, re.I) and heading.lower().startswith("what"):
                in_heading += 0.3
            trust = {"wikipedia": 0.7, "student experience": 1.1 if opinion else 0.7}.get(chunk["tier"], 1)
            if re.search(r"\b[A-Z]{2,5} G\d{3}", chunk["heading"]):
                trust *= 0.8                                  # G courses are for higher degrees
            ranked.append((covered ** 2 * (1 + in_heading) * trust * keyword_score ** 0.5, covered, chunk["original"]))
        return sorted(ranked, key=lambda r: -r[0])[:CANDIDATES]

    def shorten(self, question, chunk, text):
        """Keep the run of sentences that best matches the question."""
        parts, ideas = sentences(text), ideas_in(question)
        heading_answers = self.coverage(ideas, chunk["heading"].split(" > ")[-1]) >= 0.5
        if chunk["kind"] == "faq" or (len(text) <= 250 and heading_answers):
            return " ".join(parts[:4])
        choices = []
        for start in range(len(parts)):
            for end in range(start + 1, min(start + 3, len(parts)) + 1):
                run = " ".join(parts[start:end])
                if end > start + 1 and len(run) > MAX_ANSWER:
                    break
                score = self.coverage(ideas, run) - 0.05 * (end - start - 1)
                if heading_answers and start == 0:
                    score += 0.3                          # the section is about this: start at the top
                choices.append((score, -start, run))
        run = max(choices)[2]
        run = re.sub(r"^(Thus|However|Hence|Also|Moreover|Further),? (\w)", lambda m: m[2].upper(), run)
        return run if len(run) <= MAX_ANSWER * 1.5 else run[:MAX_ANSWER].rsplit(" ", 1)[0] + " ..."

    def read(self, question, chunk):
        """Return the short answer from one passage, any official correction, and how well it covers the question."""
        body = re.sub(r"\nVideo: \S+$", "", chunk["text"])
        body, _, official = body.partition("\nOfficial check: ")
        official, _, official_url = official.rstrip("]").partition(" [")
        if chunk["kind"] == "course":
            about = " ".join(re.sub(r"^Units.*?\n", "", body).split())
            text = f"{chunk['heading']}: {about[:MAX_ANSWER].rsplit(' ', 1)[0]} ..."
        else:
            text = self.shorten(question, chunk, body)
        unfinished = text.endswith(":") or len(text) < 3
        heading = chunk["heading"].split(" > ")[-1]
        covered = 0 if unfinished else self.coverage(ideas_in(question), f"{heading} {text} {official}")
        return text, official, official_url, covered

    def ask(self, question, campus=None):
        campus = campus or next((c for c in CAMPUSES if c in question.lower()), None)
        fact = self.facts.answer(question, campus)
        if fact:
            text, rows = fact
            sources = [f"{r['source_type']}, {r['year']}: {r['source_url']}" for r in rows]
            return {"answer": text, "sources": list(dict.fromkeys(sources)), "from": "facts", "ranked": []}
        ranked = self.best(question, campus)
        ranked = [(*r, *self.read(question, r[2])) for r in ranked if r[1] >= MIN_COVERAGE]
        ranked = [r for r in ranked if r[-1] >= MIN_COVERAGE]          # the sentences must cover it, not just the passage
        if not ranked:
            return {"answer": "I don't have a reliable answer to that.", "sources": [], "from": "none", "ranked": ranked}
        chunk, text, official, official_url = ranked[0][2:6]
        if chunk["tier"] == "student experience":
            text = f"One student's account: {text}"
            if official and self.coverage(ideas_in(question), official) >= 0.25:
                text = f"Official position: {official[0].upper()}{official[1:]}\n{text}"
        page = f", page {chunk['page']}" if chunk["page"] else ""
        place = "" if chunk["campus"] in ("all", "not_stated") else f"{chunk['campus'].title()} campus, "
        video = re.search(r"Video: (\S+)", chunk["text"])
        sources = [f"{place}{chunk['tier']}, {chunk['applies_to']}: {video[1] if video else chunk['source_url']}{page}"]
        if text.startswith("Official position"):
            sources.insert(0, f"official: {official_url}")
        return {"answer": text, "sources": sources, "from": "search", "ranked": ranked}


def choose_answerer(simple=False):
    """The Gemini version when it is set up, otherwise the simple one."""
    if simple:
        return Answerer()
    from embed import STORE
    from llm import api_key
    missing = [name for name, ready in [("data/embeddings.npz (run embed.py)", STORE.exists()),
                                        ("a Gemini key in .env", bool(api_key()))] if not ready]
    if missing:
        print(f"Using the simple version, because this is missing: {', '.join(missing)}.")
        return Answerer()
    from rag import RagAnswerer
    return RagAnswerer()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--simple", action="store_true", help="answer without Gemini")
    parser.add_argument("--campus", choices=CAMPUSES)
    parser.add_argument("--why", action="store_true", help="show how the answer was chosen")
    options = parser.parse_args()
    from llm import LLMError
    try:
        result = choose_answerer(options.simple).ask(options.question, options.campus)
    except LLMError as error:
        sys.exit(str(error))
    print("\n" + result["answer"])
    for source in result["sources"]:
        print(f"  Source: {source}")
    if options.why:
        print(f"\nAnswered from: {result['from']}")
        for text in result.get("cited", []):
            print(f"  used {' '.join(text.split())[:300]}")
        for score, covered, chunk, *_ in result["ranked"][:3]:
            print(f"  score {score:.2f}, covers {covered:.0%} of the question: {chunk['heading']} [{chunk['id']}]")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
