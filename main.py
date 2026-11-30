# =======================================================================================
# TRABAJO PRÁCTICO INTEGRADOR - SISTEMA DE GESTIÓN DE INVENTARIO - ERIKA DANIELA VIEYTES
# Curso: Iniciación a la Programación con Python - Talento Tech
# =======================================================================================

# 1. IMPORTACIÓN DE MÓDULOS
import sqlite3
import os
from datetime import datetime
from colorama import Fore, Style, init

# Inicializamos colorama para que los colores funcionen en Windows y se reseteen solos
init(autoreset=True)

# 2. CONFIGURACIÓN DE ARCHIVOS Y CARPETAS
RUTA_DB = "inventario.db"
CARPETA_LOGS = "logs"
RUTA_LOG = f"{CARPETA_LOGS}/inventario.log"

# Crea la carpeta 'logs' si no existe
os.makedirs(CARPETA_LOGS, exist_ok=True)


# 3. FUNCIONES AUXILIARES (LOGS, ESTILO VISUAL Y MENSAJES CON COLORAMA)
def registrar_log(nivel, mensaje):
    """Guarda un registro de las acciones y errores en un archivo .log."""
    fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = f"{fecha_hora} | {nivel} | {mensaje}\n"
    with open(RUTA_LOG, "a", encoding="utf-8") as archivo:
        archivo.write(linea)


def mostrar_exito(texto):
    """Muestra un mensaje de confirmación destacado en color verde."""
    print(Fore.GREEN + Style.BRIGHT + f"\n\t*** {texto} ***")


def mostrar_error(texto):
    """Muestra un mensaje de error en color rojo."""
    print(Fore.RED + f"\nERROR: {texto}")


def mostrar_aviso(texto):
    """Muestra una advertencia o información en color amarillo."""
    print(Fore.YELLOW + f"\n! {texto}")


def mostrar_titulo(texto, ancho=20):
    """Muestra un encabezado con líneas de '=' y título centrado con tabulación."""
    print("\n" + Fore.CYAN + "=" * ancho)
    print(Fore.CYAN + Style.BRIGHT + f"\t*** {texto} ***")
    print(Fore.CYAN + "=" * ancho)


def despedida():
    """Muestra el mensaje de cierre personalizado del sistema."""
    print(Fore.CYAN + Style.BRIGHT + "\n\t*** SALIENDO DEL SISTEMA ***")
    print(Fore.CYAN + "\nGracias por trabajar con Talento by Eri.")


# 4. GESTIÓN DE BASE DE DATOS (SQLITE3)
def ejecutar_consulta(sql, parametros=(), traer_datos=False):
    """
    Se conecta a SQLite, ejecuta consultas parametrizadas (seguras contra
    inyecciones SQL) y cierra la conexión en el bloque finally.
    """
    conexion = sqlite3.connect(RUTA_DB)
    try:
        cursor = conexion.cursor()
        cursor.execute(sql, parametros)

        if traer_datos:
            return cursor.fetchall()

        conexion.commit()
        return cursor.rowcount
    except sqlite3.Error as error:
        conexion.rollback()
        mostrar_error(f"Error en la base de datos: {error}")
        registrar_log("ERROR", f"Base de datos: {error}")
        return [] if traer_datos else 0
    finally:
        conexion.close()


def crear_tabla():
    """Crea la tabla 'productos' en 'inventario.db' si todavía no existe."""
    sql = """
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            cantidad INTEGER NOT NULL,
            precio REAL NOT NULL,
            categoria TEXT
        )
    """
    ejecutar_consulta(sql)
    registrar_log("INFO", "Programa iniciado. Tabla 'productos' verificada.")


