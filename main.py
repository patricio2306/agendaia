import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="SIR - Inteligencia Riquelme", layout="wide")

st.title("📊 SIR: Sistema de Inteligencia Riquelme")
st.info("Herramienta de Gestión para Visita DISAMU")

# --- SIDEBAR ---
st.sidebar.header("📂 Carga de Datos")
archivo_prog = st.sidebar.file_uploader("1. Subir Programación", type=None)
archivos_prod = st.sidebar.file_uploader("2. Subir Producción (Ene-Mar)", type=None, accept_multiple_files=True)

if archivo_prog and archivos_prod:
    try:
        # Intentamos leer la programación
        df_prog = pd.read_excel(archivo_prog, skiprows=2)
        
        # Unimos la producción
        lista_prod = []
        for f in archivos_prod:
            # Forzamos lectura flexible
            try:
                temp = pd.read_excel(f)
            except:
                temp = pd.read_csv(f, sep=None, engine='python')
            lista_prod.append(temp)
        
        df_prod = pd.concat(lista_prod, ignore_index=True)
        df_prod.columns = [str(c).strip().upper() for c in df_prod.columns]

        st.success("✅ Archivos cargados correctamente")

        # --- SELECCIÓN MANUAL DE COLUMNAS (Para que no falle) ---
        st.write("### 🛠️ Configuración de Columnas")
        col_list = list(df_prod.columns)
        
        c1, c2, c3 = st.columns(3)
        with c1:
            prof_col = st.selectbox("Columna de Profesional:", col_list, index=0)
        with c2:
            citas_col = st.selectbox("Columna de Citas Totales:", col_list, index=1 if len(col_list)>1 else 0)
        with c3:
            inasis_col = st.selectbox("Columna de Inasistencias:", col_list, index=2 if len(col_list)>2 else 0)

        # --- CÁLCULOS Y GRÁFICOS ---
        resumen = df_prod.groupby(prof_col).agg({
            citas_col: 'sum',
            inasis_col: 'sum'
        }).reset_index()
        
        resumen['% INASISTENCIA'] = (resumen[inasis_col] / resumen[citas_col] * 100).round(1)

        st.divider()
        st.write(f"### 📈 Análisis de Producción por Profesional")
        
        fig = px.bar(resumen, x=prof_col, y=[citas_col, inasis_col], 
                     title="Producción vs Inasistencias", barmode='group')
        st.plotly_chart(fig, use_container_width=True)

        st.write("#### 📄 Detalle para Informe")
        st.dataframe(resumen.sort_values(by='% INASISTENCIA', ascending=False), use_container_width=True)

    except Exception as e:
        st.error(f"Hubo un problema al procesar los datos: {e}")
        st.info("Tip: Prueba abriendo tus archivos Excel en tu PC, dales a 'Guardar como' -> 'Libro de Excel (.xlsx)' y vuelve a subirlos.")
else:
    st.warning("👈 Pato, carga los archivos en la izquierda para activar el Dashboard.")