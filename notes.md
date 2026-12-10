### Part 0

```console
$ cat team.csv
person,role,days_available,days_in_sprint
Maya,backend,7,10
Priya,backend,10,10
Tomas,fullstack,10,10
Sam,devops,6,10
```

```console
$ cat velocity.csv
sprint,committed,completed
Sprint 12,34,31
Sprint 13,32,28
Sprint 14,36,34
```

```console
$ cat backlog.csv
id,title,type,value,points,depends_on,risk,must,notes
S01,Fix: short links return 500 for URLs with a trailing space,bug,10,2,,low,yes,P1 in production since Friday. Customers are complaining
S02,Custom aliases for short links,feature,9,5,,low,no,Top request from paying customers
S03,Rate limiting per API key,feature,7,5,,med,no,Needed before the public launch
S04,Click analytics: store every redirect,feature,8,8,,med,no,Foundation for the analytics dashboard
S05,Click analytics dashboard,feature,8,8,S04,med,no,Marketing wants it for the launch
S06,Click analytics CSV export,feature,5,3,S04,low,no,Nice for enterprise customers
S07,Upgrade FastAPI to the latest minor,tech-debt,4,3,,med,no,Security patch released last week
S08,Spike: evaluate Redis for the link store,spike,6,3,,low,no,Answer needed before the storage rewrite
S09,Move link store from memory to Redis,feature,9,13,S08,high,no,Without it links vanish on every restart
S10,Add /healthz readiness details,feature,5,2,,low,no,Requested by the SRE team
S11,Structured JSON logging,tech-debt,6,3,,low,no,Needed to build the monitoring pipeline
S12,Dark mode for the web UI,feature,2,3,,low,no,Nice to have
S13,QR code for each short link,feature,5,5,,low,no,Marketing request
S14,Fix: stats endpoint is slow with more than 10k links,bug,7,3,,med,no,Seen in staging load tests
S15,Dockerfile and docker-compose for local dev,tech-debt,6,3,,low,no,Onboarding takes two days today
S16,CI pipeline with lint and tests,tech-debt,8,5,,low,no,Nothing runs on pull requests
S17,Deploy to production from CI,feature,8,5,S16,med,no,Depends on the pipeline
S18,Link expiry date,feature,6,5,S02,low,no,Builds on custom aliases
S19,Bulk import of links from CSV,feature,4,5,,low,no,One customer asked
S20,Authentication with API keys,feature,9,8,,high,no,Prerequisite for the paid plan
S21,Paid plan billing,feature,10,13,S20,high,no,Revenue goal for next quarter
S22,Update the README and onboarding docs,tech-debt,3,2,,low,no,Easy win
S23,Fix: 404 page is blank,bug,3,1,,low,no,Cosmetic
S24,Accessibility review of the web UI,spike,4,3,,low,no,Legal asked
```

- `$1` - ID
- `$2` - Title
- `$3` - Type
- `$4` - Business Value
- `$5` - Story Points
- `$6` - Blocker ID
- `$7` - Risk
- `$8` - Mandatority
- `$9` - Notes

### Part 1: Recon - Read the room

#### Q1

- Which stories are bugs? 
- Which story is the must?
- Why is it the first thing you plan?

```console
$ grep ',bug,' backlog.csv
S01,Fix: short links return 500 for URLs with a trailing space,bug,10,2,,low,yes,P1 in production since Friday. Customers are complaining
S14,Fix: stats endpoint is slow with more than 10k links,bug,7,3,,med,no,Seen in staging load tests
S23,Fix: 404 page is blank,bug,3,1,,low,no,Cosmetic
```

```console
$ grep ',yes,' backlog.csv
S01,Fix: short links return 500 for URLs with a trailing space,bug,10,2,,low,yes,P1 in production since Friday. Customers are complaining
```

- The bugs are S01, S14, and S23. 
- S01 is the mandatory story because it is a P1 production bug affecting real customers. 
- It should be planned first because it has the highest business value, 
requires only 2 story points, has low risk, and has no dependencies.

#### Q2: Dependency Chains

- Draw the dependency chains. Which story blocks which? (Look at depends_on.) 
- Which chain is the longest?

```console
$ awk -F, 'NR > 1 && $6 != "" {print $6 " -> " $1}' backlog.csv
S04 -> S05
S04 -> S06
S08 -> S09
S16 -> S17
S02 -> S18
S20 -> S21
```

