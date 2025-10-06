"""
Aplicación principal con Gradio
"""
import gradio as gr
import asyncio
from datetime import datetime
from typing import Dict, List, Any, Tuple
from config.settings import settings
from config.logger import get_logger
from .components import ChartComponents, UIComponents, FormComponents
from .controllers import ui_controller, dashboard_controller

logger = get_logger(__name__)

# Variables globales para el estado de la aplicación
current_dashboard_data = {}
current_user_data = {}


def login_handler(username: str) -> Tuple[str, bool, bool]:
    """Manejar login de usuario"""
    try:
        if not username.strip():
            return "Por favor ingrese un nombre de usuario", False, False
        
        # Simular autenticación exitosa (en implementación real usar el backend)
        dashboard_controller._current_user = {"username": username}
        logger.info(f"Usuario conectado: {username}")
        
        return f"✅ Bienvenido, {username}!", True, False
        
    except Exception as e:
        logger.error(f"Error en login: {e}")
        return f"❌ Error: {str(e)}", False, False


def logout_handler() -> Tuple[str, bool, bool]:
    """Manejar logout de usuario"""
    try:
        message = dashboard_controller.logout_user()
        logger.info("Usuario desconectado")
        return f"✅ {message}", False, True
        
    except Exception as e:
        logger.error(f"Error en logout: {e}")
        return f"❌ Error: {str(e)}", False, True


async def load_dashboard_data() -> Dict[str, Any]:
    """Cargar datos del dashboard"""
    global current_dashboard_data
    
    try:
        # Datos simulados para demo
        current_dashboard_data = {
            "total_sales": 125000.50,
            "total_transactions": 245,
            "avg_transaction": 510.20,
            "monthly_growth": 15.3,
            "top_products": [
                {"product": "Laptop Dell XPS", "revenue": 35000, "count": 25},
                {"product": "iPhone 15", "revenue": 28000, "count": 40},
                {"product": "Monitor 4K", "revenue": 18000, "count": 30},
                {"product": "Teclado Gaming", "revenue": 12000, "count": 60},
                {"product": "Mouse Inalámbrico", "revenue": 8000, "count": 80}
            ],
            "sales_by_region": [
                {"region": "Norte", "revenue": 45000},
                {"region": "Sur", "revenue": 35000},
                {"region": "Este", "revenue": 25000},
                {"region": "Oeste", "revenue": 15000},
                {"region": "Centro", "revenue": 5000}
            ],
            "monthly_trends": [
                {"month": "2024-07", "revenue": 95000, "transactions": 180},
                {"month": "2024-08", "revenue": 108000, "transactions": 210},
                {"month": "2024-09", "revenue": 125000, "transactions": 245}
            ],
            "recent_sales": [
                {"product": "Laptop Dell", "amount": 1200, "user": "Juan Pérez", "date": "2024-10-01"},
                {"product": "iPhone 15", "amount": 800, "user": "María García", "date": "2024-10-01"},
                {"product": "Monitor", "amount": 350, "user": "Carlos López", "date": "2024-09-30"}
            ]
        }
        
        return current_dashboard_data
        
    except Exception as e:
        logger.error(f"Error al cargar datos: {e}")
        return {}


def refresh_dashboard() -> Tuple[str, Dict, Any, Any, Any]:
    """Refrescar dashboard completo"""
    try:
        # Simular carga de datos
        data = asyncio.run(load_dashboard_data())
        
        # Crear gráficos
        trend_chart = ChartComponents.create_sales_trend_chart(data.get("monthly_trends", []))
        region_chart = ChartComponents.create_regional_sales_chart(data.get("sales_by_region", []))
        products_chart = ChartComponents.create_top_products_chart(data.get("top_products", []))
        
        # Tabla de ventas recientes
        recent_sales_df = gr.Dataframe(
            value=data.get("recent_sales", []),
            headers=["Producto", "Monto", "Usuario", "Fecha"],
            label="Ventas Recientes"
        )
        
        update_time = datetime.now().strftime("%H:%M:%S")
        
        return (
            f"✅ Dashboard actualizado a las {update_time}",
            data,
            trend_chart,
            region_chart,
            products_chart
        )
        
    except Exception as e:
        logger.error(f"Error al refrescar dashboard: {e}")
        return (
            f"❌ Error al actualizar: {str(e)}",
            {},
            ChartComponents.create_sales_trend_chart([]),
            ChartComponents.create_regional_sales_chart([]),
            ChartComponents.create_top_products_chart([])
        )


