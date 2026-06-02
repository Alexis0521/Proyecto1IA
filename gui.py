import time
import pygame
import pygame_gui
import sys
import os

from world import World
from algorithms import bfs, ucs, dfs, greedy, astar

# ── Dimensiones y colores ────────────────────────────────────────────────────

CELL_SIZE   = 56        # Tamaño de cada celda en píxeles
GRID_OFFSET = (20, 80)  # (x, y) donde empieza la cuadrícula
PANEL_WIDTH = 260       # Ancho del panel lateral derecho
FPS         = 60
ANIM_DELAY  = 0.25      # Segundos entre cada paso de la animación

COLORS = {
    "bg":         (18,  18,  28),
    "cell_free":  (230, 230, 230),
    "cell_wall":  (40,  40,  55),
    "cell_high":  (220,  70,  70),   # flujo alto
    "cell_dest":  (80,  200, 120),   # destino
    "cell_start": (80,  150, 220),   # inicio (sin vehículo)
    "vehicle":    (255, 200,  50),
    "passenger":  (255, 140,  50),
    "grid_line":  (100, 100, 120),
    "panel_bg":   (25,  25,  40),
    "text":       (240, 240, 240),
    "text_dim":   (140, 140, 160),
    "highlight":  (255, 220,  80),
    "path":       (120, 210, 255, 120),
}

ALGORITHM_MAP = {
    "Amplitud (BFS)":              bfs,
    "Costo Uniforme (UCS)":        ucs,
    "Profundidad (DFS)":           dfs,
    "Avara (Greedy)":              greedy,
    "A*":                          astar,
}

SHOWS_COST = {"Costo Uniforme (UCS)", "A*"}