# 5. VALIDACIONES DE ENTRADA DE DATOS
def pedir_texto(mensaje, obligatorio=True, actual=None, mayusculas=False):
    """Solicita un texto al usuario y valida que no quede vacío si es obligatorio."""
    while True:
        if actual is not None:
            texto = input(f"\n{mensaje} [{actual}]: ").strip()
            if texto == "":
                return actual
            return texto.upper() if mayusculas else texto

        texto = input(f"\n{mensaje}: ").strip()
        if len(texto) == 0 and obligatorio:
            mostrar_error("Este campo no puede estar vacío.")
            continue
        return texto.upper() if mayusculas else texto


def pedir_entero(mensaje, actual=None, permitir_cero=True):
    """Solicita un número entero positivo y maneja errores con try-except."""
    while True:
        if actual is not None:
            texto = input(f"\n{mensaje} [{actual}]: ").strip()
            if texto == "":
                return actual
        else:
            texto = input(f"\n{mensaje}: ").strip()

        try:
            numero = int(texto)
            if numero < 0 or (not permitir_cero and numero == 0):
                mostrar_error("El número debe ser mayor a 0." if not permitir_cero else "El número no puede ser negativo.")
                continue
            return numero
        except ValueError:
            mostrar_error("Ingrese un número entero válido, sin letras ni decimales.")


def pedir_decimal(mensaje, actual=None):
    """Solicita un número real positivo mayor a 0 (acepta punto o coma) con try-except."""
    while True:
        if actual is not None:
            texto = input(f"\n{mensaje} [{actual}]: ").strip()
            if texto == "":
                return actual
        else:
            texto = input(f"\n{mensaje}: ").strip()

        try:
            numero = float(texto.replace(",", "."))
            if numero <= 0:
                mostrar_error("El precio debe ser mayor a 0.")
                continue
            return numero
        except ValueError:
            mostrar_error("Ingrese un precio válido (ej: 1500.50).")


# 6. FUNCIONES DE VISUALIZACIÓN Y BÚSQUEDA AUXILIAR
def mostrar_tabla(productos):
    """Imprime los productos encontrados con formato claro."""
    if len(productos) == 0:
        mostrar_aviso("No hay productos registrados para mostrar.")
        return

    print()
    encabezado = f"{'ID':<5} | {'PRODUCTO':<22} | {'CATEGORÍA':<16} | {'CANT.':<6} | {'PRECIO':<11} | DESCRIPCIÓN"
    print(Fore.CYAN + Style.BRIGHT + encabezado)
    print(Fore.CYAN + "-" * 92)

    for prod in productos:
        id_, nombre, descripcion, cantidad, precio, categoria = prod
        print(
            f"{id_:<5} | {nombre[:22]:<22} | {(categoria or '-')[:16]:<16} | "
            f"{cantidad:<6} | ${precio:<10.2f} | {descripcion or '-'}"
        )

    print(Fore.CYAN + "-" * 92)
    print(f"Total: {len(productos)} producto(s)")


def obtener_producto_por_id(id_producto):
    """Busca un producto por su ID y devuelve la fila encontrada (o None)."""
    resultado = ejecutar_consulta(
        "SELECT * FROM productos WHERE id = ?", (id_producto,), traer_datos=True
    )
    return resultado[0] if resultado else None


def menu_post_accion(titulo_submenu):
    """Sub-menú estándar para volver al menú principal o salir del sistema."""
    while True:
        mostrar_titulo(titulo_submenu, ancho=46)
        print("\n1. Volver al menú principal")
        print("\n2. Salir del sistema")
        sub_opcion = input("\n\nSelecciona una opción (1 o 2): ").strip()

        if sub_opcion == "1":
            return False  # No salir del programa, vuelve al menú principal
        elif sub_opcion == "2":
            despedida()
            registrar_log("INFO", "Programa finalizado desde sub-menú.")
            return True   # Indica que debe cerrar todo el programa
        else:
            mostrar_error("Opción inválida. Por favor ingresa 1 o 2.")