def create_sale(user_id: int, product: str, quantity: int, price: float, region: str, category: str) -> Tuple[str, Any, Any, Any]:
    """Crear nueva venta"""
    try:
        if not all([user_id, product, quantity > 0, price > 0, region, category]):
            return "❌ Todos los campos son requeridos y deben ser válidos", None, None, None
        
        # Simular creación de venta
        total_amount = quantity * price
        logger.info(f"Venta creada: {product} - ${total_amount}")
        
        # Actualizar dashboard
        _, data, trend_chart, region_chart, products_chart = refresh_dashboard()
        
        return (
            f"✅ Venta registrada: {product} (${total_amount:,.2f})",
            trend_chart,
            region_chart,
            products_chart
        )
        
    except Exception as e:
        logger.error(f"Error al crear venta: {e}")
        return f"❌ Error: {str(e)}", None, None, None


def generate_prediction(periods: int) -> Tuple[str, Any]:
    """Generar predicción de ventas"""
    try:
        if periods < 7 or periods > 365:
            return "❌ Los períodos deben estar entre 7 y 365", None
        
        # Simular datos históricos y predicción
        import numpy as np
        
        historical = np.random.normal(1000, 200, 60).tolist()  # 60 días históricos
        
        # Predicción simple con tendencia alcista
        base_value = historical[-1]
        predictions = []
        for i in range(periods):
            # Agregar tendencia y ruido
            trend = i * 5  # Tendencia alcista
            noise = np.random.normal(0, 50)
            pred_value = base_value + trend + noise
            predictions.append(max(0, pred_value))
        
        # Intervalos de confianza simulados
        confidence_intervals = [
            [pred * 0.8, pred * 1.2] for pred in predictions
        ]
        
        # Crear gráfico
        chart = ChartComponents.create_prediction_chart(
            historical[-30:],  # Últimos 30 días históricos
            predictions,
            confidence_intervals
        )
        
        return f"✅ Predicción generada para {periods} períodos", chart
        
    except Exception as e:
        logger.error(f"Error al generar predicción: {e}")
        return f"❌ Error: {str(e)}", None


