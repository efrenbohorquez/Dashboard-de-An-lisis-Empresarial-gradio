"""
Aplicación de Dashboard corregida y optimizada
"""
import sqlite3
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import gradio as gr
import matplotlib.pyplot as plt
from config.settings import DevelopmentSettings
from config.logger import get_logger

settings = DevelopmentSettings()
logger = get_logger(__name__)


class OptimizedDashboard:
    """Dashboard optimizado y corregido"""
    
    def __init__(self):
        self.db_path = "demo_dashboard.db"
        self.init_database()
        self.generate_sample_data()
        logger.info("✅ Dashboard inicializado correctamente")
    
    def init_database(self):
        """Inicializar base de datos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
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
        """Generar datos de muestra"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM sales")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return
        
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
    
    def get_metrics(self):
        """Obtener métricas principales"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM sales", conn)
        conn.close()
        
        total_ventas = df['total'].sum()
        total_productos = df['cantidad'].sum()
        ticket_promedio = df['total'].mean()
        num_transacciones = len(df)
        
        return f"""
        ## 📊 Dashboard Empresarial - Métricas en Tiempo Real
        
        | Métrica | Valor |
        |---------|-------|
        | 💰 **Total Ventas** | ${total_ventas:,.2f} |
        | 📦 **Productos Vendidos** | {total_productos:,} |
        | 🎫 **Ticket Promedio** | ${ticket_promedio:.2f} |
        | 🔢 **Total Transacciones** | {num_transacciones:,} |
        
        ---
        *Última actualización: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
        """
    
    def create_sales_chart(self):
        """Crear gráfico de ventas por producto"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM sales", conn)
        conn.close()
        
        sales_by_product = df.groupby('producto')['total'].sum().sort_values(ascending=True)
        
        plt.figure(figsize=(10, 6))
        ax = sales_by_product.plot(kind='barh', color='steelblue', alpha=0.8)
        plt.title('Ventas por Producto', fontsize=16, fontweight='bold')
        plt.xlabel('Total de Ventas ($)', fontsize=12)
        plt.ylabel('Producto', fontsize=12)
        
        # Agregar valores a las barras
        for i, v in enumerate(sales_by_product.values):
            ax.text(v + max(sales_by_product.values) * 0.01, i, f'${v:,.0f}', 
                   va='center', fontweight='bold')
        
        plt.tight_layout()
        return plt
    
    def create_region_chart(self):
        """Crear gráfico de ventas por región"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM sales", conn)
        conn.close()
        
        sales_by_region = df.groupby('region')['total'].sum()
        
        plt.figure(figsize=(8, 8))
        plt.pie(sales_by_region.values, labels=sales_by_region.index, autopct='%1.1f%%',
                startangle=90, colors=['#ff9999', '#66b3ff', '#99ff99', '#ffcc99'])
        plt.title('Distribución de Ventas por Región', fontsize=16, fontweight='bold')
        plt.axis('equal')
        return plt
    
    def predict_sales(self):
        """Crear predicciones de ventas"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM sales", conn)
        conn.close()
        
        df['fecha'] = pd.to_datetime(df['fecha'])
        daily_sales = df.groupby('fecha')['total'].sum().reset_index()
        daily_sales = daily_sales.sort_values('fecha')
        
        daily_sales['dia_del_ano'] = daily_sales['fecha'].dt.dayofyear
        daily_sales['dia_semana'] = daily_sales['fecha'].dt.dayofweek
        
        X = daily_sales[['dia_del_ano', 'dia_semana']]
        y = daily_sales['total']
        
        X_train, _, y_train, _ = train_test_split(X, y, test_size=0.2, random_state=42)
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        
        # Generar predicciones para los próximos 30 días
        last_date = daily_sales['fecha'].max()
        future_dates = []
        predictions = []
        
        for i in range(1, 31):
            future_date = last_date + timedelta(days=i)
            dia_del_ano = future_date.timetuple().tm_yday
            dia_semana = future_date.weekday()
            
            prediction = model.predict([[dia_del_ano, dia_semana]])[0]
            future_dates.append(future_date)
            predictions.append(prediction)
        
        plt.figure(figsize=(12, 6))
        plt.plot(future_dates, predictions, marker='o', linewidth=2, markersize=4, color='green')
        plt.title('Predicción de Ventas - Próximos 30 días', fontsize=16, fontweight='bold')
        plt.xlabel('Fecha', fontsize=12)
        plt.ylabel('Ventas Predichas ($)', fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        return plt
    
    def add_sale(self, producto, cantidad, precio, region):
        """Agregar nueva venta"""
        try:
            if not all([producto, cantidad, precio, region]):
                return "❌ Error: Todos los campos son obligatorios"
            
            cantidad = int(cantidad)
            precio = float(precio)
            
            if cantidad <= 0 or precio <= 0:
                return "❌ Error: Cantidad y precio deben ser mayores a 0"
            
            total = cantidad * precio
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO sales (fecha, producto, cantidad, precio, total, region)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (datetime.now().date(), producto, cantidad, precio, total, region))
            
            conn.commit()
            conn.close()
            
            return f"✅ Venta agregada: {producto} - ${total:.2f}"
            
        except (ValueError, TypeError) as e:
            return f"❌ Error de validación: {str(e)}"
        except sqlite3.Error as e:
            return f"❌ Error de base de datos: {str(e)}"


