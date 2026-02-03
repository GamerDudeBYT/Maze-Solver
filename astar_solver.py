import heapq

def a_star(maze, start, goal):
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    cost_so_far = {start: 0}
    visited_steps = {}
    step_counter = 0

    def heuristic(node, goal):
        return abs(node[0] - goal[0]) + abs(node[1] - goal[1])

    while open_set:
        _, current = heapq.heappop(open_set)
        step_counter += 1
        visited_steps[current] = step_counter
        yield visited_steps, []

        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
                yield visited_steps, path[::-1]
            path.reverse()
            yield visited_steps, path
            return

        for neighbor in maze[current]:
            new_cost = cost_so_far[current] + 1
            if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                cost_so_far[neighbor] = new_cost
                priority = new_cost + heuristic(neighbor, goal)
                heapq.heappush(open_set, (priority, neighbor))
                came_from[neighbor] = current
