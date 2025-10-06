"""
Test simple de Gradio
"""
import gradio as gr
import pandas as pd
import numpy as np


def create_sample_data():
    """Crear datos de muestra"""
    np.random.seed(42)
    data = {
        'Producto': ['A', 'B', 'C', 'D'] * 25,
        'Ventas': np.random.randint(100, 1000, 100),
        'Región': ['Norte', 'Sur', 'Este', 'Oeste'] * 25
    }
    return pd.DataFrame(data)


def get_metrics():
    """Obtener métricas básicas"""
    df = create_sample_data()
    total_ventas = df['Ventas'].sum()
    promedio = df['Ventas'].mean()
    
    return f"""
    ## 📊 Dashboard Empresarial - DEMO
    
    **Total Ventas:** ${total_ventas:,}
    **Promedio:** ${promedio:.2f}
    **Registros:** {len(df)}
    """


def create_chart():
    """Crear gráfico simple"""
    df = create_sample_data()
    ventas_por_producto = df.groupby('Producto')['Ventas'].sum()
    
    import matplotlib.pyplot as plt
    
    plt.figure(figsize=(8, 5))
    ventas_por_producto.plot(kind='bar', color='skyblue')
    plt.title('Ventas por Producto')
    plt.xlabel('Producto')
    plt.ylabel('Ventas ($)')
    plt.xticks(rotation=0)
    plt.tight_layout()
    
    return plt


def main():
    """Aplicación principal"""
    
    print("🚀 Iniciando Dashboard Simple...")
    
    with gr.Blocks(title="Dashboard Demo") as demo:
        gr.Markdown("# 📊 Dashboard Empresarial - DEMO")
        
        with gr.Row():
            metrics = gr.Markdown(get_metrics())
            refresh_btn = gr.Button("🔄 Actualizar")
        
        chart_plot = gr.Plot(create_chart())
        
        refresh_btn.click(fn=get_metrics, outputs=metrics)
        refresh_btn.click(fn=create_chart, outputs=chart_plot)
    
    print("🌐 Lanzando en puerto 7860...")
    
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        show_api=False
    )


if __name__ == "__main__":
    main()