
"""Tablero de Streamlit para monitorear el riesgo de fuga (Churn)."""

import os

import pandas as pd

import streamlit as st

from dotenv import load_dotenv



# Cargar variables de entorno desde el archivo .env

load_dotenv()



# --- [INICIO] IMPORTS SOLO PARA DESARROLLO (BORRAR O COMENTAR EN PRODUCCIÓN) ---

import sqlite3

import datetime

import random

from pathlib import Path

from typing import List, Tuple

# --- [FIN] IMPORTS SOLO PARA DESARROLLO ---



# --- [IMPORTS PARA PRODUCCIÓN (DESCOMENTAR EN ORACLE CLOUD)] ---

# from sqlalchemy import create_engine

# ---------------------------------------------------------------



# --- [INICIO] CÓDIGO SOLO PARA DESARROLLO (BORRAR O COMENTAR EN PRODUCCIÓN) ---

# En desarrollo usamos SQLite local.

DB_PATH = Path("clients.db")



def init_db(db_path: Path = DB_PATH) -> None:

    """Crea y puebla la tabla clients_predictions con datos falsos para pruebas."""

   

    # Generador de fechas aleatorias en los últimos 30 días

    def random_date():

        start_date = datetime.date.today() - datetime.timedelta(days=30)

        return start_date + datetime.timedelta(days=random.randint(0, 30))



    seed_rows: List[Tuple[int, str, int, float, str]] = [

        (1001, "Ana Torres", 1, 0.91, str(random_date())),

        (1002, "Luis Pérez", 1, 0.87, str(random_date())),

        (1003, "María Gómez", 1, 0.82, str(random_date())),

        (1004, "Carlos Ruiz", 0, 0.23, str(random_date())),

        (1005, "Lucía Ramírez", 1, 0.78, str(random_date())),

        (1006, "Jorge Castillo", 0, 0.19, str(random_date())),

        (1007, "Elena Vargas", 1, 0.74, str(random_date())),

        (1008, "Sofía Núñez", 0, 0.31, str(random_date())),

        (1009, "Miguel Soto", 1, 0.69, str(random_date())),

        (1010, "Paula Medina", 1, 0.65, str(random_date())),

        (1011, "Raúl García", 0, 0.14, str(random_date())),

        (1012, "Diana Herrera", 1, 0.88, str(random_date())),

        (1013, "Fernando Ríos", 0, 0.27, str(random_date())),

        (1014, "Gabriela Silva", 1, 0.83, str(random_date())),

        (1015, "Héctor Salas", 0, 0.22, str(random_date())),

        (1016, "Isabel Mora", 1, 0.76, str(random_date())),

        (1017, "Juan Paredes", 0, 0.18, str(random_date())),

        (1018, "Karen López", 1, 0.93, str(random_date())),

        (1019, "Leonardo Díaz", 0, 0.35, str(random_date())),

        (1020, "Mónica Castro", 1, 0.81, str(random_date())),

    ]



    with sqlite3.connect(db_path) as conn:

        # En desarrollo, recreamos la tabla para asegurar que el esquema esté actualizado

        conn.execute("DROP TABLE IF EXISTS clients_predictions")

        conn.execute(

            """

            CREATE TABLE clients_predictions (

                client_id INTEGER PRIMARY KEY,

                full_name TEXT NOT NULL,

                prediction INTEGER NOT NULL,

                probability REAL NOT NULL,

                prediction_date TEXT NOT NULL

            )

            """

        )

        conn.executemany(

            "INSERT INTO clients_predictions (client_id, full_name, prediction, probability, prediction_date) VALUES (?, ?, ?, ?, ?)",

            seed_rows,

        )

        conn.commit()

# --- [FIN] CÓDIGO SOLO PARA DESARROLLO ---





def fetch_predictions() -> pd.DataFrame:

    """

    Lee las predicciones de clientes.

   

    En desarrollo: Lee de SQLite (datos falsos).

    En producción: Debe leer de PostgreSQL en Oracle Cloud (datos reales).

    """

   

    # --- [INICIO] CÓDIGO SOLO PARA DESARROLLO (BORRAR O COMENTAR EN PRODUCCIÓN) ---

    with sqlite3.connect(DB_PATH) as conn:

        df = pd.read_sql_query("SELECT * FROM clients_predictions", conn)

    # --- [FIN] CÓDIGO SOLO PARA DESARROLLO ---

   

    # --- [CÓDIGO PARA PRODUCCIÓN (DESCOMENTAR EN ORACLE CLOUD)] ---

    # Configurar variables de entorno: DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD

    # Dependencias: `pip install psycopg2-binary sqlalchemy`

    #

    # user = os.getenv('DB_USER')

    # password = os.getenv('DB_PASSWORD')

    # host = os.getenv('DB_HOST') # IP de Oracle Cloud

    # port = os.getenv('DB_PORT', '5432')

    # dbname = os.getenv('DB_NAME')

    #

    # db_url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{dbname}"

    # engine = create_engine(db_url)

    #

    # with engine.connect() as conn:

    #     df = pd.read_sql("SELECT * FROM clients_predictions", conn)

   

    return df





