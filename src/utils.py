import pandas as pd
import numpy as np

def diagnose_df(df: pd.DataFrame, name: str = 'DataFrame') -> pd.DataFrame:
    """
    Genera un reporte de calidad para un DataFrame.
    Retorna una tabla con métricas por columna.
    """
    report = pd.DataFrame({
        "columna": df.columns,
        "tipo": df.dtypes.values,
        "nulos": df.isnull().sum().values,
        "pct_nulos": (df.isnull().sum() / len(df) * 100).round(2).values,
        "valores_unicos": [df[c].nunique() for c in df.columns]
    })
    
    total_dups = df.duplicated().sum()
    
    print(f"=== Diagnóstico: {name} ===")
    print(f"Filas: {len(df):,} | Columnas: {df.shape[1]}")
    print(f"Filas duplicadas: {total_dups} ({total_dups/len(df)*100:.1f}%)")
    print(f"Columnas con nulos: {(df.isnull().any()).sum()}")
    
    return report

