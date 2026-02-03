from collections import deque

def bfs(maze, start, end):
    

    frontier = deque([start])
    visited = {start: 1} 
    came_from = {start: None}
    step_count = 2 

    while frontier:
        current = frontier.popleft()

        path = []
        node = current
        while node is not None:
            path.append(node)
            node = came_from[node]
        path.reverse()

        yield visited, path

        if current == end:
            break

        for neighbour in maze[current]:
            if neighbour not in visited:
                frontier.append(neighbour)
                visited[neighbour] = step_count
                came_from[neighbour] = current
                step_count += 1
