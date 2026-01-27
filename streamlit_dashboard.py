import streamlit as st
import pandas as pd
import requests
import os
import time
import plotly.express as px
from datetime import datetime
from dotenv import load_dotenv

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="ChurnInsight AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv()
RAW_API_URL = os.getenv("API_URL", "http://localhost:8080/api/v1/predict")
BASE_URL = RAW_API_URL.split("/predict")[0] 

# --- DICCIONARIO DE TRADUCCIÓN ---
FEATURE_MAP = {
    "Age": "Edad",
    "CreditScore": "Score Crediticio",
    "Balance": "Balance",
    "EstimatedSalary": "Salario",
    "Tenure": "Antigüedad",
    "NumOfProducts": "Productos",
    "SatisfactionScore": "Satisfacción",
    "IsActiveMember": "Miembro Activo",
    "HasCrCard": "Tarjeta de Crédito",
    "Complain": "Quejas Recientes",
    "Geography": "País",
    "Gender": "Género"
}

def format_feature_value(name, value):
    if name in ["IsActiveMember", "HasCrCard", "Complain"]:
        return "Sí" if str(value) == "1" or str(value).lower() == "true" else "No"
    if name in ["Balance", "EstimatedSalary"]:
        try: return f"${float(value):,.2f}"
        except: return value
    if name == "Age": return f"{value} años"
    return value

