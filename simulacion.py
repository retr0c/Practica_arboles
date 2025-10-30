from __future__ import annotations
import random
from typing import List, Optional, Tuple, Dict
from persona import Persona
from arbol_propagacion import ArbolPropagacion
from utils.colores import rojo, verde, reset, amarillo, cyan


class Simulacion:
    def __init__(self, semilla: Optional[int] = None):
        if semilla is not None:
            random.seed(semilla)

        self.n: int = 0
        self.personas: List[Persona] = []
        self.ronda: int = 0
        self.arbol: Optional[ArbolPropagacion] = None

    def inicializar(self) -> None:
        """Inicializa la matriz y las personas."""
        while True:
            try:
                n = int(input("Ingrese el tamaño de la matriz (NxN, máx 10): "))
                if 1 <= n <= 10:
                    self.n = n
                    break
                print("❌ El tamaño debe estar entre 1 y 10.")
            except ValueError:
                print("❌ Debe ingresar un número entero.")

        while True:
            try:
                num_personas = int(input(f"Ingrese el número de personas (máx {self.n * self.n}): "))
                if 1 <= num_personas <= self.n * self.n:
                    break
                print(f"❌ El número debe estar entre 1 y {self.n * self.n}.")
            except ValueError:
                print("❌ Debe ingresar un número entero.")

        posiciones_ocupadas = set()
        for i in range(num_personas):
            while True:
                pos = (random.randint(0, self.n - 1), random.randint(0, self.n - 1))
                if pos not in posiciones_ocupadas:
                    posiciones_ocupadas.add(pos)
                    break
            persona = Persona(id=f"p{i+1}", fila=pos[0], columna=pos[1])
            self.personas.append(persona)

        infectado_inicial = random.choice(self.personas)
        infectado_inicial.infectar()
        self.arbol = ArbolPropagacion(infectado_inicial.id)

        print(f"\n🧬 Paciente cero: {infectado_inicial.id}\n")

    # ===================== MÉTODOS INTERNOS =====================

    def _matriz_vacia(self) -> List[List[List[str]]]:
        """Crea una matriz donde cada celda puede contener múltiples personas."""
        return [[[] for _ in range(self.n)] for _ in range(self.n)]

    def _dibujar_matriz(self) -> None:
        """Visualización mejorada que maneja múltiples personas por celda."""
        matriz = self._matriz_vacia()
        
        # Colocar todas las personas en la matriz
        for persona in self.personas:
            if persona.activa:
                f, c = persona.posicion()
                color = rojo if persona.infectada else verde
                matriz[f][c].append((persona.id, color))

        print(f"\n{'='*12} RONDA {self.ronda} {'='*12}")
        
        ancho_celda = 8
        
        # Encabezado de columnas
        header = "    "
        for j in range(self.n):
            header += f"{j:^{ancho_celda}}"
        print(header)
        
        # Línea superior
        print("   ┌" + "┬".join(["─" * ancho_celda for _ in range(self.n)]) + "┐")
        
        for i, fila in enumerate(matriz):
            # Preparar contenido de cada celda
            celdas_texto = []
            for celda in fila:
                if len(celda) == 0:
                    celdas_texto.append(" " * ancho_celda)
                elif len(celda) == 1:
                    id_persona, color = celda[0]
                    texto = f"{color}{id_persona}{reset}"
                    espacios = ancho_celda - len(id_persona)
                    left_pad = espacios // 2
                    right_pad = espacios - left_pad
                    celdas_texto.append(" " * left_pad + texto + " " * right_pad)
                elif len(celda) <= 3:
                    # 2-3 personas: mostrar como "p1,p2"
                    ids = ",".join([id_p for id_p, _ in celda])
                    infectados = sum(1 for _, c in celda if c == rojo)
                    color = rojo if infectados > len(celda) / 2 else verde
                    texto = f"{color}{ids}{reset}"
                    
                    # Ajustar si el texto es muy largo
                    if len(ids) > ancho_celda - 2:
                        ids_corto = ids[:ancho_celda-3] + "+"
                        texto = f"{color}{ids_corto}{reset}"
                        espacios = ancho_celda - len(ids_corto)
                    else:
                        espacios = ancho_celda - len(ids)
                    
                    left_pad = espacios // 2
                    right_pad = espacios - left_pad
                    celdas_texto.append(" " * left_pad + texto + " " * right_pad)
                else:
                    # Más de 3 personas: mostrar como "2I/3S"
                    infectados = sum(1 for _, c in celda if c == rojo)
                    sanas = len(celda) - infectados
                    texto = f"{rojo}{infectados}I{reset}/{verde}{sanas}S{reset}"
                    # Contar caracteres sin códigos ANSI
                    texto_limpio = f"{infectados}I/{sanas}S"
                    espacios = ancho_celda - len(texto_limpio)
                    left_pad = espacios // 2
                    right_pad = espacios - left_pad
                    celdas_texto.append(" " * left_pad + texto + " " * right_pad)
            
            # Imprimir fila
            print(f"{i:>2} │" + "│".join(celdas_texto) + "│")
            
            # Línea separadora (excepto última fila)
            if i < len(matriz) - 1:
                print("   ├" + "┼".join(["─" * ancho_celda for _ in range(self.n)]) + "┤")
        
        # Línea inferior
        print("   └" + "┴".join(["─" * ancho_celda for _ in range(self.n)]) + "┘")
        
        # Leyenda
        print(f"\n  {verde}🟩 Sanas{reset} | {rojo}🟥 Infectadas{reset}")

    def _mostrar_estado(self) -> None:
        print("\n" + "="*50)
        print("📊 ESTADO DE PERSONAS")
        print("="*50)
        
        sanas = [p for p in self.personas if not p.infectada and p.activa]
        infectadas = [p for p in self.personas if p.infectada and p.activa]
        
        if sanas:
            print(f"\n{verde}🟩 SANAS ({len(sanas)}):{reset}")
            for p in sorted(sanas, key=lambda x: x.defensa, reverse=True):
                # Cada █ = 1 punto de defensa
                num_barras = p.defensa
                barra_defensa = "█" * min(num_barras, 30)  # Máximo 30 barras visibles
                # Mostrar número grande y visible
                print(f"  {p.id}: {verde}DEF {p.defensa:>3}{reset} │{verde}{barra_defensa}{reset}")
        
        if infectadas:
            print(f"\n{rojo}🟥 INFECTADAS ({len(infectadas)}):{reset}")
            for p in infectadas:
                print(f"  {rojo}{p.id}{reset}")
        
        print("="*50)

    def _buscar_persona(self, nombre: str) -> Optional[Persona]:
        return next((p for p in self.personas if p.id == nombre), None)

    def _verificar_colisiones(self) -> None:
        """
        Verifica contactos exclusivamente por MISMA POSICIÓN (misma casilla).
        - Si hay al menos un infectado y al menos una persona sana en la misma celda,
          cada sana recibe daño igual al número de infectados en esa celda.
        - Si la defensa llega a 0, la persona se infecta inmediatamente y se registra en el árbol.
        """
        posiciones: Dict[Tuple[int, int], List[Persona]] = {}
        for persona in self.personas:
            if persona.activa:
                pos = persona.posicion()
                if pos not in posiciones:
                    posiciones[pos] = []
                posiciones[pos].append(persona)
        
        nuevas_infecciones = []
       
        # CONTACTO: Misma posición - daño por número de infectados en la misma casilla
        for pos, grupo in posiciones.items():
            if len(grupo) > 1:
                infectadas = [p for p in grupo if p.infectada]
                sanas = [p for p in grupo if not p.infectada]
                
                if infectadas and sanas:
                    for sana in sanas:
                        num_infectados = len(infectadas)
                        daño = num_infectados * 1
                        se_infecto = sana.recibir_impacto(daño)
                        
                        if se_infecto:
                            # Tomar el primer infectado como origen (simplificación razonable)
                            infectada_origen = infectadas[0]
                            nuevas_infecciones.append((sana.id, infectada_origen.id, daño))
                            # Registrar en árbol
                            if self.arbol:
                                self.arbol.agregar_infeccion(infectada_origen.id, sana.id)
        
        # Mostrar infecciones
        if nuevas_infecciones:
            print(f"\n{rojo}🦠 NUEVAS INFECCIONES:{reset}")
            for infectado, infectador, impacto in nuevas_infecciones:
                print(f"  CONTACTO: {infectado} ← {infectador} (daño: -{impacto})")

    def _personas_sanas(self) -> List[Persona]:
        return [p for p in self.personas if not p.infectada and p.activa]

    def _todas_infectadas(self) -> bool:
        return all(p.infectada for p in self.personas if p.activa)

    def _mejorar_defensas(self) -> None:
        """Cada 3 rondas, todas las personas sanas aumentan su defensa en 1."""
        if self.ronda > 0 and self.ronda % 3 == 0:
            sanas = self._personas_sanas()
            for p in sanas:
                p.defensa += 1
            if sanas:
                print(f"\n{cyan}💪 ¡Ronda {self.ronda}! Las personas sanas mejoran su defensa (+1){reset}")
                
    # ===================== ACCIONES DEL USUARIO =====================

    def agregar_persona(self, fila: int, columna: int) -> None:
        """Agrega una nueva persona sana."""
        if not (0 <= fila < self.n and 0 <= columna < self.n):
            print("Coordenadas fuera de rango.")
            return

        contador = max([int(p.id[1:]) for p in self.personas]) + 1
        nueva = Persona(id=f"p{contador}", fila=fila, columna=columna)
        self.personas.append(nueva)
        print(f"✅ Persona {nueva.id} agregada en ({fila}, {columna})")

    def curar_persona(self, nombre: str) -> None:
        """Cura una persona infectada, excepto al paciente cero."""
        persona = self._buscar_persona(nombre)
        if not persona:
            print("⚠️ Persona no encontrada.")
            return
        if not persona.infectada:
            print("⚠️ Esa persona ya está sana.")
            return
        if nombre == self.arbol.raiz.nombre:
            print("⚠️ No se puede curar al paciente cero.")
            return

        persona.curar()
        if self.arbol:
            self.arbol.curar_persona(nombre)
        print(f"💊 {nombre} ha sido curado correctamente.")

    # ===================== SIMULACIÓN =====================

    def ejecutar_ronda(self) -> None:
        """Una ronda completa."""
        self.ronda += 1
        
        # 1. Mover todas las personas
        for persona in self.personas:
            if persona.activa:
                persona.mover(self.n, self.n)
        
        # 2. Verificar colisiones y contagios 
        self._verificar_colisiones()
        
        # 3. Mejorar defensas cada 3 rondas
        self._mejorar_defensas()

        # 4. Mostrar estado actual
        self._dibujar_matriz()
        self._mostrar_estado()
        if self.arbol:
            self.arbol.mostrar()

    def correr(self) -> None:
        """Bucle principal interactivo."""
        self.inicializar()

        while True:
            self.ejecutar_ronda()

            if self._todas_infectadas():
                print(f"\n{rojo}💀 TODAS LAS PERSONAS ESTÁN INFECTADAS. FIN DE LA SIMULACIÓN 💀{reset}")
                print(f"\n📊 Estadísticas finales:")
                print(f"   • Total de rondas: {self.ronda}")
                print(f"   • Personas totales: {len(self.personas)}")
                print(f"\n{amarillo}🌳 Árbol de propagación final:{reset}")
                if self.arbol:
                    self.arbol.mostrar()
                break

            print("\n" + "─"*50)
            print("🎮 OPCIONES:")
            print("─"*50)
            print("  1️⃣  Continuar a la siguiente ronda")
            print("  2️⃣  Curar persona")
            print("  3️⃣  Agregar nueva persona")
            print("  4️⃣  Finalizar simulación")
            print("─"*50)

            opcion = input("→ Seleccione opción: ").strip()
            
            if opcion == "1":
                continue
            elif opcion == "2":
                nombre = input("Ingrese nombre de la persona a curar (ej: p3): ").strip()
                self.curar_persona(nombre)
            elif opcion == "3":
                try:
                    fila = int(input("Fila: "))
                    col = int(input("Columna: "))
                    self.agregar_persona(fila, col)
                except ValueError:
                    print("⚠️ Entrada inválida.")
            elif opcion == "4":
                print(f"\n{cyan}👋 Simulación finalizada por el usuario.{reset}")
                print(f"\n📊 Estadísticas al momento de finalizar:")
                print(f"   • Ronda actual: {self.ronda}")
                sanas = self._personas_sanas()
                infectadas = [p for p in self.personas if p.infectada and p.activa]
                print(f"   • Sanas: {len(sanas)}")
                print(f"   • Infectadas: {len(infectadas)}")
                print(f"\n{amarillo}🌳 Árbol de propagación:{reset}")
                if self.arbol:
                    self.arbol.mostrar()
                break
            else:
                print("⚠️ Opción no válida.")
