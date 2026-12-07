import streamlit as st
import pandas as pd
import os
import json

st.set_page_config(page_title="Control de Pintura RHC", layout="wide")

# --- 1. FUNCIONES DE GUARDADO ---
def cargar_datos(archivo, columnas, datos_iniciales=None):
    if os.path.exists(archivo):
        return pd.read_csv(archivo)
    else:
        df = pd.DataFrame(datos_iniciales) if datos_iniciales else pd.DataFrame(columns=columnas)
        df.to_csv(archivo, index=False)
        return df

def guardar_datos():
    st.session_state.marcas.to_csv('marcas_rhc.csv', index=False)
    st.session_state.stock.to_csv('stock_rhc.csv', index=False)
    st.session_state.ots.to_csv('ots_rhc.csv', index=False)
    st.session_state.consumos.to_csv('consumos_rhc.csv', index=False)

# --- 2. INICIALIZAR BASE DE DATOS ---
try:
    if 'marcas' not in st.session_state:
        st.session_state.marcas = cargar_datos('marcas_rhc.csv', 
            ["Marca", "Base (Epóxica/Poliuretano)", "Tipo de Producto", "Presentación (gl)", "Precio por Presentación ($)"], [
            {"Marca": "Aurora", "Base (Epóxica/Poliuretano)": "Epóxica", "Tipo de Producto": "Componente A (Color)", "Presentación (gl)": 1.0, "Precio por Presentación ($)": 21.00},
            {"Marca": "Aurora", "Base (Epóxica/Poliuretano)": "Epóxica", "Tipo de Producto": "Componente B (Catalizador)", "Presentación (gl)": 1.0, "Precio por Presentación ($)": 7.00},
            {"Marca": "Aurora", "Base (Epóxica/Poliuretano)": "Epóxica", "Tipo de Producto": "Componente C (Diluyente)", "Presentación (gl)": 1.0, "Precio por Presentación ($)": 10.20},
            {"Marca": "Jotun", "Base (Epóxica/Poliuretano)": "Epóxica", "Tipo de Producto": "Componente A (Color)", "Presentación (gl)": 0.8, "Precio por Presentación ($)": 25.50},
            {"Marca": "Jotun", "Base (Epóxica/Poliuretano)": "Epóxica", "Tipo de Producto": "Componente B (Catalizador)", "Presentación (gl)": 0.2, "Precio por Presentación ($)": 8.50},
            {"Marca": "Jotun", "Base (Epóxica/Poliuretano)": "Poliuretano", "Tipo de Producto": "Componente A (Color)", "Presentación (gl)": 1.0, "Precio por Presentación ($)": 38.00},
            {"Marca": "Jotun", "Base (Epóxica/Poliuretano)": "Poliuretano", "Tipo de Producto": "Componente B (Catalizador)", "Presentación (gl)": 0.25, "Precio por Presentación ($)": 15.00},
            {"Marca": "Jotun", "Base (Epóxica/Poliuretano)": "Universal", "Tipo de Producto": "Componente C (Diluyente)", "Presentación (gl)": 1.0, "Precio por Presentación ($)": 14.00},
            {"Marca": "Bonn Mastic", "Base (Epóxica/Poliuretano)": "Epóxica", "Tipo de Producto": "Componente A (Color)", "Presentación (gl)": 1.0, "Precio por Presentación ($)": 20.00},
            {"Marca": "Bonn Mastic", "Base (Epóxica/Poliuretano)": "Epóxica", "Tipo de Producto": "Componente B (Catalizador)", "Presentación (gl)": 1.0, "Precio por Presentación ($)": 10.00},
            {"Marca": "Renner", "Base (Epóxica/Poliuretano)": "Epóxica", "Tipo de Producto": "Componente A (Color)", "Presentación (gl)": 1.0, "Precio por Presentación ($)": 23.50},
            {"Marca": "Renner", "Base (Epóxica/Poliuretano)": "Poliuretano", "Tipo de Producto": "Componente A (Color)", "Presentación (gl)": 1.0, "Precio por Presentación ($)": 35.00}
        ])
        
    if 'stock' not in st.session_state:
        st.session_state.stock = cargar_datos('stock_rhc.csv', ["ID", "Ubicación", "Marca", "Base", "Tipo de Producto", "Descripción", "Stock (gl)"])
    if 'ots' not in st.session_state:
        st.session_state.ots = cargar_datos('ots_rhc.csv', ["OT", "Descripción", "Área Total (m²)", "Detalle Áreas", "Granallado", "Total Capas", "Detalle Capas", "Mils Totales"])
    if 'consumos' not in st.session_state:
        st.session_state.consumos = cargar_datos('consumos_rhc.csv', ["OT", "Marca", "Base", "Tipo de Producto", "Descripción", "Cantidad (gl)", "Precio ($/gl)", "Costo Total ($)"])
