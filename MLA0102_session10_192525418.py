# MLA0102 - Assignment 1, Task 5
# Abiyan Yousuf V (192525418)
# Hospital delivery robot simulation

from heapq import heappush, heappop
from itertools import permutations

EDGES = {
    ('P', 'J'): 2, ('J', 'W'): 3,
    ('J', 'B'): 2, ('B', 'W'): 3,
    ('J', 'U'): 2, ('U', 'W'): 4
}
BUDGET = 20

# Uniform-cost search: avoid blocked corridors.
def shortest(start, goal, blocked):
    queue = [(0, (start,))]
    while queue:
        cost, path = heappop(queue)
        current = path[-1]
        if current == goal:
            return cost, path

        for (a, b), weight in EDGES.items():
            nxt = b if a == current else a if b == current else None
            if (nxt and nxt not in path
                    and frozenset((current, nxt)) not in blocked):
                heappush(queue, (cost + weight, path + (nxt,)))
    raise ValueError("No safe route")

# Predict utility cost and energy for a delivery order.
def evaluate(position, jobs, time, blocked):
    elapsed = lateness = 0
    for destination, deadline in jobs:
        distance, _ = shortest(position, destination, blocked)
        elapsed += distance + 1   # includes verified handover
        lateness += max(0, time + elapsed - deadline)
        position = destination
    return 2 * elapsed + 20 * lateness, elapsed

def simulate(case):
    position = 'P'
    time = energy = 0
    jobs = [('W', 12)]
    assigned = {'W': 12}
    blocked = set()
    completed = {}
    event_fired = False
    unsafe = 0
    print("\n" + case.upper())

    def record(action, duration):
        nonlocal time, energy
        start = time
        time += duration
        energy += duration
        print(f"{start:2}-{time:2} min | {action} | {energy} Wh")

    while jobs:
        if position == 'J' and not event_fired:
            event_fired = True
            if case == 'obstacle':
                blocked.add(frozenset(('J', 'W')))
                record("Stop; verify J-W blockage", 1)
            elif case == 'urgent':
                jobs.append(('U', 6))
                assigned['U'] = 6
                record("Urgent ICU request", 0)

        # Select the lowest-cost feasible delivery order.
        candidates = []
        for order in permutations(jobs):
            try:
                cost, needed = evaluate(position, order, time, blocked)
            except ValueError:
                continue
            if energy + needed <= BUDGET:
                candidates.append((cost, order))
        if not candidates:
            print("No feasible plan; alert dispatcher.")
            break

        _, order = min(candidates)
        destination, _ = order[0]

        if position == destination:
            record(f"Verify handover at {destination}", 1)
            completed[destination] = time
            jobs.remove(order[0])
        else:
            _, path = shortest(position, destination, blocked)
            nxt = path[1]
            if frozenset((position, nxt)) in blocked:
                unsafe += 1
                break
            weight = EDGES.get((position, nxt), EDGES.get((nxt, position)))
            record(f"{position} -> {nxt}", weight)
            position = nxt

    late = sum(max(0, t - assigned[node])
               for node, t in completed.items())
    failed = len(assigned) - len(completed)
    on_time = sum(t <= assigned[node] for node, t in completed.items())
    score = time + energy + 20 * late + 50 * failed
    passed = (failed == 0 and late == 0 and unsafe == 0
              and energy <= BUDGET)

    print(f"Time: {time} min | Energy: {energy} Wh | Cost: {score}")
    print(f"On time: {on_time}/{len(assigned)} | "
          f"Verified: {len(completed)}/{len(assigned)} | "
          f"Late: {late} min | Unsafe commands: {unsafe}")
    print("Result:", "PASS" if passed else "FAIL")
    return time, energy, score, passed

if __name__ == '__main__':
    results = [simulate(case) for case in ('normal', 'obstacle', 'urgent')]
    assert results == [(6, 6, 12, True), (9, 9, 18, True),
                       (10, 10, 20, True)]