def create_dashboard_interface():
    """Crear interfaz principal del dashboard"""
    dashboard = OptimizedDashboard()
    
    with gr.Blocks(title="Dashboard Empresarial Optimizado") as interface:
        gr.Markdown("# 📊 Dashboard de Análisis Empresarial")
        gr.Markdown("*Desarrollado con Gradio + Python + SQLite + Machine Learning*")
        
        with gr.Tab("📊 Dashboard Principal"):
            # Métricas principales
            metrics_display = gr.Markdown(dashboard.get_metrics())
            
            with gr.Row():
                refresh_metrics_btn = gr.Button("🔄 Actualizar Métricas", variant="primary")
            
            # Gráficos principales
            with gr.Row():
                with gr.Column():
                    sales_chart = gr.Plot(label="Ventas por Producto")
                with gr.Column():
                    region_chart = gr.Plot(label="Ventas por Región")
            
            with gr.Row():
                refresh_charts_btn = gr.Button("📈 Actualizar Gráficos", variant="secondary")
        
        with gr.Tab("🔮 Predicciones ML"):
            gr.Markdown("## Predicción de Ventas usando Random Forest")
            predictions_plot = gr.Plot(label="Predicciones de Ventas")
            
            with gr.Row():
                generate_predictions_btn = gr.Button("🤖 Generar Predicciones", variant="primary")
        
        with gr.Tab("➕ Nueva Venta"):
            gr.Markdown("## Registrar Nueva Transacción")
            
            with gr.Row():
                with gr.Column():
                    producto_input = gr.Dropdown(
                        choices=["Producto A", "Producto B", "Producto C", "Producto D"],
                        label="Producto",
                        value="Producto A"
                    )
                    cantidad_input = gr.Number(label="Cantidad", value=1, minimum=1)
                
                with gr.Column():
                    precio_input = gr.Number(label="Precio ($)", value=100.0, minimum=0.01)
                    region_input = gr.Dropdown(
                        choices=["Norte", "Sur", "Este", "Oeste"],
                        label="Región",
                        value="Norte"
                    )
            
            add_sale_btn = gr.Button("💾 Registrar Venta", variant="primary")
            sale_result = gr.Textbox(label="Resultado", interactive=False)
        
        # Event handlers
        refresh_metrics_btn.click(
            fn=dashboard.get_metrics,
            outputs=[metrics_display]
        )
        
        refresh_charts_btn.click(
            fn=dashboard.create_sales_chart,
            outputs=[sales_chart]
        ).then(
            fn=dashboard.create_region_chart,
            outputs=[region_chart]
        )
        
        generate_predictions_btn.click(
            fn=dashboard.predict_sales,
            outputs=[predictions_plot]
        )
        
        add_sale_btn.click(
            fn=dashboard.add_sale,
            inputs=[producto_input, cantidad_input, precio_input, region_input],
            outputs=[sale_result]
        )
        
        # Cargar datos iniciales
        interface.load(
            fn=dashboard.create_sales_chart,
            outputs=[sales_chart]
        ).then(
            fn=dashboard.create_region_chart,
            outputs=[region_chart]
        ).then(
            fn=dashboard.predict_sales,
            outputs=[predictions_plot]
        )
    
    return interface


def main():
    """Función principal optimizada"""
    try:
        logger.info("=" * 60)
        logger.info("🚀 DASHBOARD EMPRESARIAL OPTIMIZADO")
        logger.info("=" * 60)
        logger.info("🔧 Versión: Corregida y Optimizada")
        logger.info("🌐 Puerto: 7860")
        logger.info("=" * 60)
        
        # Crear y lanzar interfaz
        interface = create_dashboard_interface()
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=7860,
            share=False,
            show_api=False,
            quiet=False
        )
        
    except KeyboardInterrupt:
        logger.info("🛑 Aplicación interrumpida por el usuario")
    except (RuntimeError, OSError) as e:
        logger.error(f"❌ Error al iniciar: {e}")


if __name__ == "__main__":
    main()