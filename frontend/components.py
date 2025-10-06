"""
Componentes reutilizables para la interfaz de Gradio
"""
import gradio as gr
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
import numpy as np
from config.logger import get_logger

logger = get_logger(__name__)

# Configurar estilo de matplotlib
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")


class ChartComponents:
    """Componentes para gráficos y visualizaciones"""
    
    @staticmethod
    def create_sales_trend_chart(data: List[Dict]) -> go.Figure:
        """Crear gráfico de tendencias de ventas"""
        try:
            if not data:
                fig = go.Figure()
                fig.add_annotation(text="No hay datos disponibles", 
                                 x=0.5, y=0.5, showarrow=False)
                return fig
            
            df = pd.DataFrame(data)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df['month'],
                y=df['revenue'],
                mode='lines+markers',
                name='Ingresos',
                line=dict(color='#2E86AB', width=3),
                marker=dict(size=8)
            ))
            
            fig.add_trace(go.Bar(
                x=df['month'],
                y=df['transactions'],
                name='Transacciones',
                yaxis='y2',
                opacity=0.7,
                marker_color='#A23B72'
            ))
            
            fig.update_layout(
                title='Tendencias de Ventas Mensuales',
                xaxis_title='Mes',
                yaxis=dict(title='Ingresos ($)', side='left'),
                yaxis2=dict(title='Transacciones', side='right', overlaying='y'),
                template='plotly_white',
                height=400,
                hovermode='x unified'
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error al crear gráfico de tendencias: {e}")
            return go.Figure()
    
    @staticmethod
    def create_regional_sales_chart(data: List[Dict]) -> go.Figure:
        """Crear gráfico de ventas por región"""
        try:
            if not data:
                return go.Figure()
            
            df = pd.DataFrame(data)
            
            fig = px.pie(
                df, 
                values='revenue', 
                names='region',
                title='Distribución de Ventas por Región',
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            
            fig.update_traces(textposition='inside', textinfo='percent+label')
            fig.update_layout(height=400, template='plotly_white')
            
            return fig
            
        except Exception as e:
            logger.error(f"Error al crear gráfico regional: {e}")
            return go.Figure()
    
    @staticmethod
    def create_top_products_chart(data: List[Dict]) -> go.Figure:
        """Crear gráfico de productos más vendidos"""
        try:
            if not data:
                return go.Figure()
            
            df = pd.DataFrame(data[:10])  # Top 10
            
            fig = go.Figure(data=[
                go.Bar(
                    x=df['revenue'],
                    y=df['product'],
                    orientation='h',
                    marker_color='#F18F01',
                    text=df['revenue'].apply(lambda x: f'${x:,.0f}'),
                    textposition='auto'
                )
            ])
            
            fig.update_layout(
                title='Top 10 Productos por Ingresos',
                xaxis_title='Ingresos ($)',
                yaxis_title='Producto',
                template='plotly_white',
                height=500,
                yaxis={'categoryorder': 'total ascending'}
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error al crear gráfico de productos: {e}")
            return go.Figure()
    
    @staticmethod
    def create_prediction_chart(
        historical: List[float], 
        predictions: List[float],
        confidence_intervals: List[List[float]] = None
    ) -> go.Figure:
        """Crear gráfico de predicciones"""
        try:
            fig = go.Figure()
            
            # Datos históricos
            if historical:
                historical_dates = pd.date_range(
                    end=datetime.now().date(), 
                    periods=len(historical)
                )
                
                fig.add_trace(go.Scatter(
                    x=historical_dates,
                    y=historical,
                    mode='lines',
                    name='Histórico',
                    line=dict(color='#2E86AB', width=2)
                ))
            
            # Predicciones
            if predictions:
                future_dates = pd.date_range(
                    start=datetime.now().date() + timedelta(days=1),
                    periods=len(predictions)
                )
                
                fig.add_trace(go.Scatter(
                    x=future_dates,
                    y=predictions,
                    mode='lines+markers',
                    name='Predicción',
                    line=dict(color='#F18F01', width=2, dash='dot'),
                    marker=dict(size=6)
                ))
                
                # Intervalo de confianza
                if confidence_intervals:
                    lower_bound = [ci[0] for ci in confidence_intervals]
                    upper_bound = [ci[1] for ci in confidence_intervals]
                    
                    fig.add_trace(go.Scatter(
                        x=future_dates,
                        y=upper_bound,
                        mode='lines',
                        line=dict(width=0),
                        showlegend=False,
                        hoverinfo='skip'
                    ))
                    
                    fig.add_trace(go.Scatter(
                        x=future_dates,
                        y=lower_bound,
                        mode='lines',
                        line=dict(width=0),
                        fill='tonexty',
                        fillcolor='rgba(241, 143, 1, 0.2)',
                        name='Intervalo de confianza',
                        hoverinfo='skip'
                    ))
            
            fig.update_layout(
                title='Predicción de Ventas',
                xaxis_title='Fecha',
                yaxis_title='Ventas ($)',
                template='plotly_white',
                height=400,
                hovermode='x unified'
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error al crear gráfico de predicción: {e}")
            return go.Figure()


class UIComponents:
    """Componentes de interfaz de usuario"""
    
    @staticmethod
    def create_metric_card(title: str, value: Any, change: float = None) -> gr.HTML:
        """Crear tarjeta de métrica"""
        try:
            # Formatear valor
            if isinstance(value, (int, float)):
                if value >= 1000000:
                    formatted_value = f"${value/1000000:.1f}M"
                elif value >= 1000:
                    formatted_value = f"${value/1000:.1f}K"
                else:
                    formatted_value = f"${value:,.0f}"
            else:
                formatted_value = str(value)
            
            # Color del cambio
            change_color = "#28a745" if change and change > 0 else "#dc3545" if change and change < 0 else "#6c757d"
            change_icon = "↗" if change and change > 0 else "↘" if change and change < 0 else "→"
            
            change_html = ""
            if change is not None:
                change_html = f"""
                <div style="color: {change_color}; font-size: 0.875rem; font-weight: 500; margin-top: 4px;">
                    {change_icon} {abs(change):.1f}%
                </div>
                """
            
            html_content = f"""
            <div style="
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border-radius: 12px;
                padding: 20px;
                color: white;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                min-height: 120px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
            ">
                <div style="font-size: 0.875rem; opacity: 0.9; text-transform: uppercase; letter-spacing: 1px;">
                    {title}
                </div>
                <div style="font-size: 2rem; font-weight: 700; margin: 8px 0;">
                    {formatted_value}
                </div>
                {change_html}
            </div>
            """
            
            return gr.HTML(html_content)
            
        except Exception as e:
            logger.error(f"Error al crear tarjeta de métrica: {e}")
            return gr.HTML(f"<div>Error: {title}</div>")
    
    @staticmethod
    def create_status_alert(message: str, alert_type: str = "info") -> gr.HTML:
        """Crear alerta de estado"""
        colors = {
            "success": {"bg": "#d4edda", "border": "#c3e6cb", "text": "#155724"},
            "error": {"bg": "#f8d7da", "border": "#f5c6cb", "text": "#721c24"},
            "warning": {"bg": "#fff3cd", "border": "#ffeaa7", "text": "#856404"},
            "info": {"bg": "#d1ecf1", "border": "#bee5eb", "text": "#0c5460"}
        }
        
        color_scheme = colors.get(alert_type, colors["info"])
        
        html_content = f"""
        <div style="
            background-color: {color_scheme['bg']};
            border: 1px solid {color_scheme['border']};
            border-radius: 8px;
            padding: 12px 16px;
            color: {color_scheme['text']};
            margin: 8px 0;
            font-weight: 500;
        ">
            {message}
        </div>
        """
        
        return gr.HTML(html_content)
    
    @staticmethod
    def create_data_table(data: List[Dict], title: str = "Datos") -> gr.Dataframe:
        """Crear tabla de datos"""
        try:
            if not data:
                return gr.Dataframe(
                    pd.DataFrame({"Mensaje": ["No hay datos disponibles"]}),
                    label=title
                )
            
            df = pd.DataFrame(data)
            
            # Formatear columnas numéricas
            for col in df.columns:
                if df[col].dtype in ['float64', 'int64'] and 'amount' in col.lower():
                    df[col] = df[col].apply(lambda x: f"${x:,.2f}" if pd.notna(x) else "N/A")
                elif df[col].dtype == 'object' and 'date' in col.lower():
                    df[col] = pd.to_datetime(df[col], errors='coerce').dt.strftime('%Y-%m-%d')
            
            return gr.Dataframe(df, label=title)
            
        except Exception as e:
            logger.error(f"Error al crear tabla: {e}")
            return gr.Dataframe(
                pd.DataFrame({"Error": [str(e)]}),
                label=title
            )


class FormComponents:
    """Componentes de formularios"""
    
    @staticmethod
    def create_user_form() -> List[gr.Component]:
        """Crear formulario de usuario"""
        return [
            gr.Textbox(
                label="Nombre de Usuario",
                placeholder="Ingrese nombre de usuario",
                max_lines=1,
                elem_id="username_input"
            ),
            gr.Email(
                label="Email",
                placeholder="usuario@empresa.com",
                elem_id="email_input"
            ),
            gr.Textbox(
                label="Nombre Completo",
                placeholder="Nombre y Apellido",
                max_lines=1,
                elem_id="fullname_input"
            ),
            gr.Checkbox(
                label="Usuario Activo",
                value=True,
                elem_id="active_checkbox"
            ),
            gr.Checkbox(
                label="Administrador",
                value=False,
                elem_id="admin_checkbox"
            )
        ]
    
    @staticmethod
    def create_sale_form() -> List[gr.Component]:
        """Crear formulario de venta"""
        return [
            gr.Dropdown(
                label="Usuario",
                choices=[],
                allow_custom_value=False,
                elem_id="user_dropdown"
            ),
            gr.Textbox(
                label="Nombre del Producto",
                placeholder="Ej: Laptop Dell XPS",
                max_lines=1,
                elem_id="product_input"
            ),
            gr.Number(
                label="Cantidad",
                value=1,
                minimum=1,
                maximum=1000,
                step=1,
                elem_id="quantity_input"
            ),
            gr.Number(
                label="Precio Unitario ($)",
                value=0,
                minimum=0.01,
                step=0.01,
                elem_id="price_input"
            ),
            gr.Dropdown(
                label="Región",
                choices=["Norte", "Sur", "Este", "Oeste", "Centro"],
                elem_id="region_dropdown"
            ),
            gr.Dropdown(
                label="Categoría",
                choices=["Electrónicos", "Computadoras", "Accesorios", "Móviles"],
                elem_id="category_dropdown"
            )
        ]
    
    @staticmethod
    def create_prediction_form() -> List[gr.Component]:
        """Crear formulario de predicción"""
        return [
            gr.Slider(
                label="Períodos a Predecir",
                minimum=7,
                maximum=365,
                value=30,
                step=1,
                elem_id="periods_slider"
            ),
            gr.Dropdown(
                label="Tipo de Predicción",
                choices=["Ventas Totales", "Por Región", "Por Producto"],
                value="Ventas Totales",
                elem_id="prediction_type"
            ),
            gr.Checkbox(
                label="Incluir Intervalos de Confianza",
                value=True,
                elem_id="confidence_checkbox"
            )
        ]