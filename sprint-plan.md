# Sprint 15 plan

- Average velocity: (31 + 28 + 34) / 3 = 31 SP
- Availability: 33 / 40 = 0.825 (82.5%)
- Raw capacity: 31 * 0.825 = 25.575 SP
- Sprint capacity (rounded down): 25 SP
- Planned commitment: 25 SP (100% of capacity)
- Total business value: 56

## Sprint goal

Improve the reliability, security and performance of the short-link service 
while enabling customers to create custom aliases and preparing the service 
for future storage and monitoring improvements.

## Sprint backlog

- S01 (2 pts): mandatory P1 production bug affecting customers.
- S23 (1 pts): improves the user experience with minimal effort.
- S10 (2 pts): improves service readiness visibility for the SRE team.
- S14 (3 pts): addresses performance issues identified during load testing.
- S08 (3 pts): reduces uncertainty before the future Redis migration.
- S11 (3 pts): prepares the foundation for the monitoring pipeline.
- S15 (3 pts): simplifies local development and developer onboarding.
- S02 (5 pts): delivers a highly requested feature for paying customers.
- S07 (3 pts): addresses security concerns through the FastAPI upgrade.

## Left out

- S12: Dark mode has low business value compared to the selected stories.
- S09: The 13-point high-risk migration needs slicing after the Redis evaluation spike.
- S05: The analytics dashboard depends on S04, which is not included in this sprint.
- S21: Billing depends on API key authentication and requires slicing due to its size and high risk.
- S24: Only one spike is allowed, and the Redis evaluation provides higher business value.

## Definition of Done

- All code changes are peer-reviewed and approved.
- All relevant tests pass, including regression tests.
- All story acceptance criteria are met and verified.
- Relevant technical and user documentation is updated.
- Code changes are integrated and ready for release.
- Spike findings, conclusions and recommendations are documented.

## Risks

- The sprint uses 100% of the available capacity, leaving no buffer for unexpected work. 
Monitor progress daily and renegotiate scope with the Product Owner if necessary.
- Sam is available for only 6 out of 10 sprint days.
Coordinate DevOps tasks early and share knowledge across the team to reduce bottlenecks.
- The FastAPI upgrade (S07) may introduce compatibility issues or regressions. 
Run regression tests and prepare a rollback plan.
- The performance fix (S14) may require more investigation than estimated. 
Reproduce the issue early and validate improvements through load testing.