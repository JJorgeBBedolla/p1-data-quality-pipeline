import pandas as pd
import numpy as np
import os
from datetime import datetime

# Lista para almacenar el log de decisiones (los 8 pasos documentados)
log_decisiones = []

def log_step(step_name, decision, impact):
    """Registra cada decisión tomada en el proceso ETL."""
    log_decisiones.append({
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'paso': step_name,
        'decision': decision,
        'impacto': impact
    })

def clean_data(df_orders, df_items):
    """Trata valores nulos y limpia inconsistencias lógicas."""
    
    # LOG 1: Tratar nulos en order_approved_at
    antes = len(df_orders)
    df_orders = df_orders.dropna(subset=['order_approved_at'])
    log_step("Tratamiento Nulos", "Eliminación de pedidos sin fecha de aprobación", f"{antes - len(df_orders)} filas eliminadas")

    # LOG 2: Corregir nulos en entregas
    antes = len(df_orders)
    df_orders = df_orders[~((df_orders['order_status'] == 'delivered') & (df_orders['order_delivered_customer_date'].isnull()))]
    log_step("Tratamiento Nulos", "Eliminación de entregas sin fecha de recepción", f"{antes - len(df_orders)} filas eliminadas")

    # LOG 3: Corregir tipos de dato (Fechas)
    cols_fecha = ['order_purchase_timestamp', 'order_approved_at', 'order_delivered_carrier_date', 'order_delivered_customer_date']
    for col in cols_fecha:
        df_orders[col] = pd.to_datetime(df_orders[col], errors='coerce')
    log_step("Tipos de Dato", "Conversión de columnas a datetime", "Estandarización temporal completada")

    return df_orders, df_items

def detect_outliers_iqr(df, column):
    """Detecta outliers usando el rango intercuartílico (IQR)."""
    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)
    IQR = Q3 - Q1
    limite_superior = Q3 + 1.5 * IQR
    return df[df[column] <= limite_superior], limite_superior

def transform_data(df_orders, df_items):
    """Cruza los datos, trata outliers financieros y valida tiempos."""
    
    # LOG 4: Integración (Merge)
    df_master = pd.merge(df_orders, df_items, on='order_id', how='inner')
    log_step("Integración", "Inner join entre orders e items", f"Dataset inicial: {len(df_master)} filas")

    # LOG 5 y 6: Outliers Financieros (Precio y Flete)
    for col in ['price', 'freight_value']:
        antes = len(df_master)
        df_master, limite = detect_outliers_iqr(df_master, col)
        log_step("Outliers", f"Filtrado de {col} usando IQR (Límite: {limite:.2f})", f"{antes - len(df_master)} filas eliminadas")

    # LOG 7: Validación Temporal (Paso 5 del manual)
    antes = len(df_master)
    filtro_temporal = (df_master['order_delivered_customer_date'] >= df_master['order_purchase_timestamp']) | \
                      (df_master['order_delivered_customer_date'].isna())
    df_master = df_master[filtro_temporal]
    log_step("Validación Temporal", "Garantizar entrega >= compra", f"{antes - len(df_master)} filas inconsistentes eliminadas")

    return df_master

def load_data(df, output_path):
    """Guarda el archivo procesado y el log de decisiones."""
    
    # Crear directorio si no existe (evita errores de ruta)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    
    # LOG 8: Confirmación de exportación
    log_step("Exportación", "Carga de datos limpios a processed", f"Dataset final con {len(df)} filas")
    
    # Guardar el log para cumplir con la Semana 2
    df_log = pd.DataFrame(log_decisiones)
    df_log.to_csv('data/processed/etl_log.csv', index=False)
    print("✅ Pipeline completado. Log de 8 transformaciones generado correctamente.")

if __name__ == "__main__":
    # Carga de archivos
    o = pd.read_csv('data/raw/olist_orders_dataset.csv')
    i = pd.read_csv('data/raw/olist_order_items_dataset.csv')
    
    # Ejecución modular
    o_clean, i_clean = clean_data(o, i)
    df_final = transform_data(o_clean, i_clean)
    load_data(df_final, 'data/processed/master_cleaned.csv')
    