```console
$ awk -F, '
NR > 1 {
    points[$1] = $5
    if ($6 != "")
        deps[$1] = $6
}
END {
    for (id in deps)
        print deps[id], "->", id, points[deps[id]] + points[id]
}' backlog.csv | sort -k4,4nr
S20 -> S21 21
S04 -> S05 16
S08 -> S09 16
S04 -> S06 11
S02 -> S18 10
S16 -> S17 10
```

- All chains have the same dependency depth of two stories. 
- However, S20 → S21 is the largest chain by estimated effort, with 21 story points. 
- S04 blocks the most stories directly, as both S05 and S06 depend on it.

#### Q3: High-risk stories

- Which stories are high risk? 
- What does risk change about when you want to do them?

```console
$ awk -F, '$7 == "high"' backlog.csv
S09,Move link store from memory to Redis,feature,9,13,S08,high,no,Without it links vanish on every restart
S20,Authentication with API keys,feature,9,8,,high,no,Prerequisite for the paid plan
S21,Paid plan billing,feature,10,13,S20,high,no,Revenue goal for next quarter
```

- High-risk stories should be started early if they are included in the sprint, 
so the team has enough time to discover and resolve unexpected problems. 
- Spikes, smaller stories, and completing prerequisites can help reduce risk. 
- If the risk is too high or the dependencies are not ready, the story should be deferred.

#### Q4: 13-point estimates

- Which stories have a 13-point estimate? 
- What does a 13 tell you about how well the team understands it?

```console
$ awk -F, '$5 == 13' backlog.csv
S09,Move link store from memory to Redis,feature,9,13,S08,high,no,Without it links vanish on every restart
S21,Paid plan billing,feature,10,13,S20,high,no,Revenue goal for next quarter
```

- Such a large estimate suggests significant effort, complexity, or uncertainty. 
- The team should refine these stories, clarify the requirements, and split them 
into smaller, independently deliverable vertical slices before including them in the sprint.

#### Q5: Backlog size vs. Stakeholder expectations

- The backlog's total is more than 100 points. What does that mean for the stakeholder's "everything"?
- If the team commits to the number the stakeholder asked for (60 points), how many points do you think it will complete? 
Base your guess on `velocity.csv`: compare committed with completed.

```console
$ awk -F, '
NR > 1 {
    sum += $5
    count++
}
END {
    print "Total stories:", count
    print "Total story points:", sum
}' backlog.csv
Total stories: 24
Total story points: 116
```

- The product backlog contains 24 stories with a total of 126 story points. 
- With an average historical velocity of 31 story points per sprint, 
delivering everything in a single sprint is unrealistic. 
- The Product Owner and the team must prioritize the most valuable stories 
and defer the remaining work to future sprints.

- Based on the team's historical average velocity of 31 story points, 
committing to 60 story points would not automatically increase its productivity. 
- Assuming similar working conditions, the team would likely complete around 31 story points, 
leaving approximately 29 unfinished. 
- Given the reduced team availability in the upcoming sprint, the actual number could be even lower.

### Part 2: Capacity - How much can we honestly take?

```console
$ awk -F, '
FNR == 1 {next}

FILENAME == "velocity.csv" {
    completed += $3
    sprints++
}

FILENAME == "team.csv" {
    available += $3
    total += $4
}

END {
    velocity = completed / sprints
    availability = available / total
    capacity = int(velocity * availability)

    printf "Average velocity: %.2f SP\n", velocity
    printf "Availability: %d/%d = %.2f%%\n", available, total, available / total * 100
    printf "Raw capacity: %.3f SP\n", velocity * availability
    printf "Sprint capacity: %d SP\n", capacity
}' velocity.csv team.csv
Average velocity: 31.00 SP
Availability: 33/40 = 82.50%
Raw capacity: 25.575 SP
Sprint capacity: 25 SP
```

- Why use the completed points of past sprints and not the committed ones?
- What does an estimate of 8 points mean: hours, days, or something else?
- Why do many teams avoid converting points into hours?

- The average historical velocity is (31 + 28 + 34) / 3 = 31 story points. 
- The team's availability is 33 out of 40 person-days, or 82.5%. 
- Therefore, the sprint capacity is 31 × 0.825 = 25.575, rounded down to 25 story points. 
- The acceptable sprint commitment is between 20 and 25 story points. 
- Committing to the stakeholder's requested 60 points would be unrealistic 
because increasing the commitment does not increase the team's actual delivery capacity.

### Part 3: Build the sprint

Value-to-Effort Ratio = Business Value / Story Points 

