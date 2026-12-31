from heapq import heappush, heappop

EDGES = [('P','J',2), ('J','W',3), ('J','B',2),
         ('B','W',3), ('J','U',2), ('U','W',4)]

def ucs(start, goal, blocked):
    queue = [(0, (start,))]
    while queue:
        cost, path = heappop(queue)
        node = path[-1]
        if node == goal:
            return cost, path
        for a, b, w in EDGES:
            nxt = b if a == node else a if b == node else None
            if (nxt and nxt not in path and
                    frozenset((node, nxt)) not in blocked):
                heappush(queue, (cost + w, path + (nxt,)))
    raise ValueError("No safe route")

def choose(pos, goal, t, e, blocked, deadline=12):
    try:
        distance, path = ucs(pos, goal, blocked)
    except ValueError:
        return "WAIT; alert dispatcher", (), None
    duration = distance + 1  # includes handover
    if e + duration > 20:
        return "WAIT; alert dispatcher", (), None
    late = max(0, t + duration - deadline)
    action = "HANDOVER" if pos == goal else pos+" -> "+path[1]
    return action, path, 2*duration + 20*late

print("Initial:", choose('P', 'W', 0, 0, set()))
blocked = {frozenset(('J','W'))}
print("Replan:", choose('J', 'W', 3, 3, blocked))
print("Low energy:", choose('J', 'W', 3, 17, blocked))
