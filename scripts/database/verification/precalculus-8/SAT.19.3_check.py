# Verification for SAT.19.3 — conceptual items, checked by encoding the scope-of-inference rule.
# Rule (checked against the lesson's Key idea; Holt-A1 §4-8 p. 288 "often correlation without causation";
# Stewart-PC p. 144 "correlation and causation are not the same thing"):
#   random assignment -> causal claim allowed; otherwise association only
#   random sample from population P -> scope = P; otherwise scope = subjects studied only
# A choice is correct iff its claim type == allowed type and its scope == allowed scope
# (too strong: causal without RA, or scope wider than P; too weak: "no conclusion"/"only subjects"
#  when the design allows more, or "association only / not the cause" when RA was used).
def allowed(random_sample, random_assign, population):
    return ("cause" if random_assign else "association", population if random_sample else "subjects")

def judge(design, choices):
    ok = [k for k, c in choices.items() if c == allowed(*design)]
    return ok

out = []
# Example A: random sample of city adults, random assignment
out.append(("Ex A", judge((True, True, "city adults"), {
    "A": ("cause", "all adults"), "B": ("cause", "city adults"),
    "C": ("association", "city adults"), "D": ("none", None)}) == ["B"]))
# Example B: volunteers, random assignment
out.append(("Ex B", judge((False, True, "runners"), {
    "A": ("cause", "all runners"), "B": ("cause", "subjects"),
    "C": ("association", "subjects"), "D": ("alternative explanation", "club")}) == ["B"]))
# Example C: random sample of state students, observational
out.append(("Ex C", allowed(True, False, "state HS students") == ("association", "state HS students")))
# Example D: random sample of library members, survey
out.append(("Ex D", judge((True, False, "library members"), {
    "A": ("association", "town residents"), "B": ("association", "library members"),
    "C": ("cause", "library members"), "D": ("association", "subjects")}) == ["B"]))
# (a) dentist: no sampling, no assignment
out.append(("a", allowed(False, False, "patients") == ("association", "subjects")))
# (b) random sample of app users, random assignment
out.append(("b", judge((True, True, "app users"), {
    "A": ("cause", "all smartphone users"), "B": ("cause", "app users"),
    "C": ("association", "subjects"), "D": ("cause", "subjects")}) == ["B"]))
# (c) random sample of adults, observational
out.append(("c", judge((True, False, "country adults"), {
    "A": ("cause", "country adults"), "B": ("association", "country adults"),
    "C": ("cause", "country adults"), "D": ("association", "subjects")}) == ["B"]))
# (d) volunteers, random assignment -> cause, subjects only; "all college students" not supported
out.append(("d", allowed(False, True, "college students") == ("cause", "subjects")))
# (e) observational -> association only; confounder must plausibly drive both (hot weather -> sales and swimmers)
out.append(("e", allowed(True, False, "summer days")[0] == "association"))
# (f) random sample of Ridgeview students, survey
out.append(("f", judge((True, False, "Ridgeview students"), {
    "A": ("association", "state students"), "B": ("association", "Ridgeview students"),
    "C": ("cause", "Ridgeview students"), "D": ("none", None)}) == ["B"]))
out.append(("f fraction", 250 / 3000 < 0.10))   # D's premise is true but irrelevant
# (g) all 200 plants, random assignment -> cause for the farm's plants
out.append(("g", allowed(True, True, "farm plants") == ("cause", "farm plants") and 100 + 100 == 200))
# (h) volunteers + observational -> association, subjects only: two problems
out.append(("h", allowed(False, False, "people") == ("association", "subjects")))
for n, ok in out: print(n, ok)
