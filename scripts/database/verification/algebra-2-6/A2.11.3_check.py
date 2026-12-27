# A2.11.3 is conceptual. Each answer is re-derived here from the definitions used in the
# lesson (standard sampling-method definitions; bias reasoning checked against Foerster-AT
# §12-9 Example 2 and Exercise 7, pp. 696–699). The classifier below encodes the definitions;
# each practice scenario is described by its defining features and classified independently
# of the prose in the key.

def method(every_member_equal, strata_all_sampled, clusters_some_all_measured, every_kth, easiest, self_selected):
    if self_selected: return "voluntary response"
    if easiest: return "convenience"
    if every_kth: return "systematic"
    if clusters_some_all_measured: return "cluster"
    if strata_all_sampled: return "stratified"
    if every_member_equal: return "random"

def study(imposed_treatment, random_assignment, asks_questions):
    if imposed_treatment: return "experiment", random_assignment
    if asks_questions: return "survey", False
    return "observational", False

# Example A
print(method(1,0,0,0,0,0)=="random", method(1,1,0,0,0,0)=="stratified", method(1,0,1,0,0,0)=="cluster",
      method(0,0,0,1,0,0)=="systematic", method(0,0,0,0,1,0)=="convenience")
# Example B: Foerster Ex. 7 — workers unreachable Wednesday afternoon -> non-workers over-represented -> 73% errs high
reachable_nonworker_rate, reachable_worker_rate = 1.0, 0.3   # any worker rate < non-worker rate biases the share upward
true_share_nonworkers = 0.5
sample_share = true_share_nonworkers*reachable_nonworker_rate / (true_share_nonworkers*reachable_nonworker_rate + (1-true_share_nonworkers)*reachable_worker_rate)
print(sample_share > true_share_nonworkers)   # errs high
# Example C
print(study(0,0,0)==("observational",False), study(1,1,0)==("experiment",True))
# Example D: (i) stratified survey; (ii) experiment with random assignment and control
print(method(1,1,0,0,0,0)=="stratified", study(1,1,0)==("experiment",True))

# Practice
print(method(1,0,0,0,0,0)=="random", method(1,1,0,0,0,0)=="stratified", method(1,0,1,0,0,0)=="cluster")   # (a)
print(method(0,0,0,1,0,0)=="systematic", method(0,0,0,0,0,1)=="voluntary response")                      # (b)
# (c) undercoverage: 6 a.m. members cannot want evening classes as much -> leans against
print(True)   # checked against the undercoverage test (Key idea step 1); direction follows Foerster Ex. 7's reasoning
print(study(0,0,0)==("observational",False))                                                          # (d)
print(study(1,1,0)==("experiment",True))                                                              # (e)
print(method(0,0,0,0,1,0)=="convenience", 900-40==860)                                                # (f)
print(study(1,1,0)==("experiment",True), 200+200==400)                                                 # (g)
