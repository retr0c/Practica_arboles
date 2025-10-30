from simulacion import Simulacion

def main() -> None:
    print("🧬 SIMULACIÓN DE PROPAGACIÓN DE VIRUS  🧬\n")

    semilla = input("Ingrese una semilla aleatoria (opcional): ").strip()
    semilla_int = int(semilla) if semilla.isdigit() else None

    sim = Simulacion(semilla_int)
    sim.correr()

if __name__ == "__main__":
    main()