class App:
    def __init__(self):
        pygame.init()
        self.world = None
        self.result = None
        self.vehicle_pos = None         # posición actual del vehículo en la animación
        self.path_cells = []            # celdas del camino ya recorrido
        self.animating = False
        self.anim_step = 0
        self.anim_timer = 0.0
        self.picked_during_anim = set() # pasajeros recogidos durante la animación
        self.selected_algo = list(ALGORITHM_MAP.keys())[0]

        # Tamaño de ventana inicial (se ajusta al cargar un mundo)
        self.grid_px_w = CELL_SIZE * 10
        self.grid_px_h = CELL_SIZE * 10
        self._update_window_size()

    # ── Setup de ventana ─────────────────────────────────────────────────────

    def _update_window_size(self):
        self.win_w = GRID_OFFSET[0] * 2 + self.grid_px_w + PANEL_WIDTH
        self.win_h = GRID_OFFSET[1] + self.grid_px_h + 40
        self.screen = pygame.display.set_mode((self.win_w, self.win_h))
        pygame.display.set_caption("Robotaxi Zoox – IA Univalle")
        self.manager = pygame_gui.UIManager((self.win_w, self.win_h))
        self._build_ui()

    def _build_ui(self):
        """Crea los widgets del panel lateral."""
        self.manager.clear_and_reset()
        px = self.win_w - PANEL_WIDTH + 10
        py = GRID_OFFSET[1]
        w  = PANEL_WIDTH - 20

        # Botón cargar mundo
        self.btn_load = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(px, py, w, 40),
            text="Cargar mundo (.txt)",
            manager=self.manager,
        )
        py += 55

        # Selector de algoritmo
        pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(px, py, w, 25),
            text="Algoritmo:",
            manager=self.manager,
        )
        py += 28

        self.ddl_algo = pygame_gui.elements.UIDropDownMenu(
            options_list=list(ALGORITHM_MAP.keys()),
            starting_option=self.selected_algo,
            relative_rect=pygame.Rect(px, py, w, 35),
            manager=self.manager,
        )
        py += 50

        # Botón ejecutar
        self.btn_run = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(px, py, w, 40),
            text="Ejecutar búsqueda",
            manager=self.manager,
        )
        py += 55

        # Botón resetear
        self.btn_reset = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(px, py, w, 36),
            text="Resetear",
            manager=self.manager,
        )
        self._report_y_start = py + 55   # Posición donde empieza el reporte

    # ── Bucle principal ───────────────────────────────────────────────────────

    def run(self):
        clock = pygame.time.Clock()
        font  = pygame.font.SysFont("consolas", 15)

        while True:
            dt = clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                self.manager.process_events(event)

                if event.type == pygame_gui.UI_BUTTON_PRESSED:
                    if event.ui_element == self.btn_load:
                        self._load_world()
                    elif event.ui_element == self.btn_run:
                        self._run_algorithm()
                    elif event.ui_element == self.btn_reset:
                        self._reset()

                if event.type == pygame_gui.UI_DROP_DOWN_MENU_CHANGED:
                    if event.ui_element == self.ddl_algo:
                        self.selected_algo = event.text

            # Avanzar animación
            if self.animating and self.result and self.result["path"]:
                self.anim_timer += dt
                if self.anim_timer >= ANIM_DELAY:
                    self.anim_timer = 0.0
                    self._advance_animation()

            self.manager.update(dt)

            # Dibujar
            self.screen.fill(COLORS["bg"])
            if self.world:
                self._draw_grid(font)
            self._draw_panel(font)
            self.manager.draw_ui(self.screen)
            pygame.display.flip()

    # ── Carga y ejecución ─────────────────────────────────────────────────────

    def _load_world(self):
        "Abre un diálogo de archivo y carga el mundo seleccionado."
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        filepath = filedialog.askopenfilename(
            title="Seleccionar archivo de mundo",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos", "*.*")],
        )
        root.destroy()

        if not filepath:
            return

        try:
            w = World()
            w.load_from_file(filepath)
            self.world = w
            self.grid_px_w = CELL_SIZE * w.cols
            self.grid_px_h = CELL_SIZE * w.rows
            self._reset()
            self._update_window_size()
        except Exception as e:
            print(f"[ERROR] No se pudo cargar el mundo: {e}")

    def _run_algorithm(self):
        "Ejecuta el algoritmo seleccionado y prepara la animación."
        if not self.world:
            print("[INFO] Carga un mundo primero.")
            return

        self._reset_animation()
        algo_fn = ALGORITHM_MAP[self.selected_algo]

        t0 = time.perf_counter()
        self.result = algo_fn(self.world, self.world.passengers)
        elapsed = time.perf_counter() - t0
        self.result["time"] = elapsed

        if self.result["path"]:
            self.animating = True
            self.anim_step = 0
            self.vehicle_pos = self.world.start
            self.picked_during_anim = set(
                p for p in self.world.passengers if p == self.world.start
            )
            self.path_cells = [self.world.start]
        else:
            print("[INFO] No se encontró solución.")

    def _reset(self):
        self.result = None
        self._reset_animation()

    def _reset_animation(self):
        self.animating = False
        self.anim_step = 0
        self.anim_timer = 0.0
        self.vehicle_pos = self.world.start if self.world else None
        self.path_cells = []
        self.picked_during_anim = set()

    # ── Animación ─────────────────────────────────────────────────────────────

    def _advance_animation(self):
        "Mueve el vehículo un paso en la ruta encontrada."
        path = self.result["path"]
        if self.anim_step >= len(path):
            self.animating = False
            return

        action = path[self.anim_step]
        dr, dc = {"arriba": (-1,0), "abajo": (1,0), "izquierda": (0,-1), "derecha": (0,1)}[action]
        r, c = self.vehicle_pos
        nr, nc = r + dr, c + dc
        self.vehicle_pos = (nr, nc)
        self.path_cells.append((nr, nc))

        # Recoger pasajero si hay uno
        if (nr, nc) in self.world.passengers:
            self.picked_during_anim.add((nr, nc))

        self.anim_step += 1

    # ── Dibujado ──────────────────────────────────────────────────────────────

    def _draw_grid(self, font):
        ox, oy = GRID_OFFSET
        w = self.world

        for r in range(w.rows):
            for c in range(w.cols):
                x = ox + c * CELL_SIZE
                y = oy + r * CELL_SIZE
                val = w.grid[r][c]

                # Color de fondo de la celda
                if val == 1:
                    color = COLORS["cell_wall"]
                elif val == 3:
                    color = COLORS["cell_high"]
                elif val == 5:
                    color = COLORS["cell_dest"]
                else:
                    color = COLORS["cell_free"]

                pygame.draw.rect(self.screen, color, (x+1, y+1, CELL_SIZE-2, CELL_SIZE-2))

                # Resaltar camino recorrido
                if (r, c) in self.path_cells and (r, c) != self.vehicle_pos:
                    surf = pygame.Surface((CELL_SIZE-2, CELL_SIZE-2), pygame.SRCALPHA)
                    surf.fill((120, 210, 255, 80))
                    self.screen.blit(surf, (x+1, y+1))

                # Pasajeros (que aún no han sido recogidos en la animación)
                if val == 4 and (r, c) not in self.picked_during_anim:
                    self._draw_icon(self.screen, "P", x + CELL_SIZE//2, y + CELL_SIZE//2, COLORS["passenger"])

                # Destino
                if val == 5:
                    self._draw_icon(self.screen, "D", x + CELL_SIZE//2, y + CELL_SIZE//2, COLORS["cell_dest"])

                # Líneas de la cuadrícula
                pygame.draw.rect(self.screen, COLORS["grid_line"], (x, y, CELL_SIZE, CELL_SIZE), 1)

        # Vehículo
        if self.vehicle_pos:
            r, c = self.vehicle_pos
            x = ox + c * CELL_SIZE
            y = oy + r * CELL_SIZE
            self._draw_icon(self.screen, "V", x + CELL_SIZE//2, y + CELL_SIZE//2, COLORS["vehicle"])

    def _draw_icon(self, surface, letter, cx, cy, color):
        "Dibuja un círculo con letra centrada."
        radius = CELL_SIZE // 2 - 6
        pygame.draw.circle(surface, color, (cx, cy), radius)
        pygame.draw.circle(surface, (0, 0, 0), (cx, cy), radius, 2)
        f = pygame.font.SysFont("consolas", 16, bold=True)
        txt = f.render(letter, True, (20, 20, 20))
        rect = txt.get_rect(center=(cx, cy))
        surface.blit(txt, rect)

    def _draw_panel(self, font):
        "Dibuja el panel lateral con el reporte de resultados."
        px = self.win_w - PANEL_WIDTH
        pygame.draw.rect(self.screen, COLORS["panel_bg"], (px, 0, PANEL_WIDTH, self.win_h))

        if not self.result:
            return

        lines = []
        lines.append(("── Reporte ──────────────", COLORS["highlight"]))
        lines.append((f"Algoritmo : {self.selected_algo}", COLORS["text"]))
        lines.append((f"Nodos exp.: {self.result['nodes_expanded']}", COLORS["text"]))
        lines.append((f"Profundidad: {self.result['depth']}", COLORS["text"]))
        lines.append((f"Tiempo    : {self.result['time']*1000:.2f} ms", COLORS["text"]))

        if self.selected_algo in SHOWS_COST:
            cost_str = str(self.result["cost"]) if self.result["cost"] is not None else "N/A"
            lines.append((f"Costo     : {cost_str}", COLORS["highlight"]))

        if self.result["path"] is None:
            lines.append(("Sin solución", (220, 80, 80)))
        else:
            lines.append((f"Pasos     : {len(self.result['path'])}", COLORS["text"]))

        y = self._report_y_start
        for text, color in lines:
            surf = font.render(text, True, color)
            self.screen.blit(surf, (px + 12, y))
            y += 22

        # Leyenda
        y += 10
        legend = [
            (COLORS["cell_free"],  "Vía libre (costo 1)"),
            (COLORS["cell_high"],  "Flujo alto (costo 7)"),
            (COLORS["cell_wall"],  "Muro"),
            (COLORS["cell_dest"],  "Destino"),
            (COLORS["vehicle"],    "Vehículo (V)"),
            (COLORS["passenger"],  "Pasajero (P)"),
        ]
        lbl = font.render("── Leyenda ──────────────", True, COLORS["highlight"])
        self.screen.blit(lbl, (px + 12, y)); y += 22

        for color, label in legend:
            pygame.draw.rect(self.screen, color, (px + 12, y + 3, 14, 14))
            pygame.draw.rect(self.screen, COLORS["grid_line"], (px + 12, y + 3, 14, 14), 1)
            lbl = font.render(label, True, COLORS["text_dim"])
            self.screen.blit(lbl, (px + 32, y))
            y += 20