except Exception as e:
    st.error(f"Error cargando bases de datos. Elimina ots_rhc.csv y refresca. Detalle: {e}")
    st.stop()

# --- MENÚ LATERAL ---
st.sidebar.title("RHC Estructuras")
st.sidebar.markdown("### Plataforma de Pintura")
menu = st.sidebar.radio("Navegación:", [
    "📊 1. Dashboard (Gerencia)", 
    "📋 2. Gestión de Proyectos (OT)", 
    "🏭 3. Almacén e Ingresos", 
    "🔄 4. Transferencias de Pintura",
    "⚙️ 5. Costos por Marca"
])

# --- VISTA 1: DASHBOARD ---
if menu == "📊 1. Dashboard (Gerencia)":
    st.title("Dashboard Gerencial")
    
    if st.session_state.ots.empty or st.session_state.consumos.empty:
        st.info("Aún no hay consumos registrados en las OTs para mostrar gráficos.")
    else:
        for index, ot in st.session_state.ots.iterrows():
            st.markdown(f"### Proyecto: {ot['OT']}")
            
            col_info1, col_info2 = st.columns([1, 2])
            with col_info1:
                st.write(f"**Descripción:** {ot.get('Descripción', 'N/A')}")
                st.write(f"**Área Total:** {ot['Área Total (m²)']} m²")
                
                try:
                    areas = json.loads(ot['Detalle Áreas'])
                    if len(areas) > 0:
                        st.write("**Desglose por Acabado:**")
                        for a in areas:
                            st.write(f"- {a['acabado']}: {a['area']} m²")
                except:
                    pass
                
                st.write(f"**Preparación:** Granallado {ot['Granallado']}")
                st.write(f"**Espesor Total:** {ot['Mils Totales']} Mils")
                
            with col_info2:
                st.write("**Sistema de Capas Especificado:**")
                try:
                    detalles = json.loads(ot['Detalle Capas'])
                    for capa in detalles:
                        tipo_str = f"**[{capa.get('tipo', 'Capa')}]** " if 'tipo' in capa else ""
                        st.markdown(f"- *Capa {capa['capa']}* {tipo_str}: {capa['base']} | **{capa['mils']} Mils** | Color/RAL/Producto: {capa['ral']}")
                except:
                    st.write(ot['Detalle Capas'])

            consumos_ot = st.session_state.consumos[st.session_state.consumos["OT"] == ot['OT']]
            costo_total_ot = consumos_ot["Costo Total ($)"].sum()
            area_num = float(ot['Área Total (m²)']) if float(ot['Área Total (m²)']) > 0 else 1
            ratio = costo_total_ot / area_num
            
            st.write("")
            col1, col2 = st.columns(2)
            col1.metric("Costo Total de Pintura Aplicada", f"${costo_total_ot:.2f}")
            col2.metric("Ratio Operativo ($ / m²)", f"${ratio:.2f} / m²")
            
            if not consumos_ot.empty:
                st.dataframe(consumos_ot[["Marca", "Base", "Tipo de Producto", "Descripción", "Cantidad (gl)", "Costo Total ($)"]], use_container_width=True)
            st.divider()