# 7. FUNCIONALIDADES PRINCIPALES (CRUD + BÚSQUEDA + REPORTE)
def registrar_producto():
    """(CREATE) Alta de productos con bucle para seguir cargando si se desea."""
    while True:
        mostrar_titulo("AGREGAR PRODUCTO", ancho=46)
        nombre = pedir_texto("Ingrese el nombre del producto", mayusculas=True)
        descripcion = pedir_texto("Ingrese una breve descripción (opcional)", obligatorio=False)
        categoria = pedir_texto("Ingrese la Categoría del producto", obligatorio=False, mayusculas=True)
        cantidad = pedir_entero("Ingrese la cantidad disponible")
        precio = pedir_decimal("Ingrese el precio del producto")

        sql = """
            INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria)
            VALUES (?, ?, ?, ?, ?)
        """
        filas = ejecutar_consulta(sql, (nombre, descripcion, cantidad, precio, categoria))
        if filas > 0:
            mostrar_exito("PRODUCTO REGISTRADO CON EXITO")
            registrar_log("INFO", f"Producto registrado: {nombre} (cant: {cantidad}, precio: {precio})")

        # Sub-menú de Alta de Productos (estilo Pre-Entrega)
        while True:
            mostrar_titulo("MENU ALTA DE PRODUCTOS", ancho=46)
            print("\n1. Agregar otro producto")
            print("\n2. Volver al menú principal")
            sub_opcion = input("\n\nSelecciona una opción (1 o 2): ").strip()

            if sub_opcion == "1" or sub_opcion == "2":
                break
            else:
                mostrar_error("Opción inválida. Por favor ingresa 1 o 2.")

        if sub_opcion == "2":
            return False


def ver_productos():
    """(READ) Muestra todos los productos registrados en la base de datos."""
    mostrar_titulo("LISTA DE PRODUCTOS REGISTRADOS", ancho=54)
    productos = ejecutar_consulta("SELECT * FROM productos ORDER BY id ASC", traer_datos=True)

    if len(productos) == 0:
        print("\nNo hay productos registrados en el Sistema.")
        return False

    mostrar_tabla(productos)
    registrar_log("INFO", "Se consultó el listado completo de productos.")
    return menu_post_accion("MENU MOSTRAR PRODUCTOS")


def actualizar_producto():
    """(UPDATE) Permite modificar los datos de un producto existente mediante su ID."""
    while True:
        mostrar_titulo("ACTUALIZAR PRODUCTO", ancho=46)
        productos = ejecutar_consulta("SELECT * FROM productos ORDER BY id ASC", traer_datos=True)

        if len(productos) == 0:
            print("\nNo hay productos registrados en el Sistema para actualizar.")
            return False

        mostrar_tabla(productos)
        id_producto = pedir_entero("\nIngrese el ID del producto a actualizar (o '0' para cancelar)")

        if id_producto == 0:
            mostrar_exito("OPERACION CANCELADA")
            return False

        producto = obtener_producto_por_id(id_producto)
        if producto is None:
            mostrar_error(f"El ID {id_producto} no corresponde a ningún producto.")
            continue

        _, nombre, descripcion, cantidad, precio, categoria = producto
        mostrar_aviso("Presioná Enter sin escribir nada para mantener el valor actual.")

        nuevo_nombre = pedir_texto("Nombre", actual=nombre, mayusculas=True)
        nueva_descripcion = pedir_texto("Descripción", obligatorio=False, actual=descripcion or "")
        nueva_categoria = pedir_texto("Categoría", obligatorio=False, actual=categoria or "", mayusculas=True)
        nueva_cantidad = pedir_entero("Cantidad", actual=cantidad)
        nuevo_precio = pedir_decimal("Precio", actual=precio)

        sql = """
            UPDATE productos
            SET nombre = ?, descripcion = ?, cantidad = ?, precio = ?, categoria = ?
            WHERE id = ?
        """
        filas = ejecutar_consulta(
            sql,
            (nuevo_nombre, nueva_descripcion, nueva_cantidad, nuevo_precio, nueva_categoria, id_producto),
        )
        if filas > 0:
            mostrar_exito(f"El producto '{nuevo_nombre}' ha sido actualizado correctamente.")
            registrar_log("INFO", f"Producto actualizado: ID {id_producto} ({nuevo_nombre})")

        return menu_post_accion("MENU ACTUALIZAR PRODUCTO")


