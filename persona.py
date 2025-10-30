from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple

Position = Tuple[int, int]


@dataclass
class Persona:
    """
    Clase que representa una persona en la simulación.

    Atributos:
        id: identificador tipo 'p1', 'p2', ...
        fila, columna: coordenadas en la matriz
        infectada: True si está infectada
        defensa: vidas/defensa (cuando llega a 0 -> se infecta)
        activa: si está participando en la simulación (si la retirás, deja de moverse)
    """
    id: str
    fila: int
    columna: int
    infectada: bool = False
    defensa: int = 3
    activa: bool = True

    # ====== Métodos requeridos por simulacion.py ======

    def posicion(self) -> Position:
        """Devuelve la posición actual (fila, columna)."""
        return (self.fila, self.columna)

    def mover(self, max_filas: int, max_columnas: int, torus: bool = True) -> None:
        """
        Mueve la persona a una celda adyacente aleatoria (8 direcciones).
        Si torus=True aplica wrap-around; si False, queda dentro de los límites (rebota).
        """
        if not self.activa:
            return

        import random
        # 8 direcciones + quedarse
        opciones = [(-1, -1), (-1, 0), (-1, 1),
                    (0, -1), (0, 0), (0, 1),
                    (1, -1), (1, 0), (1, 1)]
        dx, dy = random.choice(opciones)
        nx, ny = self.fila + dx, self.columna + dy

        if torus:
            nx %= max_filas
            ny %= max_columnas
            self.fila, self.columna = nx, ny
            return

        if 0 <= nx < max_filas and 0 <= ny < max_columnas:
            self.fila, self.columna = nx, ny  
    
    def recibir_impacto(self, cantidad: int = 1) -> bool:
        """
        Reduce la defensa por 'cantidad'.
        Retorna True si la persona acaba infectada (defensa <= 0) tras el impacto.
        """
        if self.infectada or not self.activa:
            return False
        self.defensa -= cantidad
        if self.defensa <= 0:
            self.defensa = 0
            self.infectada = True
            return True
        return False

    def infectar(self) -> None:
        """Marca la persona como infectada inmediatamente."""
        if self.activa:
            self.infectada = True
            self.defensa = 0

    def curar(self, defensa_inicial: int = 3) -> None:
        """Cura a la persona: vuelve sana y restaura defensa."""
        self.infectada = False
        self.defensa = defensa_inicial

    def retirar(self) -> None:
        """Desactiva la persona en la simulación (ya no se mueve ni contagia)."""
        self.activa = False
        self.infectada = False

    # ====== Representaciones útiles ======
    def estado_str(self) -> str:
        if self.infectada:
            return f"{self.id} (INF)"
        return f"{self.id} (DEF={self.defensa})"

    def __repr__(self) -> str:
        return f"Persona({self.id}, pos=({self.fila},{self.columna}), infectada={self.infectada}, defensa={self.defensa})"