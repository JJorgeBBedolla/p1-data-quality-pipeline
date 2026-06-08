# 📊 Olist E-commerce: Pipeline ETL y Auditoría de Calidad de Datos

## 🎯 El Problema de Negocio
Los modelos de Machine Learning y los Dashboards de Inteligencia de Negocios (BI) son tan buenos como los datos que consumen. El objetivo de este proyecto es construir un pipeline de datos (ETL) automatizado para auditar, limpiar y unificar los registros históricos de ventas del e-commerce brasileño Olist, transformando datos crudos con anomalías financieras y logísticas en un activo de grado institucional listo para el análisis.

## 🗄️ El Dataset
Se utilizó el **Olist Brazilian E-commerce Public Dataset**. Específicamente, se integraron los flujos de órdenes (`olist_orders_dataset.csv`) y los detalles financieros de los artículos (`olist_order_items_dataset.csv`), procesando un volumen inicial de más de **112,000 transacciones**.

## 💡 Hallazgos Críticos y Limpieza (Métricas Clave)
Durante el peritaje y la ejecución del pipeline modular en Python, se corrigieron las siguientes fallas estructurales:
* **Outliers Financieros (Fat Fingers):** Se detectaron precios absurdos (hasta $6,735 USD). Se aplicó un filtro estadístico de Rango Intercuartílico (IQR), eliminando 8,424 filas anómalas de precio (tope max: $277.40) y 9,556 de fletes (tope max: $30.41).
* **Fugas Logísticas:** El **3.6% de los pedidos** presentaban un costo de envío superior al valor del producto mismo, representando un riesgo de abandono de carrito.
* **Coherencia Temporal:** Se purgaron inconsistencias lógicas (ej. fechas de entrega previas a la compra o nulos críticos en SLA), logrando un dataset final de **94,647 registros con un 100% de integridad temporal y financiera.**

## ⚙️ Cómo ejecutar este proyecto

1. **Clonar el repositorio y preparar el entorno:**
   ```bash
   git clone <URL_DE_TU_REPO>
   cd p1-data-quality-pipeline
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   pip install -r requirements.txt