# --- VISTA 2: GESTIÓN DE OTs ---
elif menu == "📋 2. Gestión de Proyectos (OT)":
    st.title("Gestión de OTs y Consumo")
    
    with st.expander("➕ 1. Crear Nueva Orden de Trabajo (OT)", expanded=True):
        col_ot1, col_ot2 = st.columns([1, 2])
        ot_nombre = col_ot1.text_input("Código de OT (Ej: OT-2026-40)")
        desc_proyecto = col_ot2.text_input("Descripción del Proyecto")
        
        st.markdown("##### Áreas y Acabados")
        num_acabados = st.number_input("Cantidad de colores de acabado en este proyecto", min_value=1, max_value=10, step=1, value=2)
        
        detalles_areas = []
        area_total_acumulada = 0.0
        
        for i in range(int(num_acabados)):
            c_area1, c_area2 = st.columns(2)
            nombre_acabado = c_area1.text_input(f"Color/Acabado {i+1} (Ej: Amarillo, Gris Niebla)", key=f"acabado_nom_{i}")
            area_acabado = c_area2.number_input(f"Área a pintar (m²) - Acabado {i+1}", min_value=0.0, step=10.0, value=0.0, key=f"acabado_area_{i}")
            
            detalles_areas.append({
                "acabado": nombre_acabado if nombre_acabado else f"Acabado {i+1}",
                "area": area_acabado
            })
            area_total_acumulada += area_acabado
            
        st.info(f"**Área Total del Proyecto:** {area_total_acumulada} m²")
        
        st.markdown("##### Configuración del Sistema de Pintura")
        col3, col4 = st.columns(2)
        granallado = col3.selectbox("Tipo de Granallado", ["SSPC-SP10 (Casi Blanco)", "SSPC-SP5 (Blanco)", "SSPC-SP3 (Mecánico)"])
        num_capas = col4.number_input("Número total de capas", min_value=1, max_value=6, step=1, value=3)
        
        detalles_capas = []
        mils_totales_acumulados = 0.0
        
        opciones_tipo_capa = ["Imprimante / Primer", "Capa Intermedia", "Acabado"]

        for i in range(int(num_capas)):
            st.write(f"**Capa {i+1}**")
            c_tipo, c_base, c_mils, c_ral = st.columns([2, 2, 1.5, 3])
            
            # Por defecto, la última capa se preselecciona como 'Acabado'
            default_tipo = 2 if (i == int(num_capas) - 1) else (0 if i == 0 else 1)
            tipo_capa = c_tipo.selectbox("Función de Capa", opciones_tipo_capa, index=default_tipo, key=f"tipo_capa_{i}")
            
            base_capa = c_base.selectbox("Base de resina", ["Epóxica", "Poliuretano", "Zinc Rich Epóxico", "Alquídica", "Wash Primer"], key=f"base_{i}")
            mils_capa = c_mils.number_input("Espesor (Mils)", min_value=0.1, step=0.5, value=2.0 if i < 2 else 3.0, key=f"mils_{i}")
            
            # Sugerencia de colores si es la capa de acabado
            sugerencia = ""
            if tipo_capa == "Acabado":
                colores_lista = [a["acabado"] for a in detalles_areas if a["acabado"].strip() != ""]
                if colores_lista:
                    sugerencia = f" (Acabados registrados: {', '.join(colores_lista)})"
            
            ral_capa = c_ral.text_input(f"Color / RAL / Producto{sugerencia}", placeholder="Ej: HARDTOP FLEXI AMARILLO / GRIS NIEBLA", key=f"ral_{i}")
            
            detalles_capas.append({
                "capa": i+1,
                "tipo": tipo_capa,
                "base": base_capa,
                "mils": mils_capa,
                "ral": ral_capa if ral_capa else "N/A"
            })
            mils_totales_acumulados += mils_capa

        st.info(f"**Espesor Total del Sistema:** {mils_totales_acumulados} Mils")
        
        if st.button("Crear Proyecto y Guardar Especificación"):
            if not ot_nombre:
                st.error("Debes ingresar un Código de OT.")
            elif area_total_acumulada <= 0:
                st.error("El área total del proyecto debe ser mayor a 0.")
            else:
                json_areas = json.dumps(detalles_areas)
                json_detalles = json.dumps(detalles_capas)
                
                nueva_ot = pd.DataFrame([{
                    "OT": ot_nombre, 
                    "Descripción": desc_proyecto,
                    "Área Total (m²)": area_total_acumulada, 
                    "Detalle Áreas": json_areas,
                    "Granallado": granallado, 
                    "Total Capas": num_capas, 
                    "Detalle Capas": json_detalles,
                    "Mils Totales": mils_totales_acumulados
                }])
                st.session_state.ots = pd.concat([st.session_state.ots, nueva_ot], ignore_index=True)
                guardar_datos()
                st.success(f"Dossier de pintura para la OT {ot_nombre} creado con éxito.")

    with st.expander("🎨 2. Asignar Pintura a OT (Registrar Consumo)", expanded=False):
        if not st.session_state.ots.empty and not st.session_state.stock.empty:
            sel_ot = st.selectbox("Seleccionar OT", st.session_state.ots["OT"].tolist())
            opciones_stock = st.session_state.stock.apply(lambda x: f"{x['ID']} - {x['Descripción']} ({x['Marca']} | {x['Base']} | {x['Tipo de Producto']}) | Disp: {x['Stock (gl)']} gl", axis=1).tolist()
            sel_pintura = st.selectbox("Seleccionar Pintura del Almacén", opciones_stock)
            cant_usar = st.number_input("Galones a utilizar (Descontar en gl)", min_value=0.1, step=0.1)
            
            if st.button("Registrar Consumo"):
                id_stock = sel_pintura.split(" - ")[0]
                idx = st.session_state.stock.index[st.session_state.stock['ID'] == id_stock].tolist()[0]
                stock_actual = float(st.session_state.stock.at[idx, 'Stock (gl)'])
                
                if cant_usar > stock_actual:
                    st.error("No hay suficiente stock en almacén para este consumo.")
                else:
                    st.session_state.stock.at[idx, 'Stock (gl)'] = stock_actual - cant_usar
                    marca_pintura = st.session_state.stock.at[idx, 'Marca']
                    base_pintura = st.session_state.stock.at[idx, 'Base']
                    tipo_pintura = st.session_state.stock.at[idx, 'Tipo de Producto']
                    
                    fila_marca = st.session_state.marcas[
                        (st.session_state.marcas["Marca"] == marca_pintura) & 
                        (st.session_state.marcas["Base (Epóxica/Poliuretano)"] == base_pintura) & 
                        (st.session_state.marcas["Tipo de Producto"] == tipo_pintura)
                    ]
                    
                    precio_presentacion = float(fila_marca["Precio por Presentación ($)"].values[0])
                    volumen_presentacion = float(fila_marca["Presentación (gl)"].values[0])
                    precio_por_galon_real = precio_presentacion / volumen_presentacion
                    costo_total_consumo = cant_usar * precio_por_galon_real
                    
                    nuevo_consumo = pd.DataFrame([{
                        "OT": sel_ot, 
                        "Marca": marca_pintura, 
                        "Base": base_pintura,
                        "Tipo de Producto": tipo_pintura,
                        "Descripción": st.session_state.stock.at[idx, 'Descripción'], 
                        "Cantidad (gl)": cant_usar, 
                        "Precio ($/gl)": round(precio_por_galon_real, 2), 
                        "Costo Total ($)": round(costo_total_consumo, 2)
                    }])
                    st.session_state.consumos = pd.concat([st.session_state.consumos, nuevo_consumo], ignore_index=True)
                    guardar_datos()
                    st.success(f"Consumo registrado: {cant_usar} gl de {base_pintura} a ${round(precio_por_galon_real, 2)}/gl.")
        else:
            st.warning("Debes crear al menos una OT y tener pintura en almacén.")

