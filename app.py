import streamlit as st
import pandas as pd
from datetime import datetime
import os
import json

# --- 1. CONFIGURACIÓN Y ALMACENAMIENTO ---
ARCHIVO_EGRESOS = 'egresos_restaurante.xlsx'
ARCHIVO_INGRESOS = 'ingresos_restaurante.xlsx'
ARCHIVO_EMPLEADOS = 'empleados.json'

def cargar_datos(archivo, columnas):
    if os.path.exists(archivo):
        return pd.read_excel(archivo)
    else:
        return pd.DataFrame(columns=columnas)

def guardar_registro(archivo, nueva_fila):
    df = cargar_datos(archivo, list(nueva_fila.keys()))
    df_nueva_fila = pd.DataFrame([nueva_fila])
    df = pd.concat([df, df_nueva_fila], ignore_index=True)
    df.to_excel(archivo, index=False)
    return True

def obtener_consecutivo(tipo_ingreso):
    cols_ingresos = ["Fecha", "Consecutivo", "Tipo_Ingreso", "Detalle", "Metodo_Pago", "Valor", "Periodo"]
    df = cargar_datos(ARCHIVO_INGRESOS, cols_ingresos)
    if not df.empty and "Tipo_Ingreso" in df.columns:
        ventas_tipo = df[df["Tipo_Ingreso"] == tipo_ingreso]
        return len(ventas_tipo) + 1
    return 1

def cargar_empleados():
    if os.path.exists(ARCHIVO_EMPLEADOS):
        with open(ARCHIVO_EMPLEADOS, 'r') as f:
            return json.load(f)
    else:
        empleados_base = [{"id": f"00{i}", "nombre": f"Trabajador {i}", "tipo": "Diario"} for i in range(1, 7)]
        with open(ARCHIVO_EMPLEADOS, 'w') as f:
            json.dump(empleados_base, f, indent=4)
        return empleados_base

# --- BUSCADOR INTELIGENTE DE LOGO ---
def encontrar_logo():
    """Busca la imagen sin importar si es jpg, jpeg o png"""
    opciones = ['FogonDoñas.jpeg', 'FogonDoñas.jpg', 'FogonDoñas.png', 'fogondoñas.jpg', 'fogondoñas.jpeg']
    for op in opciones:
        if os.path.exists(op):
            return op
    return None

# --- FUNCIÓN PARA INYECTAR DISEÑO VISUAL (CSS) ---
def aplicar_estilos_visuales():
    st.markdown("""
    <style>
    .stApp {
        background-image: linear-gradient(rgba(255, 255, 255, 0.88), rgba(255, 255, 255, 0.88)), url("https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?q=80&w=2070&auto=format&fit=crop");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    .main .block-container {
        background-color: rgba(255, 255, 255, 0.95);
        border-radius: 15px;
        padding: 2rem;
        margin-top: 2rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        border: 1px solid #f0f0f0;
    }
    span[data-baseweb="tag"] {
        background-color: #d4edda !important; 
        color: #155724 !important; 
        border: 1px solid #28a745 !important;
        font-weight: 600;
        font-size: 14px;
    }
    span[data-baseweb="tag"] span[title]::before {
        content: "✅ ";
    }
    h1, h2, h3 { color: #2c3e50 !important; }
    </style>
    """, unsafe_allow_html=True)

def mostrar_encabezado(subtitulo):
    col_logo, col_tit = st.columns([1, 4])
    with col_logo:
        logo_path = encontrar_logo()
        if logo_path:
            st.image(logo_path, use_container_width=True)
        else:
            st.warning("⚠️ No se encontró la imagen FogonDoñas.")
    with col_tit:
        st.markdown("<h1 style='color: #8B0000 !important; font-weight: bold; margin-bottom: 0px; padding-bottom: 0px;'>RESTAURANTE EL FOGON DE LAS DOÑAS</h1>", unsafe_allow_html=True)
        st.markdown(f"<h3 style='color: #555 !important; margin-top: 0px; padding-top: 0px;'>{subtitulo}</h3>", unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)

