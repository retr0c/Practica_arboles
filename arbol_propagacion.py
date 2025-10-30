from __future__ import annotations
from typing import Dict, List, Optional


class NodoInfeccion:
    """Representa una persona dentro del árbol de propagación (quién contagió a quién)."""
    def __init__(self, nombre: str, padre: Optional[NodoInfeccion] = None):
        self.nombre: str = nombre
        self.padre: Optional[NodoInfeccion] = padre
        self.hijos: List[NodoInfeccion] = []

    def agregar_hijo(self, hijo: NodoInfeccion) -> None:
        """Agrega un nodo hijo y establece la relación padre-hijo."""
        if hijo not in self.hijos:
            self.hijos.append(hijo)
            hijo.padre = self

    def eliminar_hijo(self, nombre_hijo: str) -> None:
        """Elimina un hijo por su nombre."""
        self.hijos = [h for h in self.hijos if h.nombre != nombre_hijo]

    def __repr__(self) -> str:
        return f"NodoInfeccion({self.nombre})"


class ArbolPropagacion:
    """Árbol que registra la historia completa de contagios."""
    def __init__(self, paciente_cero: str):
        self.raiz = NodoInfeccion(paciente_cero)
        self.nodos: Dict[str, NodoInfeccion] = {paciente_cero: self.raiz}

    # ===================== MÉTODOS PRINCIPALES =====================

    def agregar_infeccion(self, infectador: str, infectado: str) -> None:
        """
        Registra una nueva infección (infectador → infectado).
        - Si el infectador no existe, no hace nada.
        - Si el infectado ya está en el árbol, evita duplicarlo.
        """
        if infectador not in self.nodos:
            print(f"⚠️ Infectador {infectador} no existe en el árbol.")
            return
        if infectado in self.nodos:
            # Ya existe, no volvemos a agregar
            return

        nodo_padre = self.nodos[infectador]
        nuevo_nodo = NodoInfeccion(infectado, padre=nodo_padre)
        nodo_padre.agregar_hijo(nuevo_nodo)
        self.nodos[infectado] = nuevo_nodo

    def curar_persona(self, nombre: str) -> None:
        """
        Elimina un nodo (persona curada) del árbol:
        - No se puede eliminar el paciente cero.
        - Los hijos del nodo curado pasan a ser hijos de su padre (reparenting).
        """
        if nombre == self.raiz.nombre:
            print("⚠️ No se puede curar al paciente cero.")
            return

        nodo = self.nodos.get(nombre)
        if not nodo or not nodo.padre:
            return

        padre = nodo.padre

        # Paso 1: reasignar hijos del curado al padre
        for hijo in nodo.hijos:
            padre.agregar_hijo(hijo)

        # Paso 2: eliminar el nodo curado de la lista de hijos del padre
        padre.eliminar_hijo(nombre)

        # Paso 3: eliminarlo del diccionario
        del self.nodos[nombre]

        # Limpieza visual (opcional, pero buena práctica)
        nodo.hijos = []
        nodo.padre = None

    def mostrar(self) -> None:
        """Imprime el árbol en formato jerárquico."""
        print("\n🌳 Árbol de Propagación:")
        self._imprimir_nodo(self.raiz)

    # ===================== MÉTODOS DE APOYO =====================

    def _imprimir_nodo(self, nodo: NodoInfeccion, prefijo: str = "") -> None:
        """Imprime recursivamente cada nodo con indentación."""
        print(f"{prefijo}↳ {nodo.nombre}")
        for hijo in nodo.hijos:
            self._imprimir_nodo(hijo, prefijo + "   ")

    # ===================== MÉTODOS OPCIONALES (extra útiles) =====================

    def obtener_ruta(self, nombre: str) -> List[str]:
        """
        Devuelve la cadena de contagio desde el paciente cero hasta la persona dada.
        Ejemplo: ['p1', 'p2', 'p5']
        """
        if nombre not in self.nodos:
            return []
        ruta = []
        actual = self.nodos[nombre]
        while actual:
            ruta.append(actual.nombre)
            actual = actual.padre
        return list(reversed(ruta))

    def contar_descendientes(self, nombre: str) -> int:
        """Devuelve cuántas personas fueron contagiadas directa o indirectamente por este nodo."""
        nodo = self.nodos.get(nombre)
        if not nodo:
            return 0
        return self._contar_recursivo(nodo) - 1  # -1 para no contarse a sí mismo

    def _contar_recursivo(self, nodo: NodoInfeccion) -> int:
        total = 1
        for hijo in nodo.hijos:
            total += self._contar_recursivo(hijo)
        return total
