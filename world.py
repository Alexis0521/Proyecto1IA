"""
world.py - Carga y representa el mundo del agente.

Convenciones de la cuadrícula:
    0 -> vía libre (flujo vehicular bajo), costo 1
    1 -> muro (no transitable)
    2 -> punto de partida del vehículo
    3 -> flujo vehicular alto, costo 7
    4 -> pasajero
    5 -> destino
"""

# Costos de movimiento por tipo de casilla
CELL_COST = {
    0: 1,
    2: 1,   # casilla de inicio, costo normal
    3: 7,
    4: 1,   # casilla con pasajero, costo normal
    5: 1,   # destino, costo normal
}


class World:
    def __init__(self):
        self.grid = []          # Matriz original del mundo
        self.rows = 0
        self.cols = 0
        self.start = None       # (fila, col) del vehículo
        self.passengers = []    # Lista de (fila, col) de cada pasajero
        self.goal = None        # (fila, col) del destino

    def load_from_file(self, filepath: str):
        """Lee el archivo .txt y construye la representación interna."""
        self.grid = []
        self.passengers = []
        self.start = None
        self.goal = None

        with open(filepath, "r") as f:
            for r, line in enumerate(f):
                line = line.strip()
                if not line:
                    continue
                row = list(map(int, line.split()))
                for c, val in enumerate(row):
                    if val == 2:
                        self.start = (r, c)
                    elif val == 4:
                        self.passengers.append((r, c))
                    elif val == 5:
                        self.goal = (r, c)
                self.grid.append(row)

        self.rows = len(self.grid)
        self.cols = len(self.grid[0]) if self.grid else 0

        self._validate()

    def _validate(self):
        """Verifica que el mundo tenga los elementos mínimos necesarios."""
        if self.start is None:
            raise ValueError("El mundo no tiene punto de partida (valor 2).")
        if not self.passengers:
            raise ValueError("El mundo no tiene pasajeros (valor 4).")
        if self.goal is None:
            raise ValueError("El mundo no tiene destino (valor 5).")

    def get_cell(self, row: int, col: int) -> int:
        """Retorna el valor de la casilla (row, col)."""
        return self.grid[row][col]

    def is_within_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.rows and 0 <= col < self.cols

    def is_wall(self, row: int, col: int) -> bool:
        return self.grid[row][col] == 1

    def move_cost(self, row: int, col: int) -> int:
        """Retorna el costo de entrar a la casilla (row, col)."""
        val = self.grid[row][col]
        return CELL_COST.get(val, 1)

    def print_grid(self):
        """Imprime la cuadrícula en consola (útil para depuración)."""
        symbols = {0: ".", 1: "#", 2: "V", 3: "H", 4: "P", 5: "D"}
        for row in self.grid:
            print(" ".join(symbols.get(v, "?") for v in row))
