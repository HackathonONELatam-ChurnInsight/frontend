import pandas as pd
import pytest
from streamlit_dashboard import process_churn_data

def test_process_churn_data_basic():
    """Prueba el filtrado correcto de clientes con prediction=1 y sus cálculos."""
    data = {
        "client_id": [1, 2, 3, 4],
        "full_name": ["A", "B", "C", "D"],
        "prediction": [1, 0, 1, 0],       # 2 churns, 2 no churns
        "probability": [0.8, 0.2, 0.9, 0.1]
    }
    df = pd.DataFrame(data)
    
    churn_df, count, avg_proba = process_churn_data(df)
    
    # Debe haber 2 clientes en riesgo
    assert count == 2
    assert len(churn_df) == 2
    
    # El orden debe ser descendente por probabilidad (0.9 primero, luego 0.8)
    assert churn_df.iloc[0]["probability"] == 90.0
    assert churn_df.iloc[1]["probability"] == 80.0
    
    # Validar conversión a porcentaje (0.9 -> 90.0)
    assert avg_proba == 85.0  # (90 + 80) / 2

def test_process_churn_data_empty():
    """Prueba el comportamiento con un DataFrame vacío."""
    df = pd.DataFrame(columns=["client_id", "full_name", "prediction", "probability"])
    churn_df, count, avg_proba = process_churn_data(df)
    
    assert churn_df.empty
    assert count == 0
    assert avg_proba == 0.0

def test_process_churn_data_no_churn():
    """Prueba cuando hay datos pero ninguno es churn (todos prediction=0)."""
    data = {
        "prediction": [0, 0, 0],
        "probability": [0.1, 0.2, 0.3]
    }
    df = pd.DataFrame(data)
    
    churn_df, count, avg_proba = process_churn_data(df)
    
    assert churn_df.empty
    assert count == 0
    assert avg_proba == 0.0
