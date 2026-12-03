import random
import statistics
import time

import pandas as pd
import streamlit as st
from faker import Faker


st.set_page_config(page_title="KMMG Analytics", page_icon="📊", layout="wide")


def quick_sort(datos):
    arr = datos.copy()
    pila = [(0, len(arr) - 1)]

    while pila:
        inicio, fin = pila.pop()

        if inicio >= fin:
            continue

        pivote = arr[(inicio + fin) // 2]
        i, j = inicio, fin

        while i <= j:
            while arr[i] < pivote:
                i += 1
            while arr[j] > pivote:
                j -= 1

            if i <= j:
                arr[i], arr[j] = arr[j], arr[i]
                i += 1
                j -= 1

        if inicio < j:
            pila.append((inicio, j))
        if i < fin:
            pila.append((i, fin))

    return arr


def merge_sort(datos):
    arr = datos.copy()
    tamaño = 1

    while tamaño < len(arr):
        resultado = []

        for inicio in range(0, len(arr), tamaño * 2):
            mitad = min(inicio + tamaño, len(arr))
            fin = min(inicio + tamaño * 2, len(arr))

            izquierda = arr[inicio:mitad]
            derecha = arr[mitad:fin]

            i = 0
            j = 0

            while i < len(izquierda) and j < len(derecha):
                if izquierda[i] <= derecha[j]:
                    resultado.append(izquierda[i])
                    i += 1
                else:
                    resultado.append(derecha[j])
                    j += 1

            resultado.extend(izquierda[i:])
            resultado.extend(derecha[j:])

        arr = resultado
        tamaño *= 2

    return arr


def heap_sort(datos):
    arr = datos.copy()
    n = len(arr)

    def ajustar(tamaño, raiz):
        while True:
            mayor = raiz
            izquierda = 2 * raiz + 1
            derecha = 2 * raiz + 2

            if izquierda < tamaño and arr[izquierda] > arr[mayor]:
                mayor = izquierda

            if derecha < tamaño and arr[derecha] > arr[mayor]:
                mayor = derecha

            if mayor == raiz:
                break

            arr[raiz], arr[mayor] = arr[mayor], arr[raiz]
            raiz = mayor

    for i in range(n // 2 - 1, -1, -1):
        ajustar(n, i)

    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        ajustar(i, 0)

    return arr


@st.cache_data
def crear_datos(cantidad, region, errores):
    Faker.seed(2026)
    fake = Faker(region)
    random.seed(2026)

    registros = []

    for i in range(cantidad):
        registros.append({
            "ID": i + 1,
            "Nombre": fake.name(),
            "Correo": fake.email(),
            "Edad": random.randint(18, 65),
            "Ciudad": fake.city()
        })

    if errores and cantidad >= 2:
        registros[0]["Nombre"] = ""
        registros[1]["Correo"] = "correo_invalido"

    df = pd.DataFrame(registros)
    df["Nombre válido"] = df["Nombre"].astype(str).str.strip().ne("")
    df["Correo válido"] = df["Correo"].astype(str).str.match(
        r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    )
    df["Estado"] = (
        df["Nombre válido"] & df["Correo válido"]
    ).map({True: "Aprobado", False: "Rechazado"})

    return df


st.title("KMMG Analytics")

pestanas = st.tabs(["Datos", "Ordenamiento"])

with pestanas[0]:
    cantidad = st.slider("Cantidad de registros", 5, 5000, 100, 5)
    region = st.selectbox(
        "Región",
        ["Colombia", "España", "Estados Unidos"]
    )
    regiones = {
        "Colombia": "es_CO",
        "España": "es_ES",
        "Estados Unidos": "en_US"
    }
    errores = st.checkbox("Incluir errores", value=True)

    if st.button("Generar datos"):
        st.session_state["datos"] = crear_datos(
            cantidad, regiones[region], errores
        )

    if "datos" in st.session_state:
        df = st.session_state["datos"]

        aprobados = (df["Estado"] == "Aprobado").sum()
        rechazados = (df["Estado"] == "Rechazado").sum()

        col1, col2, col3 = st.columns(3)
        col1.metric("Registros", len(df))
        col2.metric("Aprobados", int(aprobados))
        col3.metric("Rechazados", int(rechazados))

        st.bar_chart(df["Estado"].value_counts())
        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Descargar CSV",
            df.to_csv(index=False).encode("utf-8-sig"),
            "datos_kmmg.csv",
            "text/csv"
        )

with pestanas[1]:
    st.subheader("Comparación de algoritmos")

    if st.button("Ejecutar pruebas"):
        tamaños = [
            1000, 2000, 3000, 4000, 5000,
            6000, 7000, 8000, 9000, 10000
        ]

        algoritmos = {
            "Quick Sort": quick_sort,
            "Merge Sort": merge_sort,
            "Heap Sort": heap_sort
        }

        resultados = []
        progreso = st.progress(0)

        for posicion, cantidad in enumerate(tamaños):
            generador = random.Random(cantidad)
            datos = [
                generador.randint(0, 1000000)
                for _ in range(cantidad)
            ]

            fila = {"Cantidad de datos": cantidad}
            esperado = sorted(datos)

            for nombre, algoritmo in algoritmos.items():
                tiempos = []

                for _ in range(3):
                    inicio = time.perf_counter()
                    ordenados = algoritmo(datos)
                    final = time.perf_counter()

                    if ordenados != esperado:
                        st.error("Se presentó un error al ordenar los datos.")
                        st.stop()

                    tiempos.append((final - inicio) * 1000)

                fila[nombre] = statistics.median(tiempos)

            resultados.append(fila)
            progreso.progress((posicion + 1) / len(tamaños))

        st.session_state["resultados"] = pd.DataFrame(resultados)

    if "resultados" in st.session_state:
        tabla = st.session_state["resultados"]

        st.line_chart(
            tabla.set_index("Cantidad de datos"),
            x_label="Cantidad de datos",
            y_label="Tiempo (milisegundos)",
            height=450
        )

        st.dataframe(tabla, use_container_width=True)

        st.download_button(
            "Descargar resultados",
            tabla.to_csv(index=False).encode("utf-8-sig"),
            "resultados_ordenamiento.csv",
            "text/csv"
        )
