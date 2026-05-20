import streamlit as st
import pandas as pd

# CONFIGURACIÓN DE PÁGINA (Identidad de la empresa)
st.set_page_config(page_title="Wiltel - Simulador de Pricing & Payback", layout="wide")

# ESTILOS VISUALES (Colores Institucionales aproximados)
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    h1, h2, h3 { color: #003366; }
    .stButton>button { background-color: #003366; color: white; border-radius: 5px; }
    .stProgress > div > div > div > div { background-color: #003366; }
    </style>
""", unsafe_allow_html=True)

st.title("📊 Sistema Inteligente de Pricing y Simulación Financiera")
st.subheader("Herramienta Estratégica de Viabilidad Comercial")

# --- BASE DE DATOS EN MEMORIA (Editable por el usuario) ---
if 'mano_obra' not in st.session_state:
    st.session_state.mano_obra = 47.36

if 'costo_coaxil' not in st.session_state:
    st.session_state.costo_coaxil = 15.20

if 'costo_ftth' not in st.session_state:
    st.session_state.costo_ftth = 16.19

# Tabla de Costos Directos y Márgenes
if 'costos_directos' not in st.session_state:
    st.session_state.costos_directos = {
        "Wiltel On": {"costo_usd": 5.00, "margen_deseado": 20.0},
        "Internet general": {"costo_usd": 0.00, "margen_deseado": 0.0},
        "TV general": {"costo_usd": 0.00, "margen_deseado": 0.0}
    }

# --- PANELES EN PESTAÑAS (Back-Office y Front-Office separados) ---
tab1, tab2 = st.tabs(["🎮 Tablero de Simulación Comercial", "⚙️ Administración Técnica (Costos y Nombres)"])

with tab2:
    st.header("Configuración de Insumos, Paquetes y Nomenclaturas")
    
    col_adm1, col_adm2 = st.columns(2)
    with col_adm1:
        st.subheader("Bolsas de Materiales e Instalación (USD)")
        st.session_state.mano_obra = st.number_input("Mano de Obra Real (USD)", value=st.session_state.mano_obra, step=1.0)
        st.session_state.costo_ftth = st.number_input("Paquete de Materiales FTTH (Base Obligatoria)", value=st.session_state.costo_ftth, step=1.0)
        st.session_state.costo_coaxil = st.number_input("Paquete de Materiales Coaxil (Solo combos TV)", value=st.session_state.costo_coaxil, step=1.0)
        st.caption("ℹ️ Podrás expandir estas bolsas para listar ítem por ítem en la próxima versión modular de base de datos.")

    with col_adm2:
        st.subheader("Evolución de Costos Directos y Márgenes")
        for servicio, datos in st.session_state.costos_directos.items():
            st.markdown(f"**{servicio}**")
            datos["costo_usd"] = st.number_input(f"Costo Directo {servicio} (USD)", value=datos["costo_usd"], key=f"c_{servicio}", step=0.5)
            datos["margen_deseado"] = st.slider(f"Margen Deseado {servicio} (%)", 0.0, 100.0, datos["margen_deseado"], key=f"m_{servicio}")

with tab1:
    # --- SECCIÓN A: PARÁMETROS DE MERCADO Y SELECCIÓN DE PRODUCTOS ---
    st.header("Sección A: Configuración de Cliente y Armado de Combo")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        segmento = st.selectbox("Segmento de Cliente", ["Consumidor Final (Con IVA)", "Corporativo (Neto sin IVA)"])
    with col2:
        moneda = st.selectbox("Moneda de Cotización", ["Pesos ARS", "Dólares USD"])
    with col3:
        tc = st.number_input("Tipo de Cambio Manual (ARS/USD)", value=1420)
    with col4:
        costo_fact = st.number_input("Costo de Facturación (%)", value=8.0, step=0.5) / 100.0
    with col5:
        pb_objetivo = st.number_input("Payback Objetivo (Meses)", value=6, min_value=1)

    st.markdown("#### Canastas Combinables (Nomenclatura Solapa Datos)")
    col_c1, col_c2, col_c3, col_c4 = st.columns(4)
    with col_c1:
        prod_internet = st.selectbox("Caja 1: Internet", ["Ninguno", "WILTEL 25 MB", "WILTEL 50 MB", "WILTEL 150 MB", "WILTEL 150 MB MESH", "WILTEL 300 MB"])
    with col_c2:
        prod_tv = st.selectbox("Caja 2: Televisión", ["Ninguno", "WILTEL TV HD", "FULL TV HD", "PLAYME TV HD", "PLAYME FULL BOX"])
    with col_c3:
        prod_tel = st.selectbox("Caja 3: Telefonía", ["Ninguno", "Línea Hogar Básica"])
    with col_c4:
        prod_adic = st.selectbox("Caja 4: Adicionales", ["Ninguno", "WILTEL ON ADICIONAL", "WILTEL ON 150 MB", "WILTEL ON 300 MB"])

    # --- CÉREBRO MATEMÁTICO INTERNO ---
    # 1. Reglas lógicas de Hardware según combinación elegida
    costo_equipos = 0.0
    lleva_coaxil = False
    
    # Evaluar ONT e Inclusiones por velocidad o TV
    if "150 MB MESH" in prod_internet:
        costo_equipos += 24.50 + (28.41 * 2)  # F601 + 2 Tenda MX3 (Excepción)
    elif "150 MB" in prod_internet or "300 MB" in prod_internet or "150 MB" in prod_adic or "300 MB" in prod_adic:
        costo_equipos += 35.60  # ONT F6201B estándar
    
    if prod_tv in ["WILTEL TV HD", "FULL TV HD", "PLAYME TV HD"]:
        # Si tiene TV HD cambia a la ONT superior
        if "150 MB MESH" not in prod_internet:
            costo_equipos = 49.40  # Reemplaza por ONT F6600R
        lleva_coaxil = True
        
    # Evaluar Deco STB (Solo en FULL TV HD)
    if prod_tv == "FULL TV HD" or prod_tv == "PLAYME FULL BOX":
        costo_equipos += 35.00  # STB mod HC-C730
        
    # Evaluar Componentes Wiltel On
    if "WILTEL ON" in prod_adic:
        costo_equipos += 28.60 + 20.67  # Dongle + Mini UPS
        if "150 MB" in prod_adic or "300 MB" in prod_adic:
            costo_equipos += 35.60  # Suma ONT F6201B por regla de velocidad combinada

    # Consolidación del Kit Técnico
    costo_materiales = st.session_state.costo_ftth + (st.session_state.costo_coaxil if lleva_coaxil else 0.0)
    inversion_total_usd = st.session_state.mano_obra + costo_equipos + costo_materiales
    inversion_total_ars = inversion_total_usd * tc if moneda == "Pesos ARS" else inversion_total_usd

    # --- SECCIÓN B: SIMULADOR BASE (DESLIZADORES) ---
    st.header("Sección B & C: Ajustes Comerciales y Semáforo de Viabilidad")
    
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        pct_recupero = st.slider("% de Recupero Inicial del Kit", 0, 100, 35) / 100.0
        cargo_instalacion_neto = inversion_total_ars * pct_recupero
        saldo_a_amortizar = inversion_total_ars - cargo_instalacion_neto
        
        # Grossing Up de instalación para mostrar al público si corresponde
        divisor_impuestos = (1.0 - costo_fact)
        cargo_instalacion_publico = (cargo_instalacion_neto / divisor_impuestos) * (1.21 if segmento == "Consumidor Final (Con IVA)" else 1.0)
        st.metric("Cargo de Instalación Sugerido al Público", f"{'$' if moneda == 'Pesos ARS' else 'USD'} {cargo_instalacion_publico:,.2f}")

    # Calcular Costo Recurrente e Inclusión de Margen de la combinación
    costo_directo_acumulado_usd = 0.0
    contribucion_marginal_pesos = 0.0
    
    if "WILTEL ON" in prod_adic:
        cfg_wiltel = st.session_state.costos_directos["Wiltel On"]
        costo_directo_acumulado_usd += cfg_wiltel["costo_usd"]
        # Lógica de Margen Comercial de Contribución
        costo_chip_local = cfg_wiltel["costo_usd"] * (tc if moneda == "Pesos ARS" else 1.0)
        precio_servicio_con_margen = costo_chip_local / (1.0 - (cfg_wiltel["margen_deseado"] / 100.0))
        contribucion_marginal_pesos = precio_servicio_con_margen - costo_chip_local

    costo_directo_local = costo_directo_acumulado_usd * (tc if moneda == "Pesos ARS" else 1.0)
    amortizacion_neta_necesaria = (saldo_a_amortizar / pb_objetivo) + costo_directo_local + contribucion_marginal_pesos
    abono_minimo_sugerido = (amortizacion_neta_necesaria / divisor_impuestos) * (1.21 if segmento == "Consumidor Final (Con IVA)" else 1.0)

    with col_b2:
        abono_comercial_lista = st.slider("Abono Mensual Regular de Lista (Para Simular)", int(abono_minimo_sugerido*0.5), int(abono_minimo_sugerido*2.0), int(abono_minimo_sugerido))
        st.metric("Abono de Lista Sugerido de Partida (Sin Promo)", f"{'$' if moneda == 'Pesos ARS' else 'USD'} {abono_minimo_sugerido:,.2f}")

    # --- SECCIÓN D: ESCALERAS PROMOCIONALES ---
    st.header("Sección D: Configuración de Escalas Promocionales")
    st.write("Configurá los tramos para determinar el impacto real en el Payback del flujo de caja.")
    
    col_d1, col_d2, col_d3, col_d4 = st.columns(4)
    with col_d1:
        meses_t1 = st.number_input("Duración Tramo 1 (Meses)", value=4, min_value=0)
    with col_d2:
        dto_t1 = st.slider("Descuento Tramo 1 (%)", 0, 100, 40) / 100.0
    with col_d3:
        meses_t2 = st.number_input("Duración Tramo 2 (Meses)", value=8, min_value=0)
    with col_d4:
        dto_t2 = st.slider("Descuento Tramo 2 (%)", 0, 100, 20) / 100.0

    # SIMULACIÓN DEL FLUJO MES A MES (Cálculo del Payback Real)
    saldo_pendiente = saldo_a_amortizar
    payback_real = 0.0
    max_meses_simulacion = 36
    
    for mes in range(1, max_meses_simulacion + 1):
        if saldo_pendiente <= 0:
            break
            
        # Determinar el precio final del mes según la escalera
        if mes <= meses_t1:
            precio_mes_final = abono_comercial_lista * (1.0 - dto_t1)
        elif mes <= (meses_t1 + meses_t2):
            precio_mes_final = abono_comercial_lista * (1.0 - dto_t2)
        else:
            precio_mes_final = abono_comercial_lista
            
        # Quitar IVA si corresponde y Costo de Facturación para ver el ingreso NETO real de la empresa
        precio_neto_mes = (precio_mes_final / (1.21 if segmento == "Consumidor Final (Con IVA)" else 1.0)) * divisor_impuestos
        
        # Descontar el Costo Directo Recurrente (Ej. Chip de Datos) primero
        ingreso_libre_para_amortizar = precio_neto_mes - costo_directo_local
        
        if ingreso_libre_para_amortizar > 0:
            if saldo_pendiente > ingreso_libre_para_amortizar:
                saldo_pendiente -= ingreso_libre_para_amortizar
                payback_real += 1.0
            else:
                # Fracción del último mes
                payback_real += (saldo_pendiente / ingreso_libre_para_amortizar)
                saldo_pendiente = 0
        else:
            payback_real = 99.0  # Alerta: El abono no cubre ni los costos directos
            break

    # --- SECCIÓN C: EL SEMÁFORO DE ALERTAS ---
    st.subheader("Veredicto Comercial Financiero (Sección C)")
    if payback_real == 99.0:
        st.error(f"🔴 ALERTA CRÍTICA: El precio promocional no llega a cubrir el costo directo de los insumos y los impuestos.")
    elif payback_real > pb_objetivo:
        st.error(f"🔴 ALERTA: El Payback Real de esta simulación es de {payback_real:.1f} meses. Supera tu objetivo estratégico de {pb_objetivo} meses.")
    else:
        st.success(f"🟢 VIABLE: El Payback Real es de {payback_real:.1f} meses. Cumple con el objetivo máximo de {pb_objetivo} meses.")

    st.info(f"📋 **Resumen del Análisis Técnico:** Costo total del Kit: { '$' if moneda == 'Pesos ARS' else 'USD' } {inversion_total_ars:,.2f} | Hardware: USD {costo_equipos:,.2f} | Materiales Totales: USD {costo_materiales:,.2f}")