# --- VISTA 3: ALMACÉN ---
elif menu == "🏭 3. Almacén e Ingresos":
    st.title("Control de Stock en Almacenes")
    
    with st.expander("📥 1. Registrar Nuevo Ingreso", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        ubicacion = col1.selectbox("Ubicación", ["Almacen Principal", "Prometal Roca", "CasaVerde"])
        marca = col2.selectbox("Marca", st.session_state.marcas["Marca"].unique().tolist())
        
        bases_disp = st.session_state.marcas[st.session_state.marcas["Marca"] == marca]["Base (Epóxica/Poliuretano)"].unique().tolist()
        base_prod = col3.selectbox("Base", bases_disp)
        
        tipos_disp = st.session_state.marcas[
            (st.session_state.marcas["Marca"] == marca) & 
            (st.session_state.marcas["Base (Epóxica/Poliuretano)"] == base_prod)
        ]["Tipo de Producto"].unique().tolist()
        tipo_prod = col4.selectbox("Tipo de Componente", tipos_disp)
        
        col5, col6 = st.columns([3, 1])
        descripcion = col5.text_input("Descripción (Ej: Jotun Hardtop Poliuretano RAL 7035)")
        cantidad = col6.number_input("Cantidad total ingresada (Galones)", min_value=0.1, step=1.0)
        
        if st.button("Registrar Ingreso de Pintura"):
            if descripcion == "":
                st.error("Debes colocar una descripción.")
            else:
                nuevo_id = f"P-{len(st.session_state.stock) + 1}"
                nuevo_ingreso = pd.DataFrame([{
                    "ID": nuevo_id, "Ubicación": ubicacion, "Marca": marca, "Base": base_prod, 
                    "Tipo de Producto": tipo_prod, "Descripción": descripcion, "Stock (gl)": cantidad
                }])
                st.session_state.stock = pd.concat([st.session_state.stock, nuevo_ingreso], ignore_index=True)
                guardar_datos()
                st.success("Ingreso registrado correctamente.")

    st.subheader("📦 Inventario Disponible")
    
    col_f1, col_f2, col_f3 = st.columns(3)
    filtro_ubic = col_f1.selectbox("Filtrar por Ubicación:", ["Todas"] + list(st.session_state.stock["Ubicación"].unique()))
    filtro_marca = col_f2.selectbox("Filtrar por Marca:", ["Todas"] + list(st.session_state.stock["Marca"].unique()))
    
    df_stock_vista = st.session_state.stock.copy()
    if filtro_ubic != "Todas":
        df_stock_vista = df_stock_vista[df_stock_vista["Ubicación"] == filtro_ubic]
    if filtro_marca != "Todas":
        df_stock_vista = df_stock_vista[df_stock_vista["Marca"] == filtro_marca]
        
    st.dataframe(df_stock_vista, use_container_width=True)

# --- VISTA 4: TRANSFERENCIAS ---
elif menu == "🔄 4. Transferencias de Pintura":
    st.title("Transferencias de OT a OT")
    st.info("La matemática exacta de transferencias será nuestra próxima mejora.")

# --- VISTA 5: CONFIGURACIÓN ---
elif menu == "⚙️ 5. Costos por Marca":
    st.title("Mantenimiento de Marcas y Presentaciones")
    st.write("Selecciona una marca para ver o editar sus componentes.")
    
    marca_editar = st.selectbox("📌 Filtrar tabla por Marca:", ["Todas"] + list(st.session_state.marcas["Marca"].unique()))
    
    st.markdown("---")
    
    if marca_editar != "Todas":
        df_filtrado = st.session_state.marcas[st.session_state.marcas["Marca"] == marca_editar].copy()
    else:
        df_filtrado = st.session_state.marcas.copy()
        
    df_editado = st.data_editor(df_filtrado, num_rows="dynamic", use_container_width=True)
    
    if st.button("💾 Guardar Cambios"):
        if marca_editar != "Todas":
            st.session_state.marcas = st.session_state.marcas[st.session_state.marcas["Marca"] != marca_editar]
            st.session_state.marcas = pd.concat([st.session_state.marcas, df_editado], ignore_index=True)
        else:
            st.session_state.marcas = df_editado
            
        guardar_datos()
        st.success(f"Configuración guardada exitosamente.")
