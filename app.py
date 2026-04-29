import streamlit as st
import pandas as pd
import io
from PIL import Image
import os

# ── Configuración de página ───────────────────────────────────────────────────
st.set_page_config(
    page_title="San Pretta · Inventario",
    page_icon="🌸",
    layout="centered",
)

# ── Paleta & estilos ──────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400&family=DM+Sans:wght@300;400;500&display=swap');

/* ─── Reset y base ─── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background-color: #F7F4EF;
}

/* ─── Header ─── */
.sp-header {
    background: #ffffff;
    border-bottom: 1px solid #D8CFC4;
    padding: 20px 32px 16px;
    margin: -1rem -1rem 0 -1rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.sp-logo-text {
    font-family: 'Cormorant Garamond', serif;
    font-size: 2rem;
    font-style: italic;
    color: #2C2C2C;
    letter-spacing: -0.5px;
}
.sp-subtitle {
    font-family: 'Cormorant Garamond', serif;
    font-size: 0.85rem;
    color: #8A8078;
    margin-top: 2px;
}
.sp-deco { color: #C9A98A; font-size: 1.4rem; }

/* ─── Sección pasos ─── */
.sp-step {
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    color: #C9A98A;
    font-size: 0.8rem;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 4px;
}
.sp-section-title {
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.1rem;
    color: #2C2C2C;
    margin-bottom: 12px;
}
.sp-divider {
    border: none;
    border-top: 1px solid #D8CFC4;
    margin: 24px 0;
}

/* ─── Cards de métricas ─── */
.sp-card {
    background: #ffffff;
    border: 1px solid #D8CFC4;
    border-radius: 4px;
    padding: 16px;
    text-align: center;
}
.sp-card-icon { font-size: 1.3rem; color: #C9A98A; }
.sp-card-label { font-size: 0.72rem; color: #8A8078; margin: 4px 0 6px; text-transform: uppercase; letter-spacing: 0.5px; }
.sp-card-value { font-family: 'Cormorant Garamond', serif; font-size: 2rem; font-weight: 600; color: #2C2C2C; }
.sp-card-value.ok   { color: #6B8F71; }
.sp-card-value.err  { color: #B5634A; }

/* ─── Botones ─── */
.stButton > button {
    background-color: #C9A98A !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 2px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.9rem !important;
    padding: 10px 28px !important;
    transition: background 0.2s !important;
}
.stButton > button:hover {
    background-color: #A8845F !important;
}

/* ─── Input de búsqueda ─── */
.stTextInput > div > div > input {
    border: 1px solid #C9A98A !important;
    border-radius: 2px !important;
    font-size: 1.1rem !important;
    text-align: center !important;
    background: #ffffff !important;
    color: #2C2C2C !important;
    padding: 12px !important;
}
.stTextInput > div > div > input:focus {
    box-shadow: 0 0 0 2px #C9A98A44 !important;
}

/* ─── Upload ─── */
.stFileUploader > div {
    border: 1px dashed #C9A98A !important;
    border-radius: 2px !important;
    background: #ffffff !important;
}

/* ─── Log ─── */
.sp-log {
    background: #ffffff;
    border: 1px solid #D8CFC4;
    border-radius: 2px;
    padding: 12px 16px;
    font-family: 'Courier New', monospace;
    font-size: 0.82rem;
    color: #2C2C2C;
    height: 200px;
    overflow-y: auto;
    line-height: 1.8;
}
.log-ok  { color: #6B8F71; }
.log-err { color: #B5634A; }
.log-info { color: #8A8078; }

/* ─── Tabla de diferencias ─── */
.stDataFrame { border: 1px solid #D8CFC4 !important; border-radius: 2px !important; }

/* ─── Ajuda popup ─── */
.sp-help {
    background: #ffffff;
    border: 1px solid #D8CFC4;
    border-radius: 4px;
    padding: 20px 24px;
}
.sp-help-step {
    display: flex;
    gap: 12px;
    margin-bottom: 14px;
    align-items: flex-start;
}
.sp-help-num {
    font-family: 'Cormorant Garamond', serif;
    font-style: italic;
    color: #C9A98A;
    font-size: 0.85rem;
    min-width: 24px;
    padding-top: 2px;
}
.sp-help-body strong { color: #2C2C2C; font-size: 0.9rem; }
.sp-help-body span   { color: #8A8078; font-size: 0.82rem; display: block; margin-top: 2px; }

/* Ocultar cosas de Streamlit */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 0 !important; }

/* Ocultar el botón submit del form del scanner (el Enter del scanner ya lo dispara) */
[data-testid="stForm"] [data-testid="stFormSubmitButton"] {
    display: none !important;
}
/* Quitar el borde del form */
[data-testid="stForm"] {
    border: none !important;
    padding: 0 !important;
}
</style>
""", unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────────────────────
if "df"            not in st.session_state: st.session_state.df = None
if "log"           not in st.session_state: st.session_state.log = []
if "ok_count"      not in st.session_state: st.session_state.ok_count = 0
if "err_count"     not in st.session_state: st.session_state.err_count = 0
if "ultimo_estado" not in st.session_state: st.session_state.ultimo_estado = "—"
if "ultimo_color"  not in st.session_state: st.session_state.ultimo_color = ""


def agregar_log(msg, tipo="info"):
    clase = {"ok": "log-ok", "err": "log-err", "info": "log-info"}.get(tipo, "")
    st.session_state.log.insert(0, f'<span class="{clase}">{msg}</span>')
    if len(st.session_state.log) > 100:
        st.session_state.log = st.session_state.log[:100]


# ── HEADER ────────────────────────────────────────────────────────────────────
logo_path = os.path.join(os.path.dirname(__file__), "logo_sanpretta.png")

st.markdown('<div class="sp-header">', unsafe_allow_html=True)
col_logo, col_deco = st.columns([6, 1])
with col_logo:
    if os.path.exists(logo_path):
        logo = Image.open(logo_path)
        st.image(logo, width=200)
    else:
        st.markdown('<div class="sp-logo-text">San Pretta</div>', unsafe_allow_html=True)
    st.markdown('<div class="sp-subtitle">Sistema de Control de Inventario</div>',
                unsafe_allow_html=True)
with col_deco:
    st.markdown('<div class="sp-deco" style="padding-top:12px">✦</div>',
                unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ── PASO 01 · CARGA DE ARCHIVO ────────────────────────────────────────────────
st.markdown('<p class="sp-step">01 — Cargar archivo</p>', unsafe_allow_html=True)

col_upload, col_help = st.columns([5, 1])
with col_upload:
    archivo = st.file_uploader(
        "Subí el Excel exportado desde Dux",
        type=["xlsx", "xls", "csv"],
        label_visibility="collapsed",
    )

with col_help:
    with st.popover("?", use_container_width=True):
        st.markdown("""
<div class="sp-help">
<strong style="font-family:'Cormorant Garamond',serif;font-size:1.1rem;color:#2C2C2C">
✦ &nbsp;Exportar desde Dux Software
</strong>
<p style="color:#8A8078;font-size:0.82rem;margin:6px 0 16px">Seguí estos pasos antes de subir el archivo</p>
<div class="sp-help-step">
  <span class="sp-help-num">01</span>
  <div class="sp-help-body"><strong>Ingresá al módulo de Stock</strong>
  <span>Stock → Consulta de stock</span></div>
</div>
<div class="sp-help-step">
  <span class="sp-help-num">02</span>
  <div class="sp-help-body"><strong>Aplicá los filtros que necesites</strong>
  <span>Podés filtrar por depósito, rubro o producto.<br>Si querés exportar todo, dejá los filtros vacíos.</span></div>
</div>
<div class="sp-help-step">
  <span class="sp-help-num">03</span>
  <div class="sp-help-body"><strong>Hacé clic en Exportar</strong>
  <span>Botón arriba a la derecha de la pantalla.<br>Dux genera un archivo .xlsx automáticamente.</span></div>
</div>
<div class="sp-help-step">
  <span class="sp-help-num">04</span>
  <div class="sp-help-body"><strong>Subí el archivo aquí</strong>
  <span>Arrastrá el .xlsx a la zona de carga<br>o hacé clic en "Browse files".</span></div>
</div>
</div>
""", unsafe_allow_html=True)

if archivo and st.session_state.get("archivo_cargado") != archivo.name:
    try:
        if archivo.name.endswith(".csv"):
            df = pd.read_csv(archivo, skiprows=2, sep=None, engine="python",
                             encoding="latin-1", on_bad_lines="skip")
        else:
            df = pd.read_excel(archivo, skiprows=2)

        df.columns = [str(c).strip() for c in df.columns]

        if "Código Barra" not in df.columns:
            st.error("⚠️ El archivo no tiene la columna 'Código Barra'. Verificá que exportaste correctamente desde Dux.")
        else:
            df["Conteo"] = 0
            df["Código Barra"] = (df["Código Barra"].astype(str)
                                  .str.replace(r"\.0$", "", regex=True).str.strip())
            df["_search_key"] = df["Código Barra"].str.lstrip("0")

            agregar_log(f"── Archivo cargado: {archivo.name} ({len(df)} productos) ──", "info")
            st.session_state.ok_count  = 0
            st.session_state.err_count = 0
            st.session_state.ultimo_estado = "—"
            st.session_state.df = df
            st.session_state.archivo_cargado = archivo.name
            st.success(f"✦  {len(df)} productos cargados · {archivo.name}")

    except Exception as e:
        st.error(f"Error al leer el archivo: {e}")
elif archivo and st.session_state.get("archivo_cargado") == archivo.name:
    # Archivo ya procesado: mostrar info sin tocar los conteos
    st.success(f"✦  {len(st.session_state.df)} productos cargados · {archivo.name}")

st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)


# ── PASO 02 · ESCANEO ─────────────────────────────────────────────────────────
st.markdown('<p class="sp-step">02 — Escaneo de códigos</p>', unsafe_allow_html=True)
st.markdown('<p style="text-align:center;color:#8A8078;font-family:\'Cormorant Garamond\',serif;'
            'font-style:italic;font-size:0.9rem;margin-bottom:8px">— Ingresá o escaneá el código de barra —</p>',
            unsafe_allow_html=True)

# Formulario con clear_on_submit: el campo se vacía solo al apretar Enter
with st.form(key="form_scanner", clear_on_submit=True, border=False):
    codigo = st.text_input(
        "codigo",
        value="",
        placeholder="Escanear o tipear código...",
        label_visibility="collapsed",
        key="campo_codigo",
    )
    # Submit oculto: el scanner manda Enter y el form se submitea solo
    submitted = st.form_submit_button("Procesar", use_container_width=True)

# Auto-foco persistente: corre cada rerun, busca el input del form y lo enfoca
st.markdown(
    """
    <script>
        (function() {
            function focus() {
                const doc = window.parent.document;
                const inputs = doc.querySelectorAll('input[aria-label="codigo"]');
                if (inputs.length > 0) {
                    inputs[0].focus();
                    inputs[0].select();
                    return true;
                }
                return false;
            }
            // Intenta varias veces hasta que el input esté en el DOM
            let tries = 0;
            const interval = setInterval(function() {
                if (focus() || tries++ > 20) clearInterval(interval);
            }, 100);
        })();
    </script>
    """,
    unsafe_allow_html=True,
)

if submitted and codigo:
    if st.session_state.df is None:
        st.warning("Primero cargá un archivo de stock.")
    else:
        df = st.session_state.df
        busqueda = codigo.strip().lstrip("0")
        matches = df.index[df["_search_key"] == busqueda].tolist()

        if matches:
            idx = matches[0]
            df.at[idx, "Conteo"] += 1
            nombre = df.at[idx, "Producto"] if "Producto" in df.columns else "Producto"
            n = df.at[idx, "Conteo"]
            st.session_state.ok_count += 1
            st.session_state.ultimo_estado = "OK ✓"
            st.session_state.ultimo_color  = "ok"
            agregar_log(f"✓  ×{n}  {nombre}", "ok")
            st.session_state.df = df
        else:
            st.session_state.err_count += 1
            st.session_state.ultimo_estado = "ERROR ✕"
            st.session_state.ultimo_color  = "err"
            agregar_log(f"✕  No encontrado: {codigo.strip()}", "err")

    st.rerun()

st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)


# ── INDICADORES ───────────────────────────────────────────────────────────────
total = st.session_state.ok_count + st.session_state.err_count

c1, c2, c3, c4 = st.columns(4)
cards = [
    (c1, "◈", "Último scan",      st.session_state.ultimo_estado, st.session_state.ultimo_color),
    (c2, "✓", "Encontrados",      str(st.session_state.ok_count),  "ok"),
    (c3, "✕", "No encontrados",   str(st.session_state.err_count), "err"),
    (c4, "◉", "Total scans",      str(total),                      ""),
]
for col, icon, label, valor, color_cls in cards:
    with col:
        st.markdown(f"""
<div class="sp-card">
  <div class="sp-card-icon">{icon}</div>
  <div class="sp-card-label">{label}</div>
  <div class="sp-card-value {color_cls}">{valor}</div>
</div>""", unsafe_allow_html=True)

st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)


# ── LOG ───────────────────────────────────────────────────────────────────────
st.markdown('<p class="sp-step">Registro de actividad</p>', unsafe_allow_html=True)
log_html = "<br>".join(st.session_state.log) if st.session_state.log else \
    '<span class="log-info">Sin actividad aún...</span>'
st.markdown(f'<div class="sp-log">{log_html}</div>', unsafe_allow_html=True)

st.markdown('<hr class="sp-divider">', unsafe_allow_html=True)


# ── PASO 03 · GENERAR REPORTE ─────────────────────────────────────────────────
st.markdown('<p class="sp-step">03 — Generar reporte</p>', unsafe_allow_html=True)

col_btn, col_reset = st.columns([3, 1])

with col_btn:
    if st.button("Generar Reporte Excel", use_container_width=True):
        if st.session_state.df is None:
            st.warning("Primero cargá un archivo.")
        else:
            df = st.session_state.df.copy()

            # Detectar columna de stock
            col_stock = next(
                (c for c in ["LOCAL", "Stock Real", "Stock Disponible"]
                 if c in df.columns), None)

            if col_stock:
                stock_teorico = pd.to_numeric(df[col_stock], errors="coerce").fillna(0)
                df["Diferencia"] = df["Conteo"] - stock_teorico
            else:
                stock_teorico = pd.Series([0] * len(df))
                df["Diferencia"] = df["Conteo"]

            total_esperado   = stock_teorico.sum() if col_stock else 0
            total_contado    = df["Conteo"].sum()
            diferencia_neta  = total_contado - total_esperado
            items_error      = len(df[df["Diferencia"] != 0])

            df_stats = pd.DataFrame({
                "Métrica": [
                    "Total Unidades Esperadas (Sistema)",
                    "Total Unidades Contadas (Físico)",
                    "Diferencia Neta Unidades",
                    "Cant. Productos con Diferencia",
                ],
                "Valor": [total_esperado, total_contado, diferencia_neta, items_error],
            })

            df_errores  = df[df["Diferencia"] != 0].copy().drop(columns=["_search_key"], errors="ignore")
            df_completo = df.drop(columns=["_search_key"], errors="ignore")

            fila_titulo = len(df_stats) + 1 + 2
            fila_datos  = fila_titulo + 1

            output = io.BytesIO()
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                df_stats.to_excel(writer, sheet_name="Resumen y Fallas",
                                  index=False, startrow=0)
                ws = writer.sheets["Resumen y Fallas"]
                ws.cell(row=fila_titulo + 1, column=1,
                        value="── ARTÍCULOS CON DIFERENCIAS ──")
                df_errores.to_excel(writer, sheet_name="Resumen y Fallas",
                                    index=False, startrow=fila_datos)
                df_completo.to_excel(writer, sheet_name="Base Completa", index=False)

            output.seek(0)
            st.download_button(
                label=f"⬇ Descargar reporte ({items_error} artículos con diferencia)",
                data=output,
                file_name="reporte_inventario_sanpretta.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

with col_reset:
    if st.button("Reiniciar sesión", use_container_width=True):
        for key in ["df", "log", "ok_count", "err_count",
                    "ultimo_estado", "ultimo_color", "campo_codigo",
                    "archivo_cargado"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()