```console
$ awk -F, '
NR > 1 {
    printf "%s|%d|%d|%.2f|%s|%s|%s\n",
        $1, $4, $5, $4 / $5, $7,
        ($6 == "" ? "-" : $6), $2
}' backlog.csv | sort -t '|' -k4,4nr | column -s '|' -t
S01  10  2   5.00  low   -    Fix: short links return 500 for URLs with a trailing space
S23  3   1   3.00  low   -    Fix: 404 page is blank
S10  5   2   2.50  low   -    Add /healthz readiness details
S14  7   3   2.33  med   -    Fix: stats endpoint is slow with more than 10k links
S08  6   3   2.00  low   -    Spike: evaluate Redis for the link store
S11  6   3   2.00  low   -    Structured JSON logging
S15  6   3   2.00  low   -    Dockerfile and docker-compose for local dev
S02  9   5   1.80  low   -    Custom aliases for short links
S06  5   3   1.67  low   S04  Click analytics CSV export
S16  8   5   1.60  low   -    CI pipeline with lint and tests
S17  8   5   1.60  med   S16  Deploy to production from CI
S22  3   2   1.50  low   -    Update the README and onboarding docs
S03  7   5   1.40  med   -    Rate limiting per API key
S07  4   3   1.33  med   -    Upgrade FastAPI to the latest minor
S24  4   3   1.33  low   -    Accessibility review of the web UI
S18  6   5   1.20  low   S02  Link expiry date
S20  9   8   1.12  high  -    Authentication with API keys
S04  8   8   1.00  med   -    Click analytics: store every redirect
S05  8   8   1.00  med   S04  Click analytics dashboard
S13  5   5   1.00  low   -    QR code for each short link
S19  4   5   0.80  low   -    Bulk import of links from CSV
S21  10  13  0.77  high  S20  Paid plan billing
S09  9   13  0.69  high  S08  Move link store from memory to Redis
S12  2   3   0.67  low   -    Dark mode for the web UI
```

Greedy Algorithm: 22/25 SP

```
Story  Points  Value  Total Points	Total Value
S01	2	10	2	10
S23	1	3	3	13
S10	2	5	5	18
S14	3	7	8	25
S08	3	6	11	31
S11	3	6	14	37
S15	3	6	17	43
S02	5	9	22	52
```

- Skip S06, because it depends on S16
- Skip S16
- Skip S17
- Candidate S22 -> 24/25 SP
- Another candidate S07 -> 25/25 SP

Brute Force with Python: Maximaze the Total Business Value

```console
$ python3 - <<'PY'
from itertools import combinations

stories = ["S01", "S02", "S03"]

for size in range(1, len(stories) + 1):
    for group in combinations(stories, size):
        print(group)
PY
('S01',)
('S02',)
('S03',)
('S01', 'S02')
('S01', 'S03')
('S02', 'S03')
('S01', 'S02', 'S03')
```

See `sprint_optimizer.py`.

Run it

```console
$ python3 sprint_optimizer.py

Optimal Sprint Backlog
----------------------------------------------------------------------
S01 |  2 SP | Value: 10 | Fix: short links return 500 for URLs with a trailing space
S02 |  5 SP | Value:  9 | Custom aliases for short links
S07 |  3 SP | Value:  4 | Upgrade FastAPI to the latest minor
S08 |  3 SP | Value:  6 | Spike: evaluate Redis for the link store
S10 |  2 SP | Value:  5 | Add /healthz readiness details
S11 |  3 SP | Value:  6 | Structured JSON logging
S14 |  3 SP | Value:  7 | Fix: stats endpoint is slow with more than 10k links
S15 |  3 SP | Value:  6 | Dockerfile and docker-compose for local dev
S23 |  1 SP | Value:  3 | Fix: 404 page is blank
----------------------------------------------------------------------
Total stories:       9
Total points:        25
Total value:         56
Remaining capacity:  0
Capacity usage:      100%

Optimal combinations: 1
```

Brute-Force with Value-to-Effort Ordering

```console
$ python3 sprint_optimizer_v2.py

Optimal Sprint Backlog
----------------------------------------------------------------------
S01 |  2 SP | Value: 10 | Fix: short links return 500 for URLs with a trailing space
S23 |  1 SP | Value:  3 | Fix: 404 page is blank
S10 |  2 SP | Value:  5 | Add /healthz readiness details
S14 |  3 SP | Value:  7 | Fix: stats endpoint is slow with more than 10k links
S08 |  3 SP | Value:  6 | Spike: evaluate Redis for the link store
S11 |  3 SP | Value:  6 | Structured JSON logging
S15 |  3 SP | Value:  6 | Dockerfile and docker-compose for local dev
S02 |  5 SP | Value:  9 | Custom aliases for short links
S07 |  3 SP | Value:  4 | Upgrade FastAPI to the latest minor
----------------------------------------------------------------------
Total stories:       9
Total points:        25
Total value:         56
Remaining capacity:  0
Capacity usage:      100%

Optimal combinations: 1
```

