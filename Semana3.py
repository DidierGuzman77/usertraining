# app.py
from servicios import (
    agregar_producto,
    mostrar_inventario,
    buscar_producto,
    actualizar_producto,
    eliminar_producto,
    calcular_estadisticas,
)
from archivos import guardar_csv, cargar_csv


def menu():
    print("\n--- MENÚ PRINCIPAL ---")
    print("1. Agregar producto")
    print("2. Mostrar inventario")
    print("3. Buscar producto")
    print("4. Actualizar producto")
    print("5. Eliminar producto")
    print("6. Estadísticas")
    print("7. Guardar CSV")
    print("8. Cargar CSV")
    print("9. Salir")


def main():
    inventario = []

    while True:
        menu()
        opcion = input("Elige una opción (1-9): ")

        try:
            opcion = int(opcion)
        except ValueError:
            print("Opción inválida: ingresa un número.")
            continue

        if opcion == 1:
            nombre = input("Nombre: ")
            try:
                precio = float(input("Precio: "))
                cantidad = int(input("Cantidad: "))
                if precio < 0 or cantidad < 0:
                    print("No se permiten valores negativos.")
                    continue
            except ValueError:
                print("Debes ingresar valores numéricos válidos.")
                continue

            agregar_producto(inventario, nombre, precio, cantidad)

        elif opcion == 2:
            mostrar_inventario(inventario)

        elif opcion == 3:
            nombre = input("Nombre a buscar: ")
            prod = buscar_producto(inventario, nombre)
            print(prod if prod else "No encontrado.")

        elif opcion == 4:
            nombre = input("Producto a actualizar: ")
            nuevo_precio = input("Nuevo precio (ENTER para omitir): ")
            nueva_cantidad = input("Nueva cantidad (ENTER para omitir): ")

            nuevo_precio = float(nuevo_precio) if nuevo_precio else None
            nueva_cantidad = int(nueva_cantidad) if nueva_cantidad else None

            actualizar_producto(inventario, nombre, nuevo_precio, nueva_cantidad)

        elif opcion == 5:
            nombre = input("Producto a eliminar: ")
            eliminar_producto(inventario, nombre)

        elif opcion == 6:
            calcular_estadisticas(inventario, imprimir=True)

        elif opcion == 7:
            ruta = input("Ruta del archivo CSV: ")
            guardar_csv(inventario, ruta)

        elif opcion == 8:
            ruta = input("Ruta del CSV a cargar: ")
            inventario = cargar_csv(ruta, inventario)

        elif opcion == 9:
            print("Saliendo...")
            break
        else:
            print("Opción fuera de rango.")


if __name__ == "__main__":
    main()


# servicios.py
def agregar_producto(inventario, nombre, precio, cantidad):
    """Agrega un producto al inventario."""
    inventario.append({"nombre": nombre, "precio": precio, "cantidad": cantidad})
    print("Producto agregado.")


def mostrar_inventario(inventario):
    """Imprime todos los productos del inventario."""
    if not inventario:
        print("Inventario vacío.")
        return
    for p in inventario:
        print(f"- {p['nombre']}: ${p['precio']} x {p['cantidad']}")


def buscar_producto(inventario, nombre):
    """Retorna un producto por nombre o None si no existe."""
    for p in inventario:
        if p["nombre"].lower() == nombre.lower():
            return p
    return None


def actualizar_producto(inventario, nombre, nuevo_precio=None, nueva_cantidad=None):
    """Actualiza precio o cantidad de un producto."""
    prod = buscar_producto(inventario, nombre)
    if not prod:
        print("Producto no encontrado.")
        return

    if nuevo_precio is not None:
        prod["precio"] = nuevo_precio
    if nueva_cantidad is not None:
        prod["cantidad"] = nueva_cantidad

    print("Producto actualizado.")


def eliminar_producto(inventario, nombre):
    """Elimina un producto si existe."""
    prod = buscar_producto(inventario, nombre)
    if prod:
        inventario.remove(prod)
        print("Eliminado.")
    else:
        print("No encontrado.")


def calcular_estadisticas(inventario, imprimir=False):
    """Calcula unidades totales, valor total y productos extremos."""
    if not inventario:
        print("Inventario vacío.")
        return {}

    unidades_totales = sum(p["cantidad"] for p in inventario)
    valor_total = sum(p["precio"] * p["cantidad"] for p in inventario)

    producto_mas_caro = max(inventario, key=lambda p: p["precio"])
    producto_mayor_stock = max(inventario, key=lambda p: p["cantidad"])

    datos = {
        "unidades_totales": unidades_totales,
        "valor_total": valor_total,
        "producto_mas_caro": producto_mas_caro,
        "producto_mayor_stock": producto_mayor_stock,
    }

    if imprimir:
        print("\n--- ESTADÍSTICAS ---")
        for k, v in datos.items():
            print(k, ":", v)

    return datos


# archivos.py
import csv

def guardar_csv(inventario, ruta, incluir_header=True):
    if not inventario:
        print("Inventario vacío, no se puede guardar.")
        return

    try:
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if incluir_header:
                writer.writerow(["nombre", "precio", "cantidad"])
            for p in inventario:
                writer.writerow([p["nombre"], p["precio"], p["cantidad"]])
        print(f"Inventario guardado en: {ruta}")
    except Exception as e:
        print(f"Error al guardar CSV: {e}")


def cargar_csv(ruta, inventario_actual=None):
    inventario_actual = inventario_actual or []
    cargados = []
    errores = 0

    try:
        with open(ruta, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            encabezado = next(reader, None)

            if encabezado != ["nombre", "precio", "cantidad"]:
                print(" Encabezado inválido.")
                return inventario_actual

            for fila in reader:
                if len(fila) != 3:
                    errores += 1
                    continue
                nombre, precio, cantidad = fila
                try:
                    precio = float(precio)
                    cantidad = int(cantidad)
                    if precio < 0 or cantidad < 0:
                        raise ValueError
                    cargados.append({"nombre": nombre, "precio": precio, "cantidad": cantidad})
                except:
                    errores += 1

    except FileNotFoundError:
        print("Archivo no encontrado.")
        return inventario_actual
    except UnicodeDecodeError:
        print("Error de codificación.")
        return inventario_actual
    except Exception as e:
        print(f"Error al cargar CSV: {e}")
        return inventario_actual

    print(f"Se cargaron {len(cargados)} productos. Filas inválidas: {errores}")

    opcion = input("¿Sobrescribir inventario actual? (S/N): ").strip().upper()
    if opcion == "S":
        return cargados

    print("Fusión: sumando cantidades y actualizando precios en caso de diferencia.")
    fusionado = inventario_actual[:]

    for nuevo in cargados:
        existente = next((p for p in fusionado if p["nombre"].lower() == nuevo["nombre"].lower()), None)
        if existente:
            existente["cantidad"] += nuevo["cantidad"]
            existente["precio"] = nuevo["precio"]
        else:
            fusionado.append(nuevo)

    return fusionado
