"""Weather-Aware Courier Drone - GUI Pygame."""
import os
import threading
import pygame
from src.grid import Grid
from src.agent import Drone
from src.benchmark import run_all

BASE = os.path.dirname(os.path.abspath(__file__))
CELL, PANEL, FPS, STEP_MS = 32, 300, 60, 120
COLORS = {"clear": (232, 240, 248), "drizzle": (135, 185, 225), "storm": (105, 95, 145)}


def draw(screen, font, grid, drone, status):
    screen.fill((30, 34, 42))
    for r in range(grid.rows):
        for c in range(grid.cols):
            rect = (c * CELL, r * CELL, CELL - 1, CELL - 1)
            color = (190, 55, 55) if (r, c) in grid.blocked else COLORS[grid.terrain[r][c]]
            pygame.draw.rect(screen, color, rect)

    def center(p):
        return (p[1] * CELL + CELL // 2, p[0] * CELL + CELL // 2)

    for path, color, width in ((drone.trail, (40, 160, 80), 4), ([drone.pos] + drone.route, (245, 150, 20), 3)):
        if len(path) > 1:
            pygame.draw.lines(screen, color, False, [center(p) for p in path], width)
    pygame.draw.circle(screen, (40, 160, 80), center(grid.start), 7)
    for i, g in enumerate(grid.goals, 1):
        color = (130, 130, 130) if g not in drone.pending else (240, 200, 40)
        pygame.draw.circle(screen, color, center(g), 12)
        label = font.render(str(i), True, (0, 0, 0))
        screen.blit(label, label.get_rect(center=center(g)))
    pygame.draw.circle(screen, (20, 20, 20), center(drone.pos), 10)
    pygame.draw.circle(screen, (0, 220, 255), center(drone.pos), 6)

    preset = grid.cfg["presets"][drone.preset]["name"]
    lines = [
        "WEATHER-AWARE COURIER", "",
        f"Algoritma : {drone.algo.upper()}",
        f"Preset    : {drone.preset} ({preset})",
        f"Battery   : {drone.battery}",
        f"Weather   : {drone.weather}",
        f"Penalty   : {grid.penalty:.2f}",
        f"Drizzle   : {grid.costs['drizzle'] + 5 * grid.penalty / 10:.1f}",
        f"Storm     : {grid.costs['storm'] + 10 * grid.penalty / 10:.1f}", "",
        f"Langkah   : {drone.done_steps} + {len(drone.route)}",
        f"Biaya     : {drone.spent:.1f}",
        f"Total est.: {drone.spent + drone.plan_cost:.1f}",
        f"Expanded  : {drone.expanded}",
        f"Waktu     : {drone.time_ms:.2f} ms",
        f"Terkirim  : {len(grid.goals) - len(drone.pending)}/{len(grid.goals)}",
        f"Tak terjangkau: {len(drone.failed)}", "",
        "1 A*   2 Greedy   3 BFS", "A Aman   B Kritis",
        "Space Play/Pause", "Klik: no-fly zone", "R Benchmark", "Esc Keluar", "", status,
    ]
    for i, text in enumerate(lines):
        screen.blit(font.render(text, True, (235, 235, 235)), (grid.cols * CELL + 16, 14 + i * 24))


def main():
    os.chdir(BASE)
    grid = Grid.load()
    drone = Drone(grid)
    pygame.init()
    # Ukuran sel mengikuti config agar grid besar tetap muat di layar.
    global CELL
    CELL = max(16, min(32, 672 // max(grid.rows, grid.cols)))
    screen = pygame.display.set_mode((grid.cols * CELL + PANEL, max(grid.rows * CELL, 672)))
    pygame.display.set_caption("Weather-Aware Courier Drone")
    font, clock = pygame.font.SysFont("consolas,dejavusansmono", 17), pygame.time.Clock()
    playing, running, timer, worker = False, True, 0, None
    state = {"status": "Tekan Space"}

    def bench(snapshot):  # berjalan di thread agar UI tidak freeze
        try:
            run_all(snapshot)
            state["status"] = "Benchmark selesai"
        except Exception as exc:
            state["status"] = f"Gagal: {exc}"[:30]

    algo_keys = {pygame.K_1: "astar", pygame.K_2: "greedy", pygame.K_3: "bfs"}
    while running:
        dt = clock.tick(FPS)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    running = False
                elif e.key in algo_keys:
                    drone.set_algo(algo_keys[e.key])
                    playing = False
                elif e.key in (pygame.K_a, pygame.K_b):
                    drone.apply_preset("A" if e.key == pygame.K_a else "B")
                    playing = False
                elif e.key == pygame.K_SPACE:
                    if not drone.route:
                        drone.reset()
                    playing = not playing
                elif e.key == pygame.K_r and not (worker and worker.is_alive()):
                    state["status"] = "Benchmark berjalan..."
                    worker = threading.Thread(target=bench, args=(grid.copy(),), daemon=True)
                    worker.start()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                cell = (e.pos[1] // CELL, e.pos[0] // CELL)
                if grid.inside(cell) and e.pos[0] < grid.cols * CELL:
                    drone.toggle_cell(cell)
        if playing:
            timer += dt
            if timer >= STEP_MS:
                timer = 0
                playing = drone.step()
        draw(screen, font, grid, drone, state["status"])
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