### Verify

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

### Break it: Negative Testing

```console
$ cp sprint-plan.md /tmp/sprint-plan.md.backup
$ diff sprint-plan.md /tmp/sprint-plan.md.backup
```

#### Invalid Dependency Order

```
- S01 (2 pts): mandatory P1 production bug affecting customers.
- S23 (1 pts): improves the user experience with minimal effort.
- S14 (3 pts): addresses performance issues identified during load testing.
- S08 (3 pts): reduces uncertainty before the future Redis migration.
- S05 (8 pts): ...
- S04 (8 pts): ...
```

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
FAIL  every story's dependency is in the sprint AND listed before it: S05 needs S04 listed before it
PASS  business value delivered (42) is at least 60% of the best possible (57)
== The conversation with the team ==
PASS  a Sprint goal of 10-40 words (one outcome, not a list of ticket ids)
PASS  '## Left out' explains at least 3 stories, each with a reason of 5+ words
FAIL  nothing is both in the sprint and left out
PASS  '## Definition of Done' has at least 3 bullets
PASS  '## Risks' names at least 2 risks

2 check(s) failed, 15 passed
```

### Exceed Capacity by One Point

```
- S01 (2 pts): mandatory P1 production bug affecting customers.
- S22 (2 pts): ...
- S10 (2 pts): improves service readiness visibility for the SRE team.
- S14 (3 pts): addresses performance issues identified during load testing.
- S08 (3 pts): reduces uncertainty before the future Redis migration.
- S11 (3 pts): prepares the foundation for the monitoring pipeline.
- S15 (3 pts): simplifies local development and developer onboarding.
- S02 (5 pts): delivers a highly requested feature for paying customers.
- S07 (3 pts): addresses security concerns through the FastAPI upgrade.
```

```console
$ python3 verify.py
(capacity for this sprint: 25 points = average velocity 31 x availability 0.825)
== The plan is well formed ==
PASS  sprint-plan.md has a '## Sprint backlog' with lines like '- S01 (2 pts): ...'
PASS  every story id exists in backlog.csv
PASS  no story appears twice
== The numbers ==
FAIL  total points (26) do not exceed the capacity (25)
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

1 check(s) failed, 16 passed
```

#### Missing Mandatory Story

```
- S23 (1 pts): improves the user experience with minimal effort.
- S10 (2 pts): improves service readiness visibility for the SRE team.
- S14 (3 pts): addresses performance issues identified during load testing.
- S08 (3 pts): reduces uncertainty before the future Redis migration.
- S11 (3 pts): prepares the foundation for the monitoring pipeline.
- S15 (3 pts): simplifies local development and developer onboarding.
- S02 (5 pts): delivers a highly requested feature for paying customers.
- S07 (3 pts): addresses security concerns through the FastAPI upgrade.
```

```console
$ python3 verify.py
(capacity for this sprint: 25 points = average velocity 31 x availability 0.825)
== The plan is well formed ==
PASS  sprint-plan.md has a '## Sprint backlog' with lines like '- S01 (2 pts): ...'
PASS  every story id exists in backlog.csv
PASS  no story appears twice
== The numbers ==
PASS  total points (23) do not exceed the capacity (25)
PASS  total points are at least 80% of capacity (>= 20)
PASS  no unsplit story is larger than 8 points (13-point stories must be sliced)
PASS  whole stories use the estimate from backlog.csv
PASS  a slice is never bigger than its parent story
PASS  at most one spike
== Priorities and dependencies ==
FAIL  all 'must' stories are in the sprint: S01
PASS  every story's dependency is in the sprint AND listed before it
PASS  business value delivered (46) is at least 60% of the best possible (57)
== The conversation with the team ==
PASS  a Sprint goal of 10-40 words (one outcome, not a list of ticket ids)
PASS  '## Left out' explains at least 3 stories, each with a reason of 5+ words
PASS  nothing is both in the sprint and left out
PASS  '## Definition of Done' has at least 3 bullets
PASS  '## Risks' names at least 2 risks

1 check(s) failed, 16 passed
```

### Part 4: Defend it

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

### Part 5: Prove it & Submission