def eliminar_producto():
    """(DELETE) Elimina un producto mediante su ID con confirmación S/N."""
    while True:
        mostrar_titulo("ELIMINAR PRODUCTO", ancho=46)
        productos = ejecutar_consulta("SELECT * FROM productos ORDER BY id ASC", traer_datos=True)

        if len(productos) == 0:
            print("\nNo hay productos registrados en el Sistema para eliminar.")
            return False

        print("\n1. Buscar Producto por ID para eliminar")
        print("\n2. Volver al menú principal")
        print("\n3. Salir del sistema")
        sub_opcion = input("\nSelecciona una opción: ").strip()

        if sub_opcion == "1":
            while True:
                mostrar_tabla(productos)
                id_eliminar = pedir_entero("Ingrese el ID del Producto que desea eliminar (o '0' para cancelar)")

                if id_eliminar == 0:
                    mostrar_exito("OPERACION CANCELADA")
                    break

                producto = obtener_producto_por_id(id_eliminar)
                if producto is None:
                    mostrar_error("El ID ingresado no corresponde a ningún producto registrado.")
                    continue

                nombre_a_eliminar = producto[1]
                confirmacion = input(
                    Fore.YELLOW + f"\n¿Está seguro que desea eliminar '{nombre_a_eliminar}'? (S/N): "
                ).strip().upper()

                if confirmacion == "S":
                    filas = ejecutar_consulta("DELETE FROM productos WHERE id = ?", (id_eliminar,))
                    if filas > 0:
                        mostrar_exito(f"El producto '{nombre_a_eliminar}' ha sido eliminado correctamente.")
                        registrar_log("WARNING", f"Producto eliminado: ID {id_eliminar} ({nombre_a_eliminar})")
                    return False

                elif confirmacion == "N":
                    print("\nOperación cancelada. El producto no fue eliminado.")
                    break
                else:
                    mostrar_error("Opción inválida. Debes ingresar 'S' para confirmar o 'N' para cancelar.")

        elif sub_opcion == "2":
            return False
        elif sub_opcion == "3":
            despedida()
            registrar_log("INFO", "Programa finalizado desde menú eliminar.")
            return True
        else:
            mostrar_error("Opción inválida. Por favor ingresa 1, 2 o 3.")


