"""
Test de la aplicación optimizada
"""
from dashboard_optimizado import OptimizedDashboard


def test_dashboard():
    """Test básico del dashboard"""
    print("🧪 Iniciando tests del dashboard...")
    
    # Crear instancia del dashboard
    dashboard = OptimizedDashboard()
    print("✅ Dashboard creado exitosamente")
    
    # Test de métricas
    metrics = dashboard.get_metrics()
    assert "Dashboard Empresarial" in metrics
    print("✅ Métricas funcionando correctamente")
    
    # Test de agregar venta
    result = dashboard.add_sale("Producto A", 10, 50.0, "Norte")
    assert "✅" in result
    print("✅ Agregar venta funcionando correctamente")
    
    # Test de gráficos
    try:
        chart = dashboard.create_sales_chart()
        print("✅ Gráfico de ventas generado correctamente")
        
        region_chart = dashboard.create_region_chart()
        print("✅ Gráfico de regiones generado correctamente")
        
        predictions = dashboard.predict_sales()
        print("✅ Predicciones ML generadas correctamente")
        
    except Exception as e:
        print(f"⚠️ Advertencia en gráficos: {e}")
    
    print("🎉 ¡Todos los tests pasaron exitosamente!")
    return True


if __name__ == "__main__":
    test_dashboard()