# --- ESTILOS CSS ---
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; padding-bottom: 3rem; }
    div[data-testid="stMetric"] { background-color: #1E2329; border: 1px solid #2B313A; padding: 15px; border-radius: 8px; }
    div.stButton > button { background-color: #2563EB; color: white; border: none; border-radius: 6px; padding: 8px 16px; transition: all 0.2s; }
    div.stButton > button:hover { background-color: #1D4ED8; transform: translateY(-1px); }
    .feature-tag { background-color: #374151; padding: 5px 10px; border-radius: 6px; font-size: 0.9em; margin-right: 5px; display: inline-block; margin-top: 5px; border: 1px solid #4B5563; }
</style>
""", unsafe_allow_html=True)

# --- CLIENTE API ---
def get_stats():
    try:
        res = requests.get(f"{BASE_URL}/stats", timeout=2)
        return res.json() if res.status_code == 200 else {}
    except: return {}

def get_high_risk_data():
    try:
        res = requests.get(f"{BASE_URL}/stats/high-risk?period=30&size=20", timeout=3)
        if res.status_code == 200:
            data = res.json()
            return data.get("predictions", [])
    except: pass
    return []

def get_full_history():
    try:
        res = requests.get(f"{BASE_URL}/predict/history", timeout=3)
        return res.json() if res.status_code == 200 else []
    except: return []

def post_prediction_explanation(payload):
    try:
        res = requests.post(f"{BASE_URL}/predict/with-explanation", json=payload, timeout=5)
        return res.json() if res.status_code == 200 else None
    except: return None

def upload_batch(file):
    try:
        files = {'file': (file.name, file, 'text/csv')}
        res = requests.post(f"{BASE_URL}/predict/batch", files=files, timeout=10)
        return res.json() if res.status_code == 200 else None
    except: return None

def get_batch_status(batch_id):
    try:
        res = requests.get(f"{BASE_URL}/predict/batch/{batch_id}", timeout=2)
        return res.json() if res.status_code == 200 else None
    except: return None

def get_batch_results(batch_id):
    try:
        res = requests.get(f"{BASE_URL}/predict/batch/{batch_id}/results?size=1000", timeout=5)
        return res.json() if res.status_code == 200 else None
    except: return None

# --- VISTAS ---

def view_dashboard():
    st.markdown("## 🚀 Centro de Comando")
    st.caption(f"Monitor corporativo | {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    
    # 1. KPIs Generales (Fuente: DB Real)
    stats = get_stats()
    total_db = stats.get("totalPredictions", 0)
    churn_rate_db = stats.get("churnRate", 0.0)
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Clientes Totales (DB)", total_db)
    c2.metric("Tasa de Churn Global", f"{churn_rate_db*100:.1f}%")
    c3.metric("Riesgo Promedio", f"{(stats.get('avgProbability', 0.0)*100):.1f}%")
    c4.metric("Estado API", "Online")

    st.markdown("---")

    # 2. TABLA DE ALTO RIESGO
    st.subheader("⚠️ Alertas de Alto Riesgo (Top Críticos)")
    risk_data = get_high_risk_data()
    
    if risk_data:
        df_risk = pd.DataFrame(risk_data)
        if "predictedAt" in df_risk.columns:
            df_risk["Fecha"] = df_risk["predictedAt"].astype(str).str.split("T").str[0]
        
        # CONVERSIÓN A PORCENTAJE (0-100)
        if "probability" in df_risk.columns:
            df_risk["probability"] = df_risk["probability"] * 100

        st.dataframe(
            df_risk,
            column_order=["customerId", "riskLevel", "probability", "Fecha"],
            column_config={
                "customerId": "ID Cliente",
                "riskLevel": st.column_config.TextColumn("Nivel de Riesgo"),
                "probability": st.column_config.ProgressColumn(
                    "Probabilidad de Fuga (%)", 
                    format="%.1f%%", 
                    min_value=0, 
                    max_value=100, # Escala corregida
                    width="medium"
                ),
                "Fecha": "Fecha Análisis"
            },
            hide_index=True, use_container_width=True, height=250
        )
    else:
        st.info("✅ No se han detectado clientes de alto riesgo recientemente.")

    st.markdown("---")

    # 3. GRÁFICOS (Corregidos con datos Totales)
    c_chart, c_log = st.columns([1, 1])
    
    with c_chart:
        st.subheader("📊 Distribución Global (Base de Datos)")
        # Lógica corregida: Usamos los KPIs totales, no el historial corto
        if total_db > 0:
            count_churn = int(total_db * churn_rate_db)
            count_safe = total_db - count_churn
            
            df_global = pd.DataFrame({
                "Estado": ["Riesgo (Churn)", "Seguro (No Churn)"],
                "Cantidad": [count_churn, count_safe]
            })
            
            fig = px.pie(df_global, values='Cantidad', names='Estado', color='Estado', hole=0.6,
                         color_discrete_map={'Riesgo (Churn)':'#ef4444', 'Seguro (No Churn)':'#10b981'})
            fig.update_layout(margin=dict(t=0, b=0, l=0, r=0), height=250, paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No hay datos suficientes para el gráfico global.")

    with c_log:
        st.subheader("📋 Últimos Eventos (Live)")
        history = get_full_history()
        if history:
            df_hist = pd.DataFrame(history)
            st.dataframe(df_hist, column_order=["clientId", "forecast"], hide_index=True, use_container_width=True, height=250)

def view_new_prediction():
    st.markdown("## 🔮 Análisis Individual")
    with st.container(border=True):
        c1, c2, c3 = st.columns(3)
        with c1: geo = st.selectbox("País", ["France", "Spain", "Germany"])
        with c2: gender = st.selectbox("Género", ["Male", "Female"])
        with c3: age = st.slider("Edad", 18, 92, 42)

        c4, c5, c6 = st.columns(3)
        with c4: score = st.slider("Score Crédito", 350, 850, 650)
        with c5: bal = st.number_input("Balance ($)", 0.0, step=100.0)
        with c6: sal = st.number_input("Salario ($)", 0.0, value=50000.0)

        c7, c8, c9 = st.columns([1, 1, 2])
        with c7: tenure = st.number_input("Antigüedad", 0, 10, 5)
        with c8: prod = st.number_input("Productos", 1, 4, 1)
        with c9:
            st.write("")
            act = st.checkbox("Es Activo", True)
            card = st.checkbox("Tiene Tarjeta", True)

        st.markdown("---")
        c10, c11 = st.columns([1, 1])
        with c10: satisfaction = st.slider("Nivel de Satisfacción (1-5)", 1, 5, 3)
        with c11: 
            st.write("")
            st.write("")
            complain = st.checkbox("🚩 Ha presentado Quejas", False)

    st.write("")
    col_izq, col_btn, col_der = st.columns([2, 1, 2])
    with col_btn:
        analizar = st.button("Ejecutar Análisis Avanzado", use_container_width=True)

    if analizar:
        payload = {
            "geography": geo, "gender": gender, "age": int(age), "creditScore": int(score),
            "balance": float(bal), "estimatedSalary": float(sal), "tenure": int(tenure),
            "numOfProducts": int(prod), "satisfactionScore": int(satisfaction),
            "isActiveMember": act, "hasCrCard": card, "complain": complain
        }
        
        with st.spinner("Consultando modelo..."):
            time.sleep(0.5)
            res = post_prediction_explanation(payload)
        
        if res:
            f = res.get("forecast")
            p = res.get("probability", 0) * 100
            features = res.get("top_features", [])
            
            is_risk = "Va a cancelar" in f
            bg_color = "#450a0a" if is_risk else "#064e3b"
            border_color = "#ef4444" if is_risk else "#10b981"
            title = "⚠️ RIESGO DETECTADO" if is_risk else "✅ CLIENTE SEGURO"
            
            features_html = ""
            for feat in features:
                raw_name = feat.get("name", "")
                val = format_feature_value(raw_name, feat.get("value", ""))
                friendly_name = FEATURE_MAP.get(raw_name, raw_name)
                icon = "🔺" if feat.get("impact") == "positivo" else "🔻"
                features_html += f"<span class='feature-tag'>{icon} <b>{friendly_name}</b>: {val}</span> "

            st.markdown(f"""
                <div style='background-color: {bg_color}; border-left: 5px solid {border_color}; padding: 20px; border-radius: 8px; margin-top: 15px;'>
                    <h2 style='margin:0; color: white;'>{title}</h2>
                    <h1 style='margin:10px 0; color: white; font-size: 3rem;'>{p:.1f}%</h1>
                    <p style='color: #e5e7eb;'>Probabilidad de Fuga</p>
                    <hr style='border-color: #ffffff30;'>
                    <p style='color: #9ca3af; font-size: 0.9rem; margin-bottom: 5px;'>FACTORES CLAVE:</p>
                    {features_html}
                </div>
            """, unsafe_allow_html=True)

def view_batch():
    st.markdown("## 📂 Procesamiento Masivo")
    st.caption("Suba un archivo CSV para analizar múltiples clientes simultáneamente.")
    
    if "batch_id" not in st.session_state: st.session_state.batch_id = None
    if "batch_status" not in st.session_state: st.session_state.batch_status = None

    if not st.session_state.batch_id:
        uploaded_file = st.file_uploader("Seleccionar archivo CSV", type="csv")
        col1, col2, col3 = st.columns([1,2,1])
        with col2:
            if uploaded_file and st.button("Iniciar Procesamiento Batch", type="primary", use_container_width=True):
                with st.spinner("Subiendo..."):
                    data = upload_batch(uploaded_file)
                    if data:
                        st.session_state.batch_id = data.get("batchId")
                        st.session_state.batch_status = data.get("status")
                        st.success("Subido correctamente.")
                        st.rerun()
    else:
        st.info(f"🆔 Lote: `{st.session_state.batch_id}`")
        if st.button("🔄 Actualizar Estado"):
            status_data = get_batch_status(st.session_state.batch_id)
            if status_data:
                st.session_state.batch_status = status_data.get("status")
                progress = status_data.get("progressPercentage", 0)
                st.progress(int(progress), text=f"Progreso: {progress:.1f}%")

        if st.session_state.batch_status == "COMPLETED":
            st.divider()
            results_payload = get_batch_results(st.session_state.batch_id)
            
            if results_payload and "results" in results_payload:
                items = results_payload["results"]
                flat_data = []
                churn_count = 0
                
                for item in items:
                    pred = item.get("prediction", {})
                    forecast = pred.get("forecast", "N/A")
                    is_churn = 1 if "Va a cancelar" in str(forecast) else 0
                    if is_churn: churn_count += 1
                    flat_data.append({
                        "Fila": item.get("rowNumber"),
                        "Predicción": forecast,
                        "Probabilidad": pred.get("probability") * 100, # PORCENTAJE
                        "Riesgo": pred.get("riskLevel"),
                        "Éxito": item.get("isSuccess")
                    })
                
                df_res = pd.DataFrame(flat_data)
                
                # KPIs
                k1, k2, k3 = st.columns(3)
                k1.metric("Total Procesado", len(items))
                k2.metric("Clientes en Riesgo", churn_count)
                pct = (churn_count / len(items) * 100) if len(items) > 0 else 0
                k3.metric("Tasa de Fuga Lote", f"{pct:.1f}%", delta_color="inverse")
                
                st.write("")
                
                # 3 GRÁFICOS DE BATCH
                g1, g2, g3 = st.columns(3)
                with g1:
                    st.caption("Distribución de predicciones")
                    fig1 = px.pie(df_res, names='Predicción', color='Predicción', hole=0.5,
                                  color_discrete_map={'Va a cancelar':'#ef4444', 'No va a cancelar':'#10b981'})
                    fig1.update_layout(margin=dict(t=0, b=0, l=0, r=0), height=200, showlegend=False, paper_bgcolor='rgba(0,0,0,0)')
                    st.plotly_chart(fig1, use_container_width=True)
                with g2:
                    st.caption("Niveles de Riesgo")
                    risk_counts = df_res['Riesgo'].value_counts().reset_index()
                    risk_counts.columns = ['Nivel', 'Cantidad']
                    fig2 = px.bar(risk_counts, x='Nivel', y='Cantidad', color='Nivel',
                                  color_discrete_map={'HIGH':'#ef4444', 'MEDIUM':'#f59e0b', 'LOW':'#10b981'})
                    fig2.update_layout(margin=dict(t=0, b=0, l=0, r=0), height=200, paper_bgcolor='rgba(0,0,0,0)')
                    st.plotly_chart(fig2, use_container_width=True)
                with g3:
                    st.caption("Distribucion")
                    fig3 = px.histogram(df_res, x="Probabilidad", nbins=10, color_discrete_sequence=['#3b82f6'])
                    fig3.update_layout(margin=dict(t=0, b=0, l=0, r=0), height=200, paper_bgcolor='rgba(0,0,0,0)', xaxis_title=None)
                    st.plotly_chart(fig3, use_container_width=True)

                st.dataframe(
                    df_res, use_container_width=True,
                    column_config={
                        "Probabilidad": st.column_config.ProgressColumn(
                            "Probabilidad (%)", format="%.1f%%", min_value=0, max_value=100
                        )
                    }
                )
                
                if st.button("Procesar Nuevo Archivo"):
                    st.session_state.batch_id = None
                    st.session_state.batch_status = None
                    st.rerun()

# --- MAIN ---
def main():
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/2103/2103633.png", width=80)
        st.markdown("### ChurnInsight Pro")
        menu = st.radio("Navegación", ["Dashboard", "Predicción Individual", "Predicción Masiva"], label_visibility="collapsed")
        st.markdown("---")
        with st.expander("Estado", expanded=True):
            st.caption(f"🟢 API: {BASE_URL}")
            st.caption("🟢 DB: PostgreSQL")

    if menu == "Dashboard": view_dashboard()
    elif menu == "Predicción Individual": view_new_prediction()
    elif menu == "Predicción Masiva": view_batch()

if __name__ == "__main__":
    main()