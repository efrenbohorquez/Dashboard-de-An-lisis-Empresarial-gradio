"""
Aplicación simplificada sin Reflex para demostración
"""
import sqlite3
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import gradio as gr
from config.settings import DevelopmentSettings
from config.logger import get_logger

settings = DevelopmentSettings()
logger = get_logger(__name__)


class SimpleDataService:
    """Servicio simplificado de datos"""
    
    def __init__(self):
        self.db_path = "demo_dashboard.db"
        self.init_database()
        self.generate_sample_data()
    
    def init_database(self):
        """Inicializar base de datos SQLite simple"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Crear tabla de ventas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha DATE,
                producto TEXT,
                cantidad INTEGER,
                precio DECIMAL(10,2),
                total DECIMAL(10,2),
                region TEXT
            )
        """)
        
        conn.commit()
        conn.close()
    
    def generate_sample_data(self):
        """Generar datos de ejemplo"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Verificar si ya hay datos
        cursor.execute("SELECT COUNT(*) FROM sales")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return
        
        # Generar datos de ejemplo
        productos = ["Producto A", "Producto B", "Producto C", "Producto D"]
        regiones = ["Norte", "Sur", "Este", "Oeste"]
        
        np.random.seed(42)
        
        for _ in range(1000):
            fecha = datetime.now() - timedelta(days=np.random.randint(0, 365))
            producto = np.random.choice(productos)
            cantidad = np.random.randint(1, 100)
            precio = np.random.uniform(10, 500)
            total = cantidad * precio
            region = np.random.choice(regiones)
            
            cursor.execute("""
                INSERT INTO sales (fecha, producto, cantidad, precio, total, region)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (fecha.date(), producto, cantidad, precio, total, region))
        
        conn.commit()
        conn.close()
        logger.info("✅ Datos de ejemplo generados")
    
    def get_sales_data(self):
        """Obtener datos de ventas"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM sales", conn)
        conn.close()
        return df
    
    def get_dashboard_metrics(self):
        """Obtener métricas del dashboard"""
        df = self.get_sales_data()
        
        total_ventas = df['total'].sum()
        total_productos = df['cantidad'].sum()
        ticket_promedio = df['total'].mean()
        num_transacciones = len(df)
        
        return {
            "total_ventas": f"${total_ventas:,.2f}",
            "total_productos": f"{total_productos:,}",
            "ticket_promedio": f"${ticket_promedio:.2f}",
            "transacciones": f"{num_transacciones:,}"
        }
    
    def get_sales_by_product(self):
        """Ventas por producto"""
        df = self.get_sales_data()
        return df.groupby('producto')['total'].sum().sort_values(ascending=False)
    
    def get_sales_by_region(self):
        """Ventas por región"""
        df = self.get_sales_data()
        return df.groupby('region')['total'].sum()
    
    def predict_sales(self, days_ahead=30):
        """Predicción simple de ventas"""
        df = self.get_sales_data()
        df['fecha'] = pd.to_datetime(df['fecha'])
        
        # Agrupar por fecha
        daily_sales = df.groupby('fecha')['total'].sum().reset_index()
        daily_sales = daily_sales.sort_values('fecha')
        
        # Preparar datos para ML
        daily_sales['dia_del_ano'] = daily_sales['fecha'].dt.dayofyear
        daily_sales['dia_semana'] = daily_sales['fecha'].dt.dayofweek
        
        X = daily_sales[['dia_del_ano', 'dia_semana']]
        y = daily_sales['total']
        
        # Entrenar modelo
        X_train, _, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=42)
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        
        # Hacer predicción
        last_date = daily_sales['fecha'].max()
        future_dates = []
        predictions = []
        
        for i in range(1, days_ahead + 1):
            future_date = last_date + timedelta(days=i)
            dia_del_ano = future_date.timetuple().tm_yday
            dia_semana = future_date.weekday()
            
            prediction = model.predict([[dia_del_ano, dia_semana]])[0]
            
            future_dates.append(future_date)
            predictions.append(prediction)
        
        return pd.DataFrame({
            'fecha': future_dates,
            'prediccion': predictions
        })


class DashboardApp:
    """Aplicación principal del Dashboard"""
    
    def __init__(self):
        self.data_service = SimpleDataService()
        logger.info("🚀 Dashboard inicializado")
    
    def create_metrics_display(self):
        """Crear display de métricas"""
        metrics = self.data_service.get_dashboard_metrics()
        
        return f"""
        ## 📊 Métricas Principales
        
        **💰 Total de Ventas:** {metrics['total_ventas']}
        
        **📦 Productos Vendidos:** {metrics['total_productos']}
        
        **🎫 Ticket Promedio:** {metrics['ticket_promedio']}
        
        **🔢 Total Transacciones:** {metrics['transacciones']}
        """
    
    def create_sales_chart(self):
        """Crear gráfico de ventas por producto"""
        sales_by_product = self.data_service.get_sales_by_product()
        
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(10, 6))
        sales_by_product.plot(kind='bar')
        plt.title('Ventas por Producto')
        plt.xlabel('Producto')
        plt.ylabel('Total de Ventas ($)')
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        return plt
    
    def create_predictions_chart(self):
        """Crear gráfico de predicciones"""
        predictions = self.data_service.predict_sales(30)
        
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(12, 6))
        plt.plot(predictions['fecha'], predictions['prediccion'], marker='o')
        plt.title('Predicción de Ventas - Próximos 30 días')
        plt.xlabel('Fecha')
        plt.ylabel('Ventas Predichas ($)')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        return plt
    
    def add_new_sale(self, producto, cantidad, precio, region):
        """Agregar nueva venta"""
        try:
            cantidad = int(cantidad)
            precio = float(precio)
            total = cantidad * precio
            
            conn = sqlite3.connect(self.data_service.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO sales (fecha, producto, cantidad, precio, total, region)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (datetime.now().date(), producto, cantidad, precio, total, region))
            
            conn.commit()
            conn.close()
            
            logger.info(f"✅ Nueva venta agregada: {producto}")
            return "✅ Venta agregada exitosamente"
            
        except (ValueError, sqlite3.Error) as e:
            logger.error(f"❌ Error al agregar venta: {e}")
            return f"❌ Error: {str(e)}"
    
    def create_interface(self):
        """Crear interfaz de Gradio"""
        
        with gr.Blocks(title="Dashboard Empresarial") as interface:
            gr.Markdown("# 📊 Dashboard de Análisis Empresarial")
            gr.Markdown("**Desarrollado con Gradio y Python**")
            
            with gr.Tabs():
                # Tab Dashboard Principal
                with gr.TabItem("📊 Dashboard"):
                    with gr.Row():
                        with gr.Column():
                            metrics_display = gr.Markdown(self.create_metrics_display())
                        
                        with gr.Column():
                            refresh_btn = gr.Button("🔄 Actualizar", variant="primary")
                    
                    with gr.Row():
                        sales_plot = gr.Plot(self.create_sales_chart())
                    
                    refresh_btn.click(
                        fn=self.create_metrics_display,
                        outputs=metrics_display
                    )
                    refresh_btn.click(
                        fn=self.create_sales_chart,
                        outputs=sales_plot
                    )
                
                # Tab Predicciones
                with gr.TabItem("🔮 Predicciones"):
                    gr.Markdown("## Predicción de Ventas usando ML")
                    predictions_plot = gr.Plot(self.create_predictions_chart())
                    
                    with gr.Row():
                        predict_btn = gr.Button("🔮 Generar Nuevas Predicciones")
                    
                    predict_btn.click(
                        fn=self.create_predictions_chart,
                        outputs=predictions_plot
                    )
                
                # Tab Agregar Ventas
                with gr.TabItem("➕ Agregar Venta"):
                    gr.Markdown("## Registrar Nueva Venta")
                    
                    with gr.Row():
                        producto_input = gr.Dropdown(
                            choices=["Producto A", "Producto B", "Producto C", "Producto D"],
                            label="Producto"
                        )
                        cantidad_input = gr.Number(label="Cantidad", value=1)
                    
                    with gr.Row():
                        precio_input = gr.Number(label="Precio ($)", value=100.0)
                        region_input = gr.Dropdown(
                            choices=["Norte", "Sur", "Este", "Oeste"],
                            label="Región"
                        )
                    
                    add_btn = gr.Button("➕ Agregar Venta", variant="primary")
                    result_msg = gr.Textbox(label="Resultado", interactive=False)
                    
                    add_btn.click(
                        fn=self.add_new_sale,
                        inputs=[producto_input, cantidad_input, precio_input, region_input],
                        outputs=result_msg
                    )
        
        return interface


def main():
    """Función principal"""
    try:
        logger.info("=" * 60)
        logger.info("🚀 INICIANDO DASHBOARD EMPRESARIAL SIMPLIFICADO")
        logger.info("=" * 60)
        
        # Crear aplicación
        app = DashboardApp()
        interface = app.create_interface()
        
        logger.info(f"🌐 Iniciando en: http://{settings.HOST}:{settings.GRADIO_PORT}")
        logger.info("=" * 60)
        
        # Lanzar interfaz
        interface.launch(
            server_name=settings.HOST,
            server_port=settings.GRADIO_PORT,
            share=False,
            show_api=True
        )
        
    except Exception as e:
        logger.error(f"❌ Error crítico: {e}")
        raise


if __name__ == "__main__":
    main()