def process_churn_data(df: pd.DataFrame) -> Tuple[pd.DataFrame, int, float]:

    """

    Procesa el DataFrame crudo para obtener solo clientes en riesgo y KPIs.

   

    Retorna:

        - DataFrame filtrado (solo prediction=1) y ordenado.

        - Cantidad de clientes en riesgo.

        - Probabilidad promedio (0-100).

    """

    if df.empty:

        return pd.DataFrame(), 0, 0.0



    # Filtrar solo los que se van (prediction = 1)

    churn_df = (

        df[df["prediction"] == 1]

        .copy()

        .sort_values(by="probability", ascending=False)

        .reset_index(drop=True)

    )



    # Convertir probabilidad a porcentaje (0-100)

    churn_df["probability"] = churn_df["probability"] * 100

   

    # Asegurar que la fecha sea tipo datetime

    if "prediction_date" in churn_df.columns:

        churn_df["prediction_date"] = pd.to_datetime(churn_df["prediction_date"]).dt.date



    # Calcular KPIs

    churn_count = int(churn_df.shape[0])

    avg_churn_proba = float(churn_df["probability"].mean()) if churn_count > 0 else 0.0



    return churn_df, churn_count, avg_churn_proba





# --- Aplicación Streamlit (Ejecución Principal) ---

if __name__ == "__main__":

    st.set_page_config(page_title="Monitor de Clientes en Riesgo", page_icon="🚨", layout="wide")



    # --- [INICIO] CÓDIGO SOLO PARA DESARROLLO (BORRAR O COMENTAR EN PRODUCCIÓN) ---

    # Inicialización de la DB (Solo necesaria para desarrollo local con SQLite)

    if "db_initialized" not in st.session_state:

        if os.path.exists("clients.db"):

            pass # Opcional: Reiniciar db si se desea

        init_db()

        st.session_state["db_initialized"] = True

    # --- [FIN] CÓDIGO SOLO PARA DESARROLLO ---



    st.title("🚨 Monitor de Clientes en Riesgo")



    # El botón de actualizar dispara una re-ejecución y relee los datos

    action_col, _ = st.columns([1, 5])

    with action_col:

        st.button("🔄 Actualizar Datos")



    df_all = fetch_predictions()



    if df_all.empty:

        st.info("No hay datos de clientes en la base.")

        st.stop()



    # --- Filtros Sidebar ---

    st.sidebar.header("Filtros")

   

    # 1. Filtro de Fechas

    today = pd.Timestamp.now().date()

    start_date = today - pd.Timedelta(days=30)

   

    date_range = st.sidebar.date_input(

        "Rango de Fechas",

        value=(start_date, today),

        max_value=today

    )

   

    # Validar que se seleccionaron inicio y fin

    if isinstance(date_range, tuple) and len(date_range) == 2:

        start_filter, end_filter = date_range

        # Filtrar el DataFrame original antes de procesar

        if "prediction_date" in df_all.columns:

            # Convertir a datetime para comparar

            df_all["prediction_date_dt"] = pd.to_datetime(df_all["prediction_date"]).dt.date

            df_all = df_all[

                (df_all["prediction_date_dt"] >= start_filter) &

                (df_all["prediction_date_dt"] <= end_filter)

            ].drop(columns=["prediction_date_dt"])



    # 2. Paginación

    rows_per_page = st.sidebar.selectbox("Clientes por página", [10, 50, 100], index=0)



    # Procesar datos usando la lógica de negocio extraída (para facilitar testing)

    churn_df, churn_count, avg_churn_proba = process_churn_data(df_all)



    kpi_col1, kpi_col2 = st.columns(2)

    kpi_col1.metric("Total de Clientes en Riesgo", f"{churn_count}")

    kpi_col2.metric("Probabilidad Promedio de Fuga", f"{avg_churn_proba:.2f}%")



    if churn_df.empty:

        st.success("Sin clientes en riesgo en este momento.")

    else:

        st.subheader("Clientes en Riesgo (ordenados por probabilidad)")

       

        # Lógica de Paginación

        total_pages = (len(churn_df) - 1) // rows_per_page + 1

        page = st.number_input("Página", min_value=1, max_value=total_pages, step=1)

       

        start_idx = (page - 1) * rows_per_page

        end_idx = start_idx + rows_per_page

       

        st.dataframe(

            churn_df.iloc[start_idx:end_idx],

            use_container_width=True,

            column_config={

                "client_id": st.column_config.Column("ID Cliente"),

                "full_name": st.column_config.Column("Nombre"),

                "prediction": st.column_config.Column("Predicción"),

                "prediction_date": st.column_config.DateColumn("Fecha Predicción", format="DD/MM/YYYY"),

                "probability": st.column_config.ProgressColumn(

                    "Probabilidad de Fuga",

                    format="%.2f%%",

                    min_value=0,

                    max_value=100,

                ),

            },

            hide_index=True,

            height=480,

        )

        st.caption(f"Mostrando {min(end_idx, len(churn_df))} de {len(churn_df)} registros | Página {page} de {total_pages}")