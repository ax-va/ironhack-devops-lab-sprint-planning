# Submission

Fork URL: <!-- paste the URL of your fork here -->

## Files to commit

- [ ] `sprint-plan.md`: your sprint plan, committed to the repo

## Questions

Answer in your own words. Where a question asks for output, paste it in a code block.

### Q1. What was your capacity in story points and how did you calculate it? Why not simply commit to the biggest number the stakeholder asked for?

**Your answer:**

- The sprint capacity was 25 story points.
- Average velocity: (31 + 28 + 34) / 3 = 31 SP
- Team availability: (7 + 10 + 10 + 6) / 40 = 0.825 (82.5%)
- Raw capacity: 31 × 0.825 = 25.575 SP
- Final capacity: floor(25.575) = 25 SP

The commitment should be based on historical delivery 
and actual team availability rather than stakeholder expectations. 
Committing to more story points does not increase the team's capacity 
and creates a higher risk of unfinished work and missed sprint goals.

### Q2. Which stories did you leave out, and how would you explain that to the stakeholder in two sentences each? Which one hurt most?

**Your answer:**

The stories excluded from Sprint 15 were 
S03, S04, S05, S06, S09, S12, S13, S16, S17, S18, S19, S20, S21, S22 and S24.

The main exclusions were:

- S12 - Dark mode: 
Dark mode provides only 2 business value points for 3 story points. 
We prioritised stories that deliver more value within the available capacity.

- S09 - Redis migration: 
This is a high-risk, 13-point story that is too large to include without slicing. 
We selected the Redis evaluation spike (S08) to reduce uncertainty before planning the migration.

- S05 - Analytics dashboard: 
The dashboard depends on S04, which is not included in this sprint. Completing both stories would consume 16 of our 25 available story points.

- S21 - Paid plan billing: 
Billing depends on API key authentication (S20), and both stories have high risk. 
Billing also requires slicing because its estimate exceeds the maximum allowed story size.

- S24 - Accessibility review: 
The sprint allows only one spike. 
We selected S08 because it provides higher business value for the same effort.

Which one hurt most?

Leaving out S09 hurt the most 
because the current in-memory storage causes links to disappear whenever the service restarts. 
However, completing the Redis evaluation first should help us plan a safer migration.

### Q3. Paste the output of `python3 verify.py`. It must end with **ALL CHECKS PASSED**. Also include the two short answers from Part 4.

**Your answer:**

```console
$ python3 verify.py
(capacity for this sprint: 25 points = average velocity 31 x availability 0.825)
== The plan is well formed ==
PASS  sprint-plan.md has a '## Sprint backlog' with lines like '- S01 (2 pts): ...'
PASS  every story id exists in backlog.csv
PASS  no story appears twice
== The numbers ==
PASS  total points (25) do not exceed the capacity (25)
PASS  total points are at least 80% of capacity (>= 20)
PASS  no unsplit story is larger than 8 points (13-point stories must be sliced)
PASS  whole stories use the estimate from backlog.csv
PASS  a slice is never bigger than its parent story
PASS  at most one spike
== Priorities and dependencies ==
PASS  all 'must' stories are in the sprint: S01
PASS  every story's dependency is in the sprint AND listed before it
PASS  business value delivered (56) is at least 60% of the best possible (57)
== The conversation with the team ==
PASS  a Sprint goal of 10-40 words (one outcome, not a list of ticket ids)
PASS  '## Left out' explains at least 3 stories, each with a reason of 5+ words
PASS  nothing is both in the sprint and left out
PASS  '## Definition of Done' has at least 3 bullets
PASS  '## Risks' names at least 2 risks

ALL CHECKS PASSED (17/17)
```

Q1: Why is billing not in the sprint? It is our revenue goal.

- Billing (S21) depends on API key authentication (S20), 
and both stories are high-risk, requiring a combined effort of 21 story points. 
- We should complete authentication first and split billing into smaller, 
independently releasable stories to reduce delivery risk.

Q2: Can't you just add the dark mode, it is only three points?

- Our sprint is already at its full capacity of 25 story points, 
so adding dark mode would increase the commitment to 28 points 
and exceed our capacity by 12%. 
- Dark mode delivers only 2 business value points for 3 story points, 
so replacing a selected three-point story with it would reduce the overall business value.
