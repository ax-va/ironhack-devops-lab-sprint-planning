import csv
from itertools import combinations

CAPACITY = 25
MIN_COMMITMENT = 20
MAX_STORY_SIZE = 8
MAX_SPIKES = 1

# Read backlog
with open("backlog.csv", newline="") as file:
    backlog = list(csv.DictReader(file))

# Convert numeric fields
for story in backlog:
    story["points"] = int(story["points"])
    story["value"] = int(story["value"])

# Identify mandatory stories
must_ids = {
    story["id"]
    for story in backlog
    if story["must"] == "yes"
}

# Exclude oversized stories
eligible = [
    story for story in backlog
    if story["points"] <= MAX_STORY_SIZE
]

best_value = 0
best_groups = []

# Generate all possible combinations
for size in range(1, len(eligible) + 1):
    for group in combinations(eligible, size):

        # Check capacity
        points = sum(s["points"] for s in group)

        if not MIN_COMMITMENT <= points <= CAPACITY:
            continue

        # Check mandatory stories
        ids = {s["id"] for s in group}

        if not must_ids.issubset(ids):
            continue

        # Check dependencies
        if any(
            s["depends_on"] and s["depends_on"] not in ids
            for s in group
        ):
            continue

        # Check number of spikes
        spikes = sum(s["type"] == "spike" for s in group)

        if spikes > MAX_SPIKES:
            continue

        # Calculate total business value
        value = sum(s["value"] for s in group)

        # Save the best combinations
        if value > best_value:
            best_value = value
            best_groups = [group]

        elif value == best_value:
            best_groups.append(group)

# Print results
for group in best_groups:
    
    group = sorted(
        group,
        key=lambda s: (
            s["must"] == "yes",
            s["value"] / s["points"]
        ),
        reverse=True
    )

    print("\nOptimal Sprint Backlog")
    print("-" * 70)

    for story in group:
        print(
            f'{story["id"]} | '
            f'{story["points"]:2} SP | '
            f'Value: {story["value"]:2} | '
            f'{story["title"]}'
        )

    points = sum(s["points"] for s in group)

    print("-" * 70)
    print(f"Total stories:       {len(group)}")
    print(f"Total points:        {points}")
    print(f"Total value:         {best_value}")
    print(f"Remaining capacity:  {CAPACITY - points}")
    print(f"Capacity usage:      {points / CAPACITY:.0%}")

print(f"\nOptimal combinations: {len(best_groups)}")