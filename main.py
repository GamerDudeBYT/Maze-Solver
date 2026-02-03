import pygame
import random
import sys

from astar_solver import a_star
from bfs_solver import bfs
from dfs_solver import dfs

class MazeSolver:
    def __init__(self, cols=40, rows=30):
        self.COLS = cols
        self.ROWS = rows

        self.TRAIL_ALPHA = 180
        self.TRAIL_FADE_ALPHA = 100

        self.BACKGROUND = (18, 18, 18)
        self.WALL_COLOUR = (240, 240, 240)
        self.START_COLOUR = (50, 200, 50)
        self.END_COLOUR = (200, 50, 50)
        self.PATH_COLOUR = (255, 0, 0)
        self.TEXT_COLOUR = (220, 220, 220)
        self.PANEL_BG = (30, 30, 30)

        self.WALL_THICKNESS_RATIO = 0.12
        self.PADDING_RATIO = 0.05

        self.windowed_size = (1000, 800)
        self.fullscreen = False
        self.random_positions = True
        self.show_info_panel = True

        self.algorithms = {'A*': a_star, 'BFS': bfs, 'DFS': dfs}

        self.algorithm = 'A*'

        pygame.init()
        pygame.font.init()
        self.font = pygame.font.SysFont(None, 22)
        self.screen = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        pygame.display.set_caption("Maze Solver")
        self.clock = pygame.time.Clock()

        self.maze = self.generate_maze()
        self.start = (0, 0)
        self.end = (self.COLS - 1, self.ROWS - 1)

        self.visited_steps = {}
        self.current_step = 0
        self.came_from = {}
        self.frontier = None
        self.path = []
        self.solved = False
        self.solve_step = None

        self.trail_redraw_duration = 4000
        self.trail_redraw_start = None

        self.solved_hold_duration = 1000
        self.solved_hold_start = None

    def generate_maze(self):
        grid = {
            (x, y): [
                (nx, ny)
                for nx, ny in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]
                if 0 <= nx < self.COLS and 0 <= ny < self.ROWS
            ]
            for x in range(self.COLS)
            for y in range(self.ROWS)
        }
        visited = set()
        maze = {cell: [] for cell in grid}
        stack = [(0, 0)]
        visited.add((0, 0))

        while stack:
            current = stack[-1]
            unvisited = [n for n in grid[current] if n not in visited]

            if not unvisited:
                stack.pop()
            else:
                nxt = random.choice(unvisited)
                visited.add(nxt)
                maze[current].append(nxt)
                maze[nxt].append(current)
                stack.append(nxt)
        return maze

    def calculate_layout(self):
        screen_w, screen_h = self.screen.get_size()
        padding = int(min(screen_w, screen_h) * self.PADDING_RATIO)
        cell_size = min(
            (screen_w - padding * 2) // self.COLS,
            (screen_h - padding * 2) // self.ROWS
        )
        wall_thickness = max(1, int(cell_size * self.WALL_THICKNESS_RATIO))
        offset_x = (screen_w - self.COLS * cell_size) // 2
        offset_y = (screen_h - self.ROWS * cell_size) // 2
        return cell_size, wall_thickness, offset_x, offset_y

    def draw_maze(self, layout):
        cell_size, wall_thickness, ox, oy = layout
        self.screen.fill(self.BACKGROUND)

        max_step = max(self.visited_steps.values()) if self.visited_steps else 1
        max_step = max(1, max_step)

        redraw_ratio = 1
        if self.solved and self.trail_redraw_start is not None:
            elapsed = pygame.time.get_ticks() - self.trail_redraw_start
            redraw_ratio = min(1.0, max(0.0, elapsed / max(1, self.trail_redraw_duration)))

        step_threshold = int(redraw_ratio * max_step)
        step_threshold = max(1, step_threshold) if self.visited_steps else step_threshold

        path_len = len(self.path)
        path_index_threshold = int(redraw_ratio * path_len) if path_len else 0

        for x in range(self.COLS):
            for y in range(self.ROWS):
                cell = (x, y)
                px = ox + x * cell_size
                py = oy + y * cell_size

                if cell in self.visited_steps:
                    step_num = self.visited_steps[cell]
                    if not self.solved or self.trail_redraw_start is None or step_num <= step_threshold:
                        t = step_num / max_step
                        color = (
                            int(50 + 205 * t),
                            int(50 + 205 * t),
                            255
                        )
                        alpha = self.TRAIL_ALPHA if not self.solved else self.TRAIL_FADE_ALPHA
                        trail_surf = pygame.Surface((cell_size*0.5, cell_size*0.5), pygame.SRCALPHA)
                        trail_surf.fill((*color, alpha))
                        self.screen.blit(trail_surf, (px + cell_size*0.25, py + cell_size*0.25))

                if self.solved and cell in self.path:
                    if self.trail_redraw_start is None or redraw_ratio >= 1.0 or (cell in self.path[:path_index_threshold]):
                        pygame.draw.rect(
                            self.screen, self.PATH_COLOUR,
                            (px + cell_size*0.3, py + cell_size*0.3,
                             cell_size*0.4, cell_size*0.4)
                        )

                if cell == self.start:
                    pygame.draw.rect(
                        self.screen, self.START_COLOUR,
                        (px + cell_size*0.2, py + cell_size*0.2,
                         cell_size*0.6, cell_size*0.6)
                    )
                elif cell == self.end:
                    pygame.draw.rect(
                        self.screen, self.END_COLOUR,
                        (px + cell_size*0.2, py + cell_size*0.2,
                         cell_size*0.6, cell_size*0.6)
                    )

                if (x, y-1) not in self.maze[cell]:
                    pygame.draw.line(self.screen, self.WALL_COLOUR, (px, py), (px + cell_size, py), wall_thickness)
                if (x-1, y) not in self.maze[cell]:
                    pygame.draw.line(self.screen, self.WALL_COLOUR, (px, py), (px, py + cell_size), wall_thickness)
                if (x, y+1) not in self.maze[cell]:
                    pygame.draw.line(self.screen, self.WALL_COLOUR, (px, py + cell_size), (px + cell_size, py + cell_size), wall_thickness)
                if (x+1, y) not in self.maze[cell]:
                    pygame.draw.line(self.screen, self.WALL_COLOUR, (px + cell_size, py), (px + cell_size, py + cell_size), wall_thickness)

    def draw_info_panel(self, mouse_pos):
        if not self.show_info_panel:
            return
        hover = mouse_pos[0] < 300 and mouse_pos[1] < 200
        if not hover:
            return

        lines = [
            f"Maze size: {self.COLS} x {self.ROWS}",
            f"Random start/end: {'ON' if self.random_positions else 'OFF'}",
            f"Algorithm: {self.algorithm}",
            f"Start: {self.start}",
            f"End: {self.end}",
            "",
            " | ".join(f"{i+1}: {key}" for i, key in enumerate(self.algorithms)),
            "Controls:",
            "F - Fullscreen",
            "R - Regenerate maze",
            "T - Toggle random start/end",
            "I - Toggle info panel",
            "LMB - Set start",
            "RMB - Set end",
            "ESC - Quit"
        ]
        padding = 10
        line_height = self.font.get_height()
        panel_width = max(self.font.size(line)[0] for line in lines) + padding * 2
        panel_height = line_height * len(lines) + padding * 2

        panel_surface = pygame.Surface((panel_width, panel_height))
        panel_surface.set_alpha(220)
        panel_surface.fill(self.PANEL_BG)

        y = padding
        for line in lines:
            text_surf = self.font.render(line, True, self.TEXT_COLOUR)
            panel_surface.blit(text_surf, (padding, y))
            y += line_height

        self.screen.blit(panel_surface, (10, 10))

    def draw_splash_screen(self, duration=3000):
        start_ticks = pygame.time.get_ticks()

        lines = [
            f"Maze size: {self.COLS} x {self.ROWS}",
            f"Random start/end: {'ON' if self.random_positions else 'OFF'}",
            f"Algorithm: {self.algorithm}",
            f"Start: {self.start}",
            f"End: {self.end}",
            "",
            " | ".join(f"{i+1}: {key}" for i, key in enumerate(self.algorithms)),
            #"Press any key or click to continue..."
        ]

        while pygame.time.get_ticks() - start_ticks < duration:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    return

            layout = self.calculate_layout()
            self.draw_maze(layout)

            sw, sh = self.screen.get_size()
            padding = 20
            panel_w = min(sw - padding * 2, 900)
            panel_h = min(sh - padding * 2, 500)

            panel_surface = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
            panel_surface.fill((*self.PANEL_BG, 220))

            splash_font_size = max(20, int(min(sw, sh) * 0.04))
            splash_font = pygame.font.SysFont(None, splash_font_size)
            line_height = splash_font.get_height()

            total_text_height = line_height * len(lines)
            y = max(padding, (panel_h - total_text_height) // 2)

            for line in lines:
                text_surf = splash_font.render(line, True, self.TEXT_COLOUR)
                tx = (panel_w - text_surf.get_width()) // 2
                panel_surface.blit(text_surf, (tx, y))
                y += line_height

            self.screen.blit(panel_surface, ((sw - panel_w) // 2, (sh - panel_h) // 2))

            pygame.display.flip()
            self.clock.tick(60)

    def start_solver(self):
        self.visited_steps = {}
        self.current_step = 0
        self.path = []
        self.solved = False
        
        self.trail_redraw_start = None
        self.solved_hold_start = None

        func = self.algorithms.get(self.algorithm)
        if func is not None:
            self.solve_step = func(self.maze, self.start, self.end)
        else:
            self.solve_step = None

    def step_solver(self):
        if self.solve_step is None:
            self.start_solver()
        try:
            visited, path = next(self.solve_step) # type: ignore # this fixes an error in vscode
            self.visited_steps = visited
            if path:
                self.path = path
        except StopIteration:
            self.solved = True
            self.solve_step = None

            self.solved_hold_start = pygame.time.get_ticks()
            self.trail_redraw_start = None

    def screen_to_cell(self, mx, my, layout):
        cell_size, _, ox, oy = layout
        mx -= ox
        my -= oy
        if mx < 0 or my < 0:
            return None
        x = mx // cell_size
        y = my // cell_size
        if 0 <= x < self.COLS and 0 <= y < self.ROWS:
            return (x, y)
        return None

    def random_cell(self):
        return (random.randrange(self.COLS), random.randrange(self.ROWS))

    def run(self):
        wait_timer = 0
        while True:
            mouse_pos = pygame.mouse.get_pos()
            layout = self.calculate_layout()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    elif event.key == pygame.K_f:
                        self.fullscreen = not self.fullscreen
                        if self.fullscreen:
                            self.screen = pygame.display.set_mode((0,0), pygame.FULLSCREEN)
                        else:
                            self.screen = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
                    elif event.key == pygame.K_r:
                        self.maze = self.generate_maze()
                        if self.random_positions:
                            self.start = self.random_cell()
                            self.end = self.random_cell()
                        self.start_solver()
                    elif event.key == pygame.K_t:
                        self.random_positions = not self.random_positions
                        if self.random_positions:
                            self.start = self.random_cell()
                            self.end = self.random_cell()
                        self.start_solver()
                    elif event.key == pygame.K_i:
                        self.show_info_panel = not self.show_info_panel
                    elif event.key == pygame.K_1:
                        self.algorithm = 'A*'
                        self.start_solver()
                    elif event.key == pygame.K_2:
                        self.algorithm = "BFS"
                        self.start_solver()
                    elif event.key == pygame.K_3:
                        self.algorithm = "DFS"
                        self.start_solver()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    cell = self.screen_to_cell(*event.pos, layout) # type: ignore # this fixes an error in vscode
                    if cell:
                        if event.button == 1:
                            self.start = cell
                        elif event.button == 3:
                            self.end = cell
                        self.start_solver()

            if not self.solved:
                self.step_solver()

            else:
                now = pygame.time.get_ticks()
                if self.solved_hold_start is not None:
                    if now - self.solved_hold_start >= self.solved_hold_duration:
                        self.trail_redraw_start = now
                        self.solved_hold_start = None
                elif self.trail_redraw_start is not None:
                    if now - self.trail_redraw_start >= self.trail_redraw_duration:
                        self.solved_hold_start = now
                        self.trail_redraw_start = None

                wait_timer += self.clock.get_time()
                if wait_timer >= 5000:
                    keys = list(self.algorithms.keys())
                    self.algorithm = keys[(keys.index(self.algorithm) + 1) % len(keys)]
                    self.draw_splash_screen(duration=3000)
                    self.maze = self.generate_maze()
                    if self.random_positions:
                        self.start = self.random_cell()
                        self.end = self.random_cell()
                    self.start_solver()
                    wait_timer = 0
                    continue

            self.draw_maze(layout)
            self.draw_info_panel(mouse_pos)
            pygame.display.flip()
            self.clock.tick(60)

if __name__ == "__main__":
    visualizer = MazeSolver(40, 25)
    visualizer.start_solver()
    visualizer.run()