# --- LISTAS REUTILIZABLES ---
LISTA_PROTEINAS = ["Pierna pernil de pollo", "Filete de pechuga", "Carne asada", "Carne guisada", "Filete de pescado"]
LISTA_PRINCIPIOS = ["Lentejas", "Garbanzos", "Habichuelas", "Pepino guisado", "Frijol", "Huevo"]
LISTA_ADICIONALES = ["Huevo", "Fruta", "Arroz", "Sopa", "Ensalada", "Gaseosa", "Agua", "Agua con gas", "Otro"] + [f"Proteína: {p}" for p in LISTA_PROTEINAS] + [f"Principio: {p}" for p in LISTA_PRINCIPIOS]

# --- 2. INTERFAZ WEB ---
def main():
    st.set_page_config(page_title="El Fogón de las Doñas", layout="wide", page_icon="🍲")
    aplicar_estilos_visuales()
    
    st.sidebar.title("🍔 Menú Principal")
    modulo = st.sidebar.radio("Seleccione el módulo de trabajo:", 
                              ["Módulo de INGRESOS", "Módulo de EGRESOS", "📊 Resumen Mensual"])
    
    cols_egresos = ["Fecha", "Categoria", "Subcategoria", "Detalle", "Cantidad", "Unidad_Medida", "Valor", "Periodo"]
    cols_ingresos = ["Fecha", "Consecutivo", "Tipo_Ingreso", "Detalle", "Metodo_Pago", "Valor", "Periodo"]

    # ==========================================
    # CAJÓN 1: INGRESOS
    # ==========================================
    if modulo == "Módulo de INGRESOS":
        mostrar_encabezado("Registro de Ventas, Ingresos y Otros.")
        
        tab_ejecutivo, tab_carta, tab_desayuno, tab_otros = st.tabs([
            "🍲 Almuerzo Ejecutivo", "🥩 Plato a la Carta", "🍳 Desayuno", "🎉 Eventos y Otros"
        ])
        
        # --- ALMUERZO EJECUTIVO ---
        with tab_ejecutivo:
            consecutivo = obtener_consecutivo("Almuerzo Ejecutivo")
            st.info(f"Ticket # {consecutivo} - Almuerzo Ejecutivo")
            
            col1, col2 = st.columns(2)
            with col1:
                tipo_almuerzo = st.multiselect("Tipo de Almuerzo:", ["Almuerzo completo", "Con sopa", "Con fruta", "Con huevo"])
                bebida = st.selectbox("Bebida:", ["Jugo", "Limonada"])
                adicionales_sel = st.multiselect("Adicionales extra:", LISTA_ADICIONALES)
            with col2:
                principio = st.selectbox("Principio:", LISTA_PRINCIPIOS)
                proteina = st.selectbox("Proteína:", LISTA_PROTEINAS)
                metodo_pago = st.radio("Método de pago:", ["Efectivo", "Tarjeta", "Transferencia"], key="mp_ej")
            
            st.markdown("---")
            col_val1, col_val2, col_val3 = st.columns(3)
            with col_val1:
                valor_base = 15500
                st.markdown(f"#### Valor Base: **${valor_base:,.0f}**")
            with col_val2:
                valor_adic = st.number_input("Valor total Adicionales ($):", min_value=0, step=500, value=0)
            with col_val3:
                valor_total = valor_base + valor_adic
                st.markdown(f"### TOTAL A COBRAR: **${valor_total:,.0f}**")
            
            if st.button("Registrar Almuerzo Ejecutivo", type="primary"):
                if not tipo_almuerzo:
                    st.error("Debes seleccionar al menos un Tipo de Almuerzo.")
                else:
                    tipos_unidos = " + ".join(tipo_almuerzo)
                    adics_unidos = " + ".join(adicionales_sel) if adicionales_sel else "Ninguno"
                    detalle_compuesto = f"Tipo: {tipos_unidos} | Bebida: {bebida} | Prin: {principio} | Prot: {proteina} | Adics: {adics_unidos}"
                    
                    fila = {"Fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "Consecutivo": consecutivo, "Tipo_Ingreso": "Almuerzo Ejecutivo", "Detalle": detalle_compuesto, "Metodo_Pago": metodo_pago, "Valor": valor_total, "Periodo": datetime.now().strftime("%Y-%m")}
                    guardar_registro(ARCHIVO_INGRESOS, fila)
                    st.success(f"¡Almuerzo registrado con el ticket #{consecutivo}!")
                    st.rerun()

        # --- PLATO A LA CARTA ---
        with tab_carta:
            consec_carta = obtener_consecutivo("Plato a la Carta")
            st.info(f"Ticket Carta # {consec_carta}")
            
            platos_carta = ["Sobrebarriga en salsa", "Sobrebarriga dorada", "Churrasco", "Viudo de pescado", "Chuleta de cerdo valluna", "Chuleta de cerdo asada", "Chuleta de pollo apanada", "Bagre en salsa", "Bandeja paisa", "Cazuela de frijoles"]
            
            col_c1, col_c2 = st.columns(2)
            with col_c1:
                plato_sel = st.selectbox("Seleccione el Plato:", platos_carta)
                adicionales_carta = st.multiselect("Adicionales extra:", LISTA_ADICIONALES, key="adic_carta")
            with col_c2:
                metodo_pago_c = st.radio("Método de pago:", ["Efectivo", "Tarjeta", "Transferencia"], key="mp_ca")
            
            st.markdown("---")
            col_vc1, col_vc2, col_vc3 = st.columns(3)
            with col_vc1:
                valor_plato = st.number_input("Valor del Plato ($):", min_value=0, step=1000)
            with col_vc2:
                valor_adic_carta = st.number_input("Valor total Adicionales ($):", min_value=0, step=500, key="val_adic_carta")
            with col_vc3:
                valor_total_carta = valor_plato + valor_adic_carta
                st.markdown(f"### TOTAL A COBRAR: **${valor_total_carta:,.0f}**")
            
            if st.button("Registrar Plato a la Carta", type="primary"):
                adics_unidos_c = " + ".join(adicionales_carta) if adicionales_carta else "Ninguno"
                detalle_carta = f"{plato_sel} | Adics: {adics_unidos_c}"
                
                fila = {"Fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "Consecutivo": consec_carta, "Tipo_Ingreso": "Plato a la Carta", "Detalle": detalle_carta, "Metodo_Pago": metodo_pago_c, "Valor": valor_total_carta, "Periodo": datetime.now().strftime("%Y-%m")}
                guardar_registro(ARCHIVO_INGRESOS, fila)
                st.success("¡Plato a la carta registrado!")
                st.rerun()

        # --- DESAYUNO (NUEVA LÓGICA DE PRECIOS INDIVIDUALES) ---
        with tab_desayuno:
            consec_des = obtener_consecutivo("Desayuno")
            st.info(f"Ticket Desayuno # {consec_des}")
            opciones_desayuno = ["Completo", "Caldo de costilla", "Caldo de pescado", "Pajarilla", "Caldo de pollo", "Huevos al gusto", "Arepa con huevos", "Chocolate", "Café", "Milo"]
            
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                seleccion_desayuno = st.multiselect("Seleccione lo que incluye el desayuno:", opciones_desayuno)
            with col_d2:
                metodo_pago_d = st.radio("Método de pago:", ["Efectivo", "Tarjeta", "Transferencia"], key="mp_des")
            
            st.markdown("---")
            
            # Diccionario para guardar el valor de cada ítem
            valores_desayuno = {}
            valor_total_desayuno = 0
            
            # Mostrar un campo de precio por cada producto seleccionado
            if seleccion_desayuno:
                st.markdown("#### Detalle de precios por producto:")
                cols_dinamicas = st.columns(2) # Se muestran en dos columnas para ahorrar espacio
                for i, item in enumerate(seleccion_desayuno):
                    with cols_dinamicas[i % 2]:
                        val = st.number_input(f"Valor: {item} ($):", min_value=0, step=500, key=f"val_item_{item}")
                        valores_desayuno[item] = val
                        valor_total_desayuno += val
            
            st.markdown("---")
            st.markdown(f"### TOTAL A COBRAR: **${valor_total_desayuno:,.0f}**")
            
            if st.button("Registrar Desayuno", type="primary"):
                if not seleccion_desayuno:
                    st.error("Debes seleccionar al menos un producto.")
                elif valor_total_desayuno == 0:
                    st.warning("⚠️ Recuerda digitar los valores. El total actual es $0.")
                else:
                    # Crear un detalle bonito para el Excel: "Caldo de costilla ($12,000) + Café ($3,000)"
                    detalle_desglosado = " + ".join([f"{item} (${precio:,.0f})" for item, precio in valores_desayuno.items()])
                    
                    fila = {"Fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "Consecutivo": consec_des, "Tipo_Ingreso": "Desayuno", "Detalle": detalle_desglosado, "Metodo_Pago": metodo_pago_d, "Valor": valor_total_desayuno, "Periodo": datetime.now().strftime("%Y-%m")}
                    guardar_registro(ARCHIVO_INGRESOS, fila)
                    st.success("¡Desayuno registrado!")
                    st.rerun()

        # --- EVENTOS Y OTROS ---
        with tab_otros:
            consec_eventos = obtener_consecutivo("Eventos/Otros")
            st.info(f"Ticket Evento # {consec_eventos}")
            tipo_evento = st.selectbox("Tipo de evento:", ["Evento social", "Evento Familiar", "Otro tipo de evento"])
            
            col_ev1, col_ev2 = st.columns(2)
            with col_ev1:
                snacks = st.multiselect("Tipo de Snack(s):", ["Carne", "Pollo", "Camarones", "Vegetales"])
                plato_evento = st.selectbox("Plato Principal:", ["Ninguno", "Especial", "Superespecial"])
            with col_ev2:
                bebidas = st.multiselect("Bebidas / Licores:", ["Jugos", "Vino", "Cerveza", "Aguardiente", "Otro licor"])
                metodo_pago_ev = st.radio("Método de pago:", ["Efectivo", "Tarjeta", "Transferencia"], key="mp_ev")
                
            valor_evento = st.number_input("Valor Total del Evento ($):", min_value=0, step=10000, key="val_ev")
            
            if st.button("Registrar Evento", type="primary"):
                str_snacks = ", ".join(snacks) if snacks else "Ninguno"
                str_bebidas = ", ".join(bebidas) if bebidas else "Ninguna"
                detalle_evento = f"{tipo_evento} | Snacks: {str_snacks} | Bebidas: {str_bebidas} | Plato: {plato_evento}"
                fila = {"Fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "Consecutivo": consec_eventos, "Tipo_Ingreso": "Eventos/Otros", "Detalle": detalle_evento, "Metodo_Pago": metodo_pago_ev, "Valor": valor_evento, "Periodo": datetime.now().strftime("%Y-%m")}
                guardar_registro(ARCHIVO_INGRESOS, fila)
                st.success("¡Evento registrado correctamente!")
                st.rerun()

    # ==========================================
    # CAJÓN 2: EGRESOS
    # ==========================================
    elif modulo == "Módulo de EGRESOS":
        mostrar_encabezado("Registro de Gastos y Egresos")
        
        tab_operativos, tab_personal, tab_servicios = st.tabs(["🥩 Operativos / Insumos", "👥 Personal", "💧 Servicios"])
        
        # --- OPERATIVOS ---
        with tab_operativos:
            tipo_op = st.selectbox("Categoría:", ["Basicos", "Carnes", "Otros"])
            if tipo_op == "Basicos":
                basicos = ["Aguacate", "Ahuyama", "Ajo", "Apio", "Arroz", "Arveja", "Café", "Cebada perlada", "Cebolla cabezona", "Cebolla larga", "Cebolla roja", "Chocolate", "Cilantro", "Espinaca", "Frijol", "Garbanzo", "Guanábana", "Guasca", "Guayaba", "Habichuela", "Lechuga", "Lenteja", "Limón", "Lulo", "Mango", "Maracuyá", "Milo", "Mora", "Naranja", "Pan", "Papa criolla", "Papa pastusa", "Papa sabanera", "Papaya", "Pepino cohombro", "Pepino para guiso", "Perejil", "Pimentón", "Pimienta", "Plátano maduro", "Plátano verde", "Tomate", "Tomate de árbol", "Yuca", "Zanahoria"]
                basicos.sort()
                items = basicos
            elif tipo_op == "Carnes":
                carnes = ["Bagre", "Bola", "Cadera", "Carne de cerdo", "Carne molida", "Chicharron", "Churrasco", "Costilla de cerdo", "Costilla de res", "Mojarra", "Pata de cerdo", "Pata de res", "Pechuga", "Pierna pernil", "Posta", "Sobrebarriga", "Viudo"]
                carnes.sort()
                items = carnes
            else:
                items = ["Otro insumo..."]
                
            item_sel = st.selectbox("Producto:", items)
            col1, col2 = st.columns(2)
            with col1: cantidad = st.number_input("Cantidad:", min_value=0.0, step=0.5)
            with col2: unidad = st.selectbox("Unidad:", ["Kg", "Libras", "Bultos", "Canastas", "Unidades", "Gramos", "Litros"])
            valor_op = st.number_input("Valor Total ($):", min_value=0, step=1000, key="val_op")
            
            if st.button("Guardar Compra", type="primary"):
                fila = {"Fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "Categoria": "OPERATIVOS", "Subcategoria": tipo_op, "Detalle": item_sel, "Cantidad": cantidad, "Unidad_Medida": unidad, "Valor": valor_op, "Periodo": datetime.now().strftime("%Y-%m")}
                guardar_registro(ARCHIVO_EGRESOS, fila)
                st.success("¡Compra guardada!")
                st.rerun()

        # --- PERSONAL ---
        with tab_personal:
            empleados = cargar_empleados()
            nombres_diarios = [f"{emp['nombre']} (ID: {emp['id']})" for emp in empleados if emp["tipo"] == "Diario"]
            if nombres_diarios:
                persona_sel = st.selectbox("Seleccione el empleado (Pago Diario):", nombres_diarios)
                valor_pers = st.number_input("Valor a pagar ($):", min_value=0, step=1000)
                if st.button("Registrar Pago", type="primary"):
                    fila = {"Fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "Categoria": "PERSONAL", "Subcategoria": "Pago Diario", "Detalle": persona_sel, "Cantidad": 1, "Unidad_Medida": "Jornada", "Valor": valor_pers, "Periodo": datetime.now().strftime("%Y-%m")}
                    guardar_registro(ARCHIVO_EGRESOS, fila)
                    st.success("Pago guardado")
                    st.rerun()

        # --- SERVICIOS ---
        with tab_servicios:
            servicio_sel = st.selectbox("Servicio:", ["Energia Codensa", "Agua EAAB", "Gas Vanti", "Internet-Telefonia"])
            valor_serv = st.number_input("Valor pagado ($):", min_value=0, step=1000)
            if st.button("Guardar Pago", type="primary"):
                fila = {"Fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "Categoria": "SERVICIOS", "Subcategoria": "Servicios Publicos", "Detalle": servicio_sel, "Cantidad": 1, "Unidad_Medida": "Mes", "Valor": valor_serv, "Periodo": datetime.now().strftime("%Y-%m")}
                guardar_registro(ARCHIVO_EGRESOS, fila)
                st.success("Servicio guardado")
                st.rerun()

    # ==========================================
    # CAJÓN 3: RESUMEN MENSUAL
    # ==========================================
    elif modulo == "📊 Resumen Mensual":
        mostrar_encabezado("Balance Mensual")
        
        periodo_actual = datetime.now().strftime("%Y-%m")
        df_eg = cargar_datos(ARCHIVO_EGRESOS, cols_egresos)
        df_in = cargar_datos(ARCHIVO_INGRESOS, cols_ingresos)
        
        eg_mes = df_eg[df_eg["Periodo"] == periodo_actual] if not df_eg.empty else pd.DataFrame(columns=cols_egresos)
        in_mes = df_in[df_in["Periodo"] == periodo_actual] if not df_in.empty else pd.DataFrame(columns=cols_ingresos)
        
        tot_eg = eg_mes["Valor"].sum() if not eg_mes.empty else 0
        tot_in = in_mes["Valor"].sum() if not in_mes.empty else 0
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Ingresos", f"${tot_in:,.0f}")
        col2.metric("Total Egresos", f"${tot_eg:,.0f}")
        col3.metric("Utilidad / Balance", f"${tot_in - tot_eg:,.0f}")

if __name__ == "__main__":
    main()