def buscar_productos():
    """Motor de búsqueda de productos por ID (obligatorio), Nombre o Categoría (opcional)."""
    while True:
        productos = ejecutar_consulta("SELECT * FROM productos ORDER BY id ASC", traer_datos=True)
        if len(productos) == 0:
            print("\nNo hay productos registrados en el Sistema.")
            return False

        mostrar_titulo("BUSQUEDA DE PRODUCTOS", ancho=46)
        print("\n1. Búsqueda por ID")
        print("\n2. Búsqueda por Producto (Nombre)")
        print("\n3. Búsqueda por Categoría")
        print("\n4. Volver al menú principal")
        print("\n5. Salir del sistema")

        sub_opcion = input("\nSelecciona una opción: ").strip()

        if sub_opcion == "1":
            id_busqueda = pedir_entero("Ingrese el ID del producto a buscar", permitir_cero=False)
            producto = obtener_producto_por_id(id_busqueda)
            if producto:
                mostrar_tabla([producto])
                registrar_log("INFO", f"Búsqueda por ID: {id_busqueda}")
            else:
                print("\nNo se encontraron resultados para ese ID.")

        elif sub_opcion == "2":
            busqueda = pedir_texto("Ingrese el Nombre del producto a buscar", mayusculas=True)
            resultados = ejecutar_consulta(
                "SELECT * FROM productos WHERE nombre LIKE ?", (f"%{busqueda}%",), traer_datos=True
            )
            if resultados:
                mostrar_tabla(resultados)
            else:
                print("\nNo se encontraron resultados para ese producto.")
            registrar_log("INFO", f"Búsqueda por nombre: {busqueda}")

        elif sub_opcion == "3":
            busqueda_cat = pedir_texto("Ingrese la Categoría a buscar", mayusculas=True)
            resultados = ejecutar_consulta(
                "SELECT * FROM productos WHERE categoria LIKE ?", (f"%{busqueda_cat}%",), traer_datos=True
            )
            if resultados:
                print(f"\n\t*** Productos en la categoría '{busqueda_cat}' ***")
                mostrar_tabla(resultados)
            else:
                print("\nNo se encontraron productos registrados en esa categoría.")
            registrar_log("INFO", f"Búsqueda por categoría: {busqueda_cat}")

        elif sub_opcion == "4":
            return False

        elif sub_opcion == "5":
            despedida()
            registrar_log("INFO", "Programa finalizado desde menú búsqueda.")
            return True

        else:
            mostrar_error("Opción inválida. Por favor ingresa 1, 2, 3, 4 o 5.")


def reporte_bajo_stock():
    """Genera un reporte de productos cuya cantidad sea igual o inferior a un límite."""
    mostrar_titulo("REPORTE DE BAJO STOCK", ancho=46)
    limite = pedir_entero("Ingrese el límite máximo de stock a consultar")

    sql = "SELECT * FROM productos WHERE cantidad <= ? ORDER BY cantidad ASC"
    productos_bajos = ejecutar_consulta(sql, (limite,), traer_datos=True)

    if len(productos_bajos) > 0:
        mostrar_aviso(f"Productos con stock igual o inferior a {limite} unidad(es):")
        mostrar_tabla(productos_bajos)
    else:
        mostrar_exito(f"NO HAY PRODUCTOS CON STOCK IGUAL O INFERIOR A {limite}")

    registrar_log("INFO", f"Reporte de bajo stock ejecutado (límite <= {limite}).")
    return menu_post_accion("MENU REPORTE BAJO STOCK")


# 8. MENÚ PRINCIPAL E INICIO DEL PROGRAMA
def mostrar_menu():
    """Imprime el menú principal con el formato clásico de tu sistema."""
    print()
    print(Fore.MAGENTA + "=" * 62)
    print(Fore.MAGENTA + Style.BRIGHT + "\t*** SISTEMA DE GESTION DE PRODUCTOS ***")
    print(Fore.MAGENTA + "=" * 62)
    print("\n1. Agregar Producto")
    print("\n2. Mostrar Productos")
    print("\n3. Actualizar Producto")
    print("\n4. Eliminar Producto")
    print("\n5. Buscar Producto")
    print("\n6. Reporte de Bajo Stock")
    print("\n0. Salir")


def main():
    """Función principal que inicializa la base de datos y controla el flujo."""
    crear_tabla()

    acciones = {
        "1": registrar_producto,
        "2": ver_productos,
        "3": actualizar_producto,
        "4": eliminar_producto,
        "5": buscar_productos,
        "6": reporte_bajo_stock,
    }

    while True:
        mostrar_menu()
        opcion = input(Fore.CYAN + "\n\nSelecciona la opción que desea realizar: ").strip()

        if opcion == "0":
            despedida()
            registrar_log("INFO", "Programa finalizado desde el menú principal.")
            break
        elif opcion in acciones:
            salir_del_sistema = acciones[opcion]()
            if salir_del_sistema:
                break
        else:
            mostrar_error("Opción inválida. Por favor, selecciona un número del 0 al 6.")


if __name__ == "__main__":
    main()