def create_gradio_interface():
    """Crear interfaz principal de Gradio"""
    
    # Tema personalizado
    theme = gr.themes.Soft(
        primary_hue="blue",
        secondary_hue="orange",
        neutral_hue="gray",
        font=[gr.themes.GoogleFont("Inter"), "sans-serif"]
    )
    
    with gr.Blocks(
        theme=theme,
        title="Dashboard Empresarial",
        css="""
        .gradient-bg {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .metric-card {
            background: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin: 8px;
        }
        .status-message {
            padding: 12px;
            border-radius: 8px;
            margin: 8px 0;
        }
        """,
        head="""
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>📊</text></svg>">
        """
    ) as app:
        
        # Header
        gr.HTML("""
        <div class="gradient-bg" style="padding: 20px; text-align: center; color: white; margin-bottom: 20px;">
            <h1 style="margin: 0; font-size: 2.5rem; font-weight: 700;">📊 Dashboard Empresarial</h1>
            <p style="margin: 10px 0 0 0; font-size: 1.1rem; opacity: 0.9;">Análisis de ventas y predicciones con IA</p>
        </div>
        """)
        
        # Estado de autenticación
        authenticated_state = gr.State(False)
        login_visible = gr.State(True)
        
        # Sección de login
        with gr.Row(visible=True) as login_section:
            with gr.Column(scale=1):
                pass
            with gr.Column(scale=2):
                gr.HTML("<h3 style='text-align: center; color: #333;'>🔐 Iniciar Sesión</h3>")
                username_input = gr.Textbox(
                    label="Nombre de Usuario",
                    placeholder="Ingrese su nombre de usuario",
                    elem_id="username"
                )
                with gr.Row():
                    login_btn = gr.Button("Iniciar Sesión", variant="primary", scale=2)
                    gr.HTML("<small style='color: #666; padding: 10px;'>Demo: use cualquier nombre</small>", scale=1)
                
                login_status = gr.HTML("")
            with gr.Column(scale=1):
                pass
        
        # Dashboard principal
        with gr.Row(visible=False) as dashboard_section:
            with gr.Column():
                
                # Barra superior con usuario y logout
                with gr.Row():
                    user_info = gr.HTML("👤 Usuario: No autenticado")
                    refresh_btn = gr.Button("🔄 Actualizar", size="sm")
                    logout_btn = gr.Button("🚪 Salir", size="sm", variant="secondary")
                
                # Mensajes de estado
                status_message = gr.HTML("")
                
                # Pestañas principales
                with gr.Tabs() as tabs:
                    
                    # Dashboard Overview
                    with gr.Tab("📊 Dashboard", id="dashboard"):
                        
                        # KPIs principales
                        with gr.Row():
                            with gr.Column():
                                total_sales_card = UIComponents.create_metric_card("Ventas Totales", "$125,000")
                            with gr.Column():
                                transactions_card = UIComponents.create_metric_card("Transacciones", "245")
                            with gr.Column():
                                avg_card = UIComponents.create_metric_card("Promedio", "$510")
                            with gr.Column():
                                growth_card = UIComponents.create_metric_card("Crecimiento", "15.3%")
                        
                        # Gráficos principales
                        with gr.Row():
                            with gr.Column():
                                trend_chart = gr.Plot(label="Tendencias de Ventas")
                                region_chart = gr.Plot(label="Ventas por Región")
                            with gr.Column():
                                products_chart = gr.Plot(label="Top Productos")
                        
                        # Tabla de datos recientes
                        recent_data = gr.Dataframe(
                            label="Ventas Recientes",
                            headers=["Producto", "Monto", "Usuario", "Fecha"],
                            interactive=False
                        )
                    
                    # Registro de Ventas
                    with gr.Tab("💰 Nueva Venta", id="sales"):
                        gr.HTML("<h3>Registrar Nueva Venta</h3>")
                        
                        with gr.Row():
                            with gr.Column():
                                sale_user = gr.Dropdown(
                                    label="Usuario",
                                    choices=[(1, "Juan Pérez"), (2, "María García"), (3, "Carlos López")],
                                    value=1
                                )
                                sale_product = gr.Textbox(label="Producto", placeholder="Ej: Laptop Dell XPS")
                                sale_quantity = gr.Number(label="Cantidad", value=1, minimum=1)
                            
                            with gr.Column():
                                sale_price = gr.Number(label="Precio Unitario ($)", value=0, minimum=0.01)
                                sale_region = gr.Dropdown(
                                    label="Región",
                                    choices=["Norte", "Sur", "Este", "Oeste", "Centro"]
                                )
                                sale_category = gr.Dropdown(
                                    label="Categoría",
                                    choices=["Electrónicos", "Computadoras", "Accesorios", "Móviles"]
                                )
                        
                        create_sale_btn = gr.Button("💾 Registrar Venta", variant="primary")
                        sale_status = gr.HTML("")
                    
                    # Predicciones
                    with gr.Tab("🔮 Predicciones", id="predictions"):
                        gr.HTML("<h3>Predicciones de Ventas con IA</h3>")
                        
                        with gr.Row():
                            with gr.Column(scale=1):
                                periods_input = gr.Slider(
                                    label="Períodos a Predecir (días)",
                                    minimum=7,
                                    maximum=365,
                                    value=30,
                                    step=1
                                )
                                predict_btn = gr.Button("🚀 Generar Predicción", variant="primary")
                                prediction_status = gr.HTML("")
                            
                            with gr.Column(scale=3):
                                prediction_chart = gr.Plot(label="Predicción de Ventas")
                    
                    # Configuración
                    with gr.Tab("⚙️ Configuración", id="settings"):
                        gr.HTML("<h3>Configuración del Sistema</h3>")
                        
                        with gr.Row():
                            with gr.Column():
                                gr.HTML(f"""
                                <div style="padding: 20px; background: #f8f9fa; border-radius: 8px;">
                                    <h4>Información del Sistema</h4>
                                    <p><strong>Versión:</strong> 1.0.0</p>
                                    <p><strong>Backend:</strong> Reflex (Puerto {settings.PORT})</p>
                                    <p><strong>Frontend:</strong> Gradio (Puerto {settings.GRADIO_PORT})</p>
                                    <p><strong>Base de datos:</strong> SQLite</p>
                                    <p><strong>Estado:</strong> ✅ Operativo</p>
                                </div>
                                """)
                            
                            with gr.Column():
                                gr.HTML("""
                                <div style="padding: 20px; background: #e3f2fd; border-radius: 8px;">
                                    <h4>Funcionalidades</h4>
                                    <ul style="margin: 10px 0;">
                                        <li>✅ Dashboard en tiempo real</li>
                                        <li>✅ Registro de ventas</li>
                                        <li>✅ Predicciones con ML</li>
                                        <li>✅ Análisis por región</li>
                                        <li>✅ Top productos</li>
                                        <li>✅ Exportación de datos</li>
                                    </ul>
                                </div>
                                """)
        
        # Event handlers
        
        # Login
        login_btn.click(
            fn=login_handler,
            inputs=[username_input],
            outputs=[login_status, authenticated_state, login_visible]
        ).then(
            fn=lambda auth: gr.update(visible=not auth),
            inputs=[authenticated_state],
            outputs=[login_section]
        ).then(
            fn=lambda auth: gr.update(visible=auth),
            inputs=[authenticated_state],
            outputs=[dashboard_section]
        ).then(
            fn=lambda username: f"👤 Usuario: {username}",
            inputs=[username_input],
            outputs=[user_info]
        )
        
        # Logout
        logout_btn.click(
            fn=logout_handler,
            outputs=[status_message, authenticated_state, login_visible]
        ).then(
            fn=lambda auth: gr.update(visible=not auth),
            inputs=[authenticated_state],
            outputs=[login_section]
        ).then(
            fn=lambda auth: gr.update(visible=auth),
            inputs=[authenticated_state],
            outputs=[dashboard_section]
        )
        
        # Refresh dashboard
        refresh_btn.click(
            fn=refresh_dashboard,
            outputs=[status_message, gr.State(), trend_chart, region_chart, products_chart]
        )
        
        # Create sale
        create_sale_btn.click(
            fn=create_sale,
            inputs=[sale_user, sale_product, sale_quantity, sale_price, sale_region, sale_category],
            outputs=[sale_status, trend_chart, region_chart, products_chart]
        )
        
        # Generate prediction
        predict_btn.click(
            fn=generate_prediction,
            inputs=[periods_input],
            outputs=[prediction_status, prediction_chart]
        )
        
        # Cargar datos iniciales al inicio
        app.load(
            fn=refresh_dashboard,
            outputs=[gr.State(), gr.State(), trend_chart, region_chart, products_chart]
        )
    
    return app


def main():
    """Función principal para ejecutar la aplicación Gradio"""
    try:
        logger.info("Iniciando aplicación Gradio...")
        
        # Crear interfaz
        app = create_gradio_interface()
        
        # Configuración de lanzamiento
        launch_config = {
            "server_name": settings.HOST,
            "server_port": settings.GRADIO_PORT,
            "share": False,
            "debug": settings.DEBUG,
            "show_error": settings.DEBUG,
            "quiet": not settings.DEBUG,
            "favicon_path": None,
            "ssl_keyfile": None,
            "ssl_certfile": None,
            "ssl_keyfile_password": None,
        }
        
        logger.info(f"Iniciando servidor Gradio en http://{settings.HOST}:{settings.GRADIO_PORT}")
        
        # Lanzar aplicación
        app.launch(**launch_config)
        
    except Exception as e:
        logger.error(f"Error crítico en aplicación Gradio: {e}")
        raise


if __name__ == "__main__":
    main()