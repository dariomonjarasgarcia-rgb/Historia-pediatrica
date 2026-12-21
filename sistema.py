import html
import re
from datetime import date

import streamlit as st
from supabase import create_client, Client
from fpdf import FPDF


# =========================================================
# CONFIGURACIÓN
# =========================================================
st.set_page_config(
    page_title="ECE Pediátrico | Expediente Clínico",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Paleta: navy profundo + teal clínico + superficies azul pizarra.
st.markdown(
    """
    <style>
    :root {
        --bg: #08111f;
        --surface: #101d30;
        --surface-2: #14243a;
        --surface-3: #1a2d46;
        --line: #263b55;
        --text: #edf4fa;
        --muted: #9aadc1;
        --teal: #59d5c5;
        --teal-dark: #153f43;
        --blue: #83baf5;
        --coral: #f2a08f;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 15% 0%, rgba(43, 102, 117, .16), transparent 34%),
            var(--bg);
        color: var(--text);
    }
    [data-testid="stHeader"] { background: rgba(8,17,31,.82); }
    [data-testid="stToolbar"] { visibility: hidden; }
    .block-container {
        max-width: 1440px;
        padding-top: 1.4rem;
        padding-bottom: 3rem;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #0c1829;
        border-right: 1px solid var(--line);
    }
    section[data-testid="stSidebar"] > div { padding-top: 1.2rem; }
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--muted);
    }
    section[data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: .45rem .55rem;
        border-radius: 9px;
    }

    /* Marca y encabezados */
    .brand-lockup {
        display: flex; align-items: center; gap: 12px;
        padding: .25rem 0 1.15rem;
        border-bottom: 1px solid var(--line);
        margin-bottom: 1.35rem;
    }
    .brand-mark {
        display: grid; place-items: center;
        width: 44px; height: 44px; border-radius: 14px;
        background: linear-gradient(145deg, #63dfcf, #2b9d9e);
        color: #062327; font-size: 1.35rem; font-weight: 900;
        box-shadow: 0 8px 24px rgba(58,194,181,.18);
    }
    .brand-name { color: var(--text); font-size: 1.22rem; font-weight: 850; letter-spacing: -.04em; }
    .brand-name span { color: var(--teal); }
    .brand-caption { color: var(--muted); font-size: .76rem; margin-top: 2px; }
    .eyebrow {
        color: var(--teal); text-transform: uppercase; letter-spacing: .13em;
        font-size: .68rem; font-weight: 800; margin-bottom: .35rem;
    }
    .page-title {
        color: var(--text); font-size: 1.75rem; font-weight: 800;
        letter-spacing: -.045em; line-height: 1.15; margin: 0;
    }
    .page-subtitle { color: var(--muted); font-size: .91rem; margin-top: .4rem; }

    /* Paneles */
    .panel {
        background: linear-gradient(145deg, rgba(20,36,58,.98), rgba(15,29,47,.98));
        border: 1px solid var(--line); border-radius: 17px;
        padding: 1.15rem 1.25rem; margin: .55rem 0 1rem;
        box-shadow: 0 12px 30px rgba(0,0,0,.13);
    }
    .panel-heading {
        color: var(--text); font-size: .98rem; font-weight: 750;
        padding-bottom: .7rem; margin-bottom: .85rem;
        border-bottom: 1px solid rgba(154,173,193,.14);
    }
    .patient-hero {
        display: flex; justify-content: space-between; align-items: center;
        gap: 1rem; flex-wrap: wrap;
        background: linear-gradient(115deg, #12333c, #14263d 65%, #17243a);
        border: 1px solid #28515a; border-left: 4px solid var(--teal);
        border-radius: 17px; padding: 1rem 1.25rem; margin: .6rem 0 1.25rem;
    }
    .patient-hero-name { font-size: 1.2rem; font-weight: 800; color: #f4fbff; }
    .patient-meta { color: #b4c8d8; font-size: .82rem; margin-top: .28rem; }
    .status-pill {
        display: inline-flex; align-items: center; gap: 6px;
        border: 1px solid rgba(89,213,197,.34); color: var(--teal);
        background: rgba(89,213,197,.1); border-radius: 999px;
        padding: .32rem .7rem; font-size: .73rem; font-weight: 750;
    }
    .metric-tile {
        background: #0d192a; border: 1px solid var(--line);
        border-radius: 13px; padding: .8rem .9rem; min-height: 82px;
    }
    .metric-label { color: var(--muted); font-size: .72rem; font-weight: 650; }
    .metric-value { color: var(--teal); font-size: 1.25rem; font-weight: 800; margin-top: .25rem; }
    .helper { color: var(--muted); font-size: .8rem; }
    .empty-state {
        border: 1px dashed #38506c; border-radius: 15px; padding: 1.3rem;
        color: var(--muted); background: rgba(16,29,48,.55); text-align: center;
    }

    /* Controles */
    label, .stMarkdown p, .stCaption { color: var(--text); }
    input, textarea {
        color: var(--text) !important;
        caret-color: var(--teal) !important;
    }
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div,
    div[data-baseweb="select"] > div {
        background: #0b1727 !important;
        border: 1px solid #304660 !important;
        border-radius: 10px !important;
    }
    div[data-baseweb="select"] span { color: var(--text) !important; }
    input::placeholder, textarea::placeholder { color: #73869c !important; }
    div[data-testid="stDateInput"] input,
    div[data-testid="stNumberInput"] input { color: var(--text) !important; }
    div[data-testid="stExpander"] {
        background: #101d30; border: 1px solid var(--line); border-radius: 13px;
    }
    div[data-testid="stExpander"] summary { color: var(--text); }
    div.stButton > button, div.stDownloadButton > button {
        border-radius: 10px; min-height: 2.55rem; font-weight: 750;
        border: 1px solid #35516c; background: #192b43; color: var(--text);
        transition: .16s ease;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        border-color: var(--teal); color: var(--teal);
    }
    div.stButton > button[kind="primary"],
    div.stDownloadButton > button[kind="primary"] {
        background: linear-gradient(135deg, #68dfcf, #38aaa9);
        border: 0; color: #062327 !important;
    }
    div.stButton > button[kind="primary"] p,
    div.stDownloadButton > button[kind="primary"] p { color: #062327 !important; }
    hr { border-color: var(--line); }
    [data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 10px; }
    @media (max-width: 700px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .page-title { font-size: 1.45rem; }
        .patient-hero { padding: .9rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# UTILIDADES
# =========================================================
def esc(value) -> str:
    """Escapa texto dinámico antes de insertarlo en HTML."""
    return html.escape(str(value if value is not None else ""))


def calcular_edad(f_nac: date) -> str:
    if not f_nac:
        return "-"
    hoy = date.today()
    anios = hoy.year - f_nac.year - ((hoy.month, hoy.day) < (f_nac.month, f_nac.day))
    meses = (hoy.year - f_nac.year) * 12 + hoy.month - f_nac.month - (hoy.day < f_nac.day)
    if anios >= 2:
        return f"{anios} años, {meses % 12} meses"
    if meses >= 1:
        return f"{meses} meses"
    return f"{(hoy - f_nac).days} días"


def fecha_desde_registro(valor):
    if not valor:
        return None
    if isinstance(valor, date):
        return valor
    try:
        return date.fromisoformat(str(valor)[:10])
    except (TypeError, ValueError):
        return None


def limpiar_pdf(texto: str) -> str:
    if texto is None or str(texto).strip() == "":
        return "-"
    s = str(texto)
    reemplazos = {
        "°": " ", "–": "-", "—": "-", "“": '"', "”": '"',
        "‘": "'", "’": "'", "•": "-", "²": "2", "₀": "0",
        "₂": "2", "≥": ">=", "≤": "<=",
    }
    for k, v in reemplazos.items():
        s = s.replace(k, v)
    return s.encode("latin-1", "replace").decode("latin-1")


def generar_pdf_expediente(p: dict, notas: list, vacunas: list) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_fill_color(11, 57, 84)
    pdf.rect(0, 0, 210, 20, "F")
    pdf.set_y(5)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 13)
    pdf.cell(0, 6, limpiar_pdf("ECE PEDIÁTRICO | EXPEDIENTE ELECTRÓNICO"), ln=True, align="C")
    pdf.set_font("Arial", "", 8)
    pdf.cell(0, 4.5, limpiar_pdf(f"Fecha de impresión: {date.today():%d/%m/%Y}"), ln=True, align="C")
    pdf.set_text_color(20, 20, 20)
    pdf.ln(7)

    def bloque(titulo):
        pdf.ln(2)
        pdf.set_fill_color(232, 240, 250)
        pdf.set_font("Arial", "B", 10)
        pdf.cell(0, 7, limpiar_pdf(titulo), ln=True, fill=True)
        pdf.set_font("Arial", "", 9)

    def linea(clave, valor):
        pdf.set_font("Arial", "B", 9)
        pdf.write(5, limpiar_pdf(f"{clave}: "))
        pdf.set_font("Arial", "", 9)
        pdf.multi_cell(0, 5, limpiar_pdf(valor))

    bloque("1. IDENTIFICACIÓN")
    fnac = fecha_desde_registro(p.get("fecha_nacimiento"))
    linea("Paciente", f"{p.get('nombre', '')} ({p.get('sexo', '-')})")
    linea("Fecha de nac. / Edad", f"{p.get('fecha_nacimiento', '-')} | {calcular_edad(fnac)}")
    linea("Tutor / Parentesco / Tel", f"{p.get('tutor', '-')} ({p.get('parentesco', '-')}) | {p.get('telefono', '-')}")
    linea("Domicilio", p.get("domicilio", "-"))

    hc = p.get("datos_hc") or {}
    bloque("2. HISTORIA CLÍNICA INICIAL")
    for key, label in [
        ("perinatales", "Antecedentes perinatales"),
        ("ahf", "Antecedentes heredofamiliares"),
        ("motivo", "Motivo / Padecimiento actual"),
        ("exploracion", "Exploración física"),
        ("auxiliares", "Auxiliares"),
        ("dx", "Impresión diagnóstica"),
        ("plan", "Plan inicial"),
    ]:
        if hc.get(key):
            linea(label, hc.get(key))

    if notas:
        bloque("3. NOTAS DE EVOLUCIÓN / SEGUIMIENTO")
        for n in notas:
            pdf.set_font("Arial", "B", 9)
            pdf.cell(
                0, 6,
                limpiar_pdf(
                    f"Fecha: {n.get('fecha')} | Peso: {n.get('peso') or '-'} kg | "
                    f"Talla: {n.get('talla') or '-'} cm | Temp: {n.get('temp') or '-'} | "
                    f"FC: {n.get('fc') or '-'}"
                ),
                ln=True,
            )
            for key, label in [
                ("subjetivo", "S"), ("objetivo", "O"),
                ("analisis", "A"), ("plan", "P"),
            ]:
                linea(label, n.get(key))
            pdf.ln(1)

    if vacunas:
        bloque("4. ESQUEMA DE VACUNACIÓN")
        for v in vacunas:
            estado = "Aplicada" if v.get("aplicada") else "Pendiente"
            linea(
                f"{v.get('biologico')} ({v.get('dosis') or '-'})",
                f"{estado} | Fecha: {v.get('fecha_aplicacion') or '-'} | "
                f"Próxima: {v.get('proxima_dosis') or '-'}",
            )

    salida = pdf.output(dest="S")
    return salida.encode("latin-1") if isinstance(salida, str) else bytes(salida)


def encabezado(seccion: str, descripcion: str):
    st.markdown(
        f"""
        <div class="eyebrow">Expediente clínico electrónico</div>
        <div class="page-title">{esc(seccion)}</div>
        <div class="page-subtitle">{esc(descripcion)}</div>
        """,
        unsafe_allow_html=True,
    )


def panel_inicio(titulo: str):
    st.markdown(
        f'<div class="panel-heading">{esc(titulo)}</div>',
        unsafe_allow_html=True,
    )


def mostrar_paciente(p):
    if not p:
        return
    fnac = fecha_desde_registro(p.get("fecha_nacimiento"))
    st.markdown(
        f"""
        <div class="patient-hero">
          <div>
            <div class="eyebrow">Paciente seleccionado</div>
            <div class="patient-hero-name">{esc(p.get("nombre") or "Sin nombre")}</div>
            <div class="patient-meta">
              {esc(calcular_edad(fnac))} &nbsp;·&nbsp; {esc(p.get("sexo") or "Sexo no especificado")}
              &nbsp;·&nbsp; Tutor: {esc(p.get("tutor") or "No registrado")}
              &nbsp;·&nbsp; Tel: {esc(p.get("telefono") or "No registrado")}
            </div>
          </div>
          <span class="status-pill">● EXPEDIENTE ACTIVO</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def consultar_registros(tabla: str, paciente_id: str, user_id: str, orden: str, descendente=True):
    return (
        supabase.table(tabla)
        .select("*")
        .eq("paciente_id", paciente_id)
        .eq("user_id", user_id)
        .order(orden, desc=descendente)
        .execute()
        .data or []
    )


# =========================================================
# CONEXIÓN
# =========================================================
@st.cache_resource
def get_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)


try:
    supabase = get_supabase()
except Exception:
    st.error("No se pudo conectar con Supabase. Verifica SUPABASE_URL y SUPABASE_KEY en los Secrets de Streamlit.")
    st.stop()


# =========================================================
# ESTADO Y AUTENTICACIÓN
# =========================================================
if "user" not in st.session_state:
    st.session_state.user = None
if "paciente_activo" not in st.session_state:
    st.session_state.paciente_activo = None

def marca():
    st.markdown(
        """
        <div class="brand-lockup">
          <div class="brand-mark">+</div>
          <div>
            <div class="brand-name">ECE <span>Pediátrico</span></div>
            <div class="brand-caption">Expediente clínico electrónico</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


if not st.session_state.user:
    left, center, right = st.columns([1, 1.15, 1])
    with center:
        marca()
        st.markdown('<div class="eyebrow">Área de profesionales de salud</div>', unsafe_allow_html=True)
        st.markdown('<div class="page-title">Bienvenido de nuevo</div>', unsafe_allow_html=True)
        st.markdown('<div class="page-subtitle">Accede a tu espacio de trabajo clínico.</div>', unsafe_allow_html=True)
        st.write("")
        with st.container(border=True):
            modo = st.radio("Acceso", ["Iniciar sesión", "Crear cuenta"], horizontal=True)
            email = st.text_input("Correo electrónico", placeholder="medico@correo.com")
            password = st.text_input("Contraseña", type="password")
            if modo == "Iniciar sesión":
                if st.button("Entrar al expediente", type="primary", use_container_width=True):
                    try:
                        if not email.strip() or not password:
                            st.warning("Ingresa tu correo y contraseña.")
                        else:
                            res = supabase.auth.sign_in_with_password(
                                {"email": email.strip(), "password": password}
                            )
                            st.session_state.user = res.user
                            st.rerun()
                    except Exception:
                        st.error("No se pudo iniciar sesión. Verifica tus datos e inténtalo de nuevo.")
            else:
                if st.button("Crear cuenta", type="primary", use_container_width=True):
                    try:
                        if not email.strip() or not password:
                            st.warning("Ingresa correo y contraseña.")
                        else:
                            supabase.auth.sign_up(
                                {"email": email.strip(), "password": password}
                            )
                            st.success("Cuenta creada. Si Supabase solicita confirmar el correo, revisa tu bandeja de entrada.")
                    except Exception:
                        st.error("No se pudo crear la cuenta. Verifica los datos e inténtalo de nuevo.")
    st.stop()


user_id = st.session_state.user.id

# Recuperar pacientes del usuario autenticado.
try:
    pacientes = (
        supabase.table("pacientes")
        .select("*")
        .eq("user_id", user_id)
        .order("updated_at", desc=True)
        .execute()
        .data or []
    )
except Exception:
    st.error("No fue posible cargar los pacientes. Verifica la conexión y los permisos de Supabase.")
    st.stop()

# Revalidar paciente activo contra la lista del usuario autenticado.
activo_id = (st.session_state.paciente_activo or {}).get("id")
p_act = next((p for p in pacientes if p.get("id") == activo_id), None)
st.session_state.paciente_activo = p_act

# =========================================================
# NAVEGACIÓN
# =========================================================
with st.sidebar:
    marca()
    st.markdown('<div class="eyebrow">Menú principal</div>', unsafe_allow_html=True)
    secciones = {
        "Inicio / pacientes": "👥",
        "Historia clínica": "📋",
        "Notas de evolución": "📝",
        "Vacunas": "💉",
        "Exportar expediente": "📄",
    }
    seccion = st.radio(
        "Navegación",
        list(secciones.keys()),
        format_func=lambda x: f"{secciones[x]}  {x}",
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**Paciente en contexto**")
    if pacientes:
        opciones = {f"{p.get('nombre', 'Sin nombre')} · {calcular_edad(fecha_desde_registro(p.get('fecha_nacimiento')))}": p for p in pacientes}
        etiquetas = list(opciones.keys())
        etiqueta_actual = next(
            (k for k, v in opciones.items() if p_act and v.get("id") == p_act.get("id")),
            etiquetas[0],
        )
        elegido = st.selectbox(
            "Seleccionar paciente",
            etiquetas,
            index=etiquetas.index(etiqueta_actual),
            label_visibility="collapsed",
        )
        seleccionado = opciones[elegido]
        if not p_act or seleccionado.get("id") != p_act.get("id"):
            st.session_state.paciente_activo = seleccionado
            st.rerun()
    else:
        st.caption("Aún no hay pacientes registrados.")
    st.divider()
    st.caption(f"Sesión: {getattr(st.session_state.user, 'email', '') or 'Usuario autenticado'}")
    if st.button("Cerrar sesión", use_container_width=True):
        try:
            supabase.auth.sign_out()
        finally:
            st.session_state.user = None
            st.session_state.paciente_activo = None
            st.rerun()

p_act = st.session_state.paciente_activo
mostrar_paciente(p_act)


# =========================================================
# 1. INICIO / PACIENTES
# =========================================================
if seccion == "Inicio / pacientes":
    encabezado("Panel de pacientes", "Busca, consulta y registra pacientes de tu práctica.")
    total = len(pacientes)
    activos = 1 if p_act else 0
    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(f'<div class="metric-tile"><div class="metric-label">PACIENTES REGISTRADOS</div><div class="metric-value">{total}</div></div>', unsafe_allow_html=True)
    with m2:
        st.markdown(f'<div class="metric-tile"><div class="metric-label">EXPEDIENTE EN CONTEXTO</div><div class="metric-value">{activos}</div></div>', unsafe_allow_html=True)
    with m3:
        st.markdown(f'<div class="metric-tile"><div class="metric-label">FECHA DE TRABAJO</div><div class="metric-value">{date.today():%d/%m/%Y}</div></div>', unsafe_allow_html=True)

    st.write("")
    col_list, col_new = st.columns([1.25, 1], gap="large")
    with col_list:
        with st.container(border=True):
            panel_inicio("Directorio de pacientes")
            busqueda = st.text_input("Buscar", placeholder="Nombre o teléfono…", label_visibility="collapsed")
            filtrados = [
                p for p in pacientes
                if busqueda.lower() in (p.get("nombre") or "").lower()
                or busqueda.lower() in (p.get("telefono") or "").lower()
            ]
            if not filtrados:
                st.markdown('<div class="empty-state">No hay pacientes que coincidan con la búsqueda.</div>', unsafe_allow_html=True)
            else:
                for p in filtrados:
                    fnac = fecha_desde_registro(p.get("fecha_nacimiento"))
                    c_info, c_action = st.columns([3, 1])
                    with c_info:
                        st.markdown(f"**{esc(p.get('nombre') or 'Sin nombre')}**")
                        st.caption(f"{calcular_edad(fnac)} · {p.get('sexo') or 'Sexo no registrado'} · {p.get('telefono') or 'Sin teléfono'}")
                    with c_action:
                        if st.button("Abrir", key=f"abrir_{p['id']}", use_container_width=True):
                            st.session_state.paciente_activo = p
                            st.rerun()
                    st.divider()
    with col_new:
        with st.container(border=True):
            panel_inicio("Registrar paciente")
            st.caption("Los campos marcados con * son obligatorios.")
            n_nombre = st.text_input("Nombre completo *", key="new_nombre")
            n_fnac = st.date_input("Fecha de nacimiento", value=date(2022, 1, 1), max_value=date.today(), key="new_fnac")
            n_sexo = st.selectbox("Sexo", ["Masculino", "Femenino"], key="new_sexo")
            n_tutor = st.text_input("Nombre del tutor", key="new_tutor")
            n_par = st.text_input("Parentesco", key="new_parentesco")
            n_tel = st.text_input("Teléfono", key="new_telefono")
            n_dom = st.text_area("Domicilio", height=80, key="new_domicilio")
            if st.button("Guardar paciente", type="primary", use_container_width=True):
                if not n_nombre.strip():
                    st.error("El nombre del paciente es obligatorio.")
                else:
                    try:
                        nuevo = {
                            "user_id": user_id,
                            "nombre": n_nombre.strip(),
                            "fecha_nacimiento": str(n_fnac),
                            "sexo": n_sexo,
                            "tutor": n_tutor,
                            "parentesco": n_par,
                            "telefono": n_tel,
                            "domicilio": n_dom,
                            "datos_hc": {},
                        }
                        res = supabase.table("pacientes").insert(nuevo).execute()
                        if res.data:
                            st.session_state.paciente_activo = res.data[0]
                            st.success("Paciente registrado y seleccionado.")
                            st.rerun()
                        st.error("Supabase no devolvió el registro creado.")
                    except Exception:
                        st.error("No fue posible guardar el paciente. Revisa la conexión y los permisos.")


# =========================================================
# 2. HISTORIA CLÍNICA
# =========================================================
elif seccion == "Historia clínica":
    encabezado("Historia clínica", "Documenta los antecedentes, la valoración inicial y el plan terapéutico.")
    if not p_act:
        st.warning("Selecciona o registra un paciente desde el panel de pacientes.")
    else:
        hc = p_act.get("datos_hc") or {}
        with st.container(border=True):
            panel_inicio("Antecedentes")
            perinatales = st.text_area("Antecedentes perinatales", value=hc.get("perinatales", ""), height=95, placeholder="Gesta, parto, edad gestacional, APGAR, Silverman, adaptación neonatal…")
            ahf = st.text_area("Antecedentes heredofamiliares", value=hc.get("ahf", ""), height=85)
        with st.container(border=True):
            panel_inicio("Valoración clínica")
            motivo = st.text_area("Motivo de consulta / Padecimiento actual", value=hc.get("motivo", ""), height=105)
            exploracion = st.text_area("Exploración física", value=hc.get("exploracion", ""), height=115)
            auxiliares = st.text_area("Auxiliares de diagnóstico (laboratorio / gabinete)", value=hc.get("auxiliares", ""), height=85)
        with st.container(border=True):
            panel_inicio("Impresión y conducta")
            dx = st.text_area("Impresión diagnóstica", value=hc.get("dx", ""), height=85)
            plan = st.text_area("Plan terapéutico inicial", value=hc.get("plan", ""), height=105)
            if st.button("Guardar historia clínica", type="primary", use_container_width=True):
                nuevo_hc = {
                    "perinatales": perinatales, "ahf": ahf, "motivo": motivo,
                    "exploracion": exploracion, "auxiliares": auxiliares,
                    "dx": dx, "plan": plan,
                }
                try:
                    (
                        supabase.table("pacientes")
                        .update({"datos_hc": nuevo_hc})
                        .eq("id", p_act["id"])
                        .eq("user_id", user_id)
                        .execute()
                    )
                    st.session_state.paciente_activo["datos_hc"] = nuevo_hc
                    st.success("Historia clínica actualizada.")
                except Exception:
                    st.error("No fue posible actualizar la historia clínica.")


# =========================================================
# 3. NOTAS DE EVOLUCIÓN
# =========================================================
elif seccion == "Notas de evolución":
    encabezado("Notas de evolución", "Registra la evolución clínica en formato SOAP y consulta el seguimiento.")
    if not p_act:
        st.warning("Selecciona un paciente desde el panel de pacientes.")
    else:
        with st.container(border=True):
            panel_inicio("Nueva nota · SOAP")
            with st.form("form_nota_evolucion", clear_on_submit=True):
                c1, c2, c3 = st.columns(3)
                ev_fecha = c1.date_input("Fecha", value=date.today())
                ev_peso = c2.number_input("Peso (kg)", min_value=0.0, step=0.1, value=0.0)
                ev_talla = c3.number_input("Talla (cm)", min_value=0.0, step=0.5, value=0.0)
                c4, c5, c6, c7 = st.columns(4)
                ev_temp = c4.text_input("Temperatura (°C)")
                ev_fc = c5.text_input("FC (lpm)")
                ev_fr = c6.text_input("FR (rpm)")
                ev_sat = c7.text_input("SatO₂ (%)")
                st.markdown("**S · Subjetivo**")
                ev_s = st.text_area("Subjetivo", height=75, label_visibility="collapsed")
                st.markdown("**O · Objetivo / Exploración**")
                ev_o = st.text_area("Objetivo", height=75, label_visibility="collapsed")
                st.markdown("**A · Análisis / Diagnóstico**")
                ev_a = st.text_area("Análisis", height=75, label_visibility="collapsed")
                st.markdown("**P · Plan**")
                ev_p = st.text_area("Plan", height=85, label_visibility="collapsed")
                guardar_nota = st.form_submit_button("Guardar nota en expediente", type="primary", use_container_width=True)
            if guardar_nota:
                try:
                    supabase.table("notas_evolucion").insert({
                        "user_id": user_id,
                        "paciente_id": p_act["id"],
                        "fecha": str(ev_fecha),
                        "peso": ev_peso if ev_peso > 0 else None,
                        "talla": ev_talla if ev_talla > 0 else None,
                        "temp": ev_temp, "fc": ev_fc, "fr": ev_fr, "sat": ev_sat,
                        "subjetivo": ev_s, "objetivo": ev_o, "analisis": ev_a, "plan": ev_p,
                    }).execute()
                    st.success("Nota agregada al expediente.")
                    st.rerun()
                except Exception:
                    st.error("No fue posible guardar la nota de evolución.")

        st.write("")
        with st.container(border=True):
            panel_inicio("Historial de seguimiento")
            try:
                notas = consultar_registros("notas_evolucion", p_act["id"], user_id, "fecha")
            except Exception:
                notas = []
                st.error("No fue posible consultar las notas.")
            if not notas:
                st.markdown('<div class="empty-state">Este expediente todavía no tiene notas de evolución.</div>', unsafe_allow_html=True)
            for n in notas:
                resumen = (n.get("analisis") or "Sin análisis capturado").strip()
                titulo = f"{n.get('fecha') or 'Sin fecha'}  ·  {resumen[:65]}"
                with st.expander(titulo):
                    vals = [
                        ("Peso", f"{n.get('peso') or '-'} kg"),
                        ("Talla", f"{n.get('talla') or '-'} cm"),
                        ("Temp.", n.get("temp") or "-"),
                        ("FC", n.get("fc") or "-"),
                        ("FR", n.get("fr") or "-"),
                        ("SatO₂", n.get("sat") or "-"),
                    ]
                    cols = st.columns(3)
                    for i, (label, value) in enumerate(vals):
                        with cols[i % 3]:
                            st.markdown(
                                f'<div class="metric-tile"><div class="metric-label">{esc(label)}</div><div class="metric-value">{esc(value)}</div></div>',
                                unsafe_allow_html=True,
                            )
                    st.write("**S · Subjetivo**")
                    st.write(n.get("subjetivo") or "—")
                    st.write("**O · Objetivo**")
                    st.write(n.get("objetivo") or "—")
                    st.write("**A · Análisis**")
                    st.write(n.get("analisis") or "—")
                    st.write("**P · Plan**")
                    st.write(n.get("plan") or "—")


# =========================================================
# 4. VACUNAS
# =========================================================
elif seccion == "Vacunas":
    encabezado("Registro de vacunas", "Documenta biológicos, dosis, aplicación y próxima fecha de seguimiento.")
    if not p_act:
        st.warning("Selecciona un paciente desde el panel de pacientes.")
    else:
        with st.container(border=True):
            panel_inicio("Registrar biológico")
            with st.form("form_vacunas", clear_on_submit=True):
                v_bio = st.selectbox(
                    "Biológico",
                    ["BCG", "Hepatitis B", "Hexavalente", "Rotavirus", "Neumococo",
                     "Influenza", "SRP", "DPT", "Varicela", "Hepatitis A", "Otra"],
                )
                c1, c2 = st.columns(2)
                v_dosis = c1.text_input("Dosis", placeholder="Ej. 1a, 2a, refuerzo")
                v_ap = c2.checkbox("¿Aplicada?", value=True)
                c3, c4 = st.columns(2)
                v_fap = c3.date_input("Fecha de aplicación", value=date.today())
                v_prox = c4.date_input("Próxima dosis", value=date.today())
                v_notas = st.text_input("Notas / Lote")
                guardar_vacuna = st.form_submit_button("Guardar vacuna", type="primary", use_container_width=True)
            if guardar_vacuna:
                try:
                    supabase.table("vacunas").insert({
                        "user_id": user_id,
                        "paciente_id": p_act["id"],
                        "biologico": v_bio,
                        "dosis": v_dosis,
                        "aplicada": v_ap,
                        "fecha_aplicacion": str(v_fap) if v_ap else None,
                        "proxima_dosis": str(v_prox),
                        "notas": v_notas,
                    }).execute()
                    st.success("Vacuna registrada.")
                    st.rerun()
                except Exception:
                    st.error("No fue posible guardar el registro de vacuna.")

        with st.container(border=True):
            panel_inicio("Historial de vacunación")
            try:
                vacunas = consultar_registros("vacunas", p_act["id"], user_id, "created_at")
            except Exception:
                vacunas = []
                st.error("No fue posible consultar el historial de vacunas.")
            if not vacunas:
                st.markdown('<div class="empty-state">No hay registros de vacunación en este expediente.</div>', unsafe_allow_html=True)
            for v in vacunas:
                estado = "Aplicada" if v.get("aplicada") else "Pendiente"
                icono = "✓" if v.get("aplicada") else "◷"
                st.markdown(
                    f"""
                    <div class="panel" style="margin:.5rem 0;padding:.85rem 1rem">
                      <div style="display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap">
                        <div><strong>{esc(v.get('biologico') or 'Biológico')}</strong>
                        <div class="helper">{esc(v.get('dosis') or 'Dosis no especificada')}</div></div>
                        <span class="status-pill">{icono} {esc(estado)}</span>
                      </div>
                      <div class="helper" style="margin-top:.6rem">
                        Aplicación: {esc(v.get('fecha_aplicacion') or 'Sin fecha')}
                        &nbsp; · &nbsp; Próxima: {esc(v.get('proxima_dosis') or 'No especificada')}
                      </div>
                      <div class="helper">{esc(v.get('notas') or '')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# =========================================================
# 5. EXPORTAR EXPEDIENTE
# =========================================================
elif seccion == "Exportar expediente":
    encabezado("Exportar expediente", "Genera un documento PDF con la información registrada del paciente.")
    if not p_act:
        st.warning("Selecciona un paciente desde el panel de pacientes.")
    else:
        try:
            notas = consultar_registros("notas_evolucion", p_act["id"], user_id, "fecha")
            vacunas = consultar_registros("vacunas", p_act["id"], user_id, "created_at")
            fnac = fecha_desde_registro(p_act.get("fecha_nacimiento"))
            hc = p_act.get("datos_hc") or {}
            st.markdown(
                f"""
                <div class="panel">
                  <div class="eyebrow">Vista previa del documento</div>
                  <div class="patient-hero-name">{esc(p_act.get('nombre') or '')}</div>
                  <div class="patient-meta">{esc(calcular_edad(fnac))} · {esc(p_act.get('sexo') or '-')}</div>
                  <hr style="border-color:#263b55">
                  <div style="display:flex;gap:2rem;flex-wrap:wrap">
                    <div><div class="metric-value">{sum(bool(v) for v in hc.values())}</div><div class="metric-label">CAMPOS DE HC CON CONTENIDO</div></div>
                    <div><div class="metric-value">{len(notas)}</div><div class="metric-label">NOTAS DE EVOLUCIÓN</div></div>
                    <div><div class="metric-value">{len(vacunas)}</div><div class="metric-label">REGISTROS DE VACUNAS</div></div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            pdf_bytes = generar_pdf_expediente(p_act, notas, vacunas)
            nombre_archivo = re.sub(r"[^A-Za-z0-9_-]+", "_", p_act.get("nombre") or "paciente").strip("_")
            st.download_button(
                label="Descargar expediente en PDF",
                data=pdf_bytes,
                file_name=f"ECE_Pediatrico_{nombre_archivo}_{date.today()}.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            )
        except Exception:
            st.error("No fue posible preparar el PDF. Revisa los datos del expediente y la configuración de FPDF.")
