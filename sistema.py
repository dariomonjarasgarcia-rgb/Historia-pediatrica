import streamlit as st
from supabase import create_client, Client
from fpdf import FPDF
from datetime import date

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="ECE Pediátrico | Expediente Electrónico",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CAPA VISUAL REDISEÑADA (SIN CAMBIAR LA LÓGICA NI LOS FLUJOS) ---
st.markdown("""
    <style>
    :root {
        --app-bg: #08111f;
        --surface: #111e31;
        --surface-raised: #16263d;
        --surface-soft: #0d192a;
        --line: #2a405a;
        --text-main: #edf4fa;
        --text-muted: #9aadc1;
        --accent: #59d5c5;
        --accent-deep: #2da9a4;
        --blue: #83baf5;
    }

    /* Fondo y ancho: se conserva el layout original */
    .stApp {
        background:
            radial-gradient(ellipse at 12% 0%, rgba(54, 135, 143, .13), transparent 35%),
            var(--app-bg);
        color: var(--text-main);
    }
    .block-container {
        padding-top: 1.15rem;
        padding-bottom: 2.5rem;
        max-width: 1180px;
    }

    /* Elementos superiores de Streamlit */
    header[data-testid="stHeader"] {
        background: rgba(8, 17, 31, .88);
        height: 2.2rem;
    }
    div[data-testid="stToolbar"] { visibility: hidden; }

    /* Marca */
    .brand-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        padding: .8rem .25rem 1rem;
        border-bottom: 1px solid var(--line);
        margin-bottom: 1.2rem;
    }
    .brand-title {
        font-size: 1.48rem;
        font-weight: 850;
        color: #f7fbff;
        letter-spacing: -.045em;
        margin: 0;
    }
    .brand-title span { color: var(--accent); }
    .brand-subtitle {
        font-size: .78rem;
        color: var(--text-muted);
        font-weight: 600;
        letter-spacing: .02em;
    }

    /* Tarjetas existentes */
    .card {
        background: linear-gradient(145deg, rgba(22, 38, 61, .98), rgba(16, 30, 49, .98));
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 1.15rem 1.25rem;
        margin-bottom: 1rem;
        box-shadow: 0 12px 30px rgba(0, 0, 0, .16);
    }
    .card-title {
        color: #f5f9fd;
        font-weight: 800;
        font-size: 1rem;
        margin-bottom: .8rem;
        padding-bottom: .65rem;
        border-bottom: 1px solid rgba(154, 173, 193, .16);
        letter-spacing: -.015em;
    }

    /* Banner de paciente: conserva las mismas clases y contenido */
    .patient-banner {
        background: linear-gradient(115deg, #12343d 0%, #142a40 58%, #17243a 100%);
        border: 1px solid #2b505c;
        border-left: 4px solid var(--accent);
        border-radius: 16px;
        padding: .95rem 1.15rem;
        margin: .8rem 0 1.15rem;
        box-shadow: 0 10px 24px rgba(0, 0, 0, .13);
    }
    .patient-name {
        font-size: 1.18rem;
        font-weight: 800;
        color: #f7fbff;
        margin-bottom: .45rem;
        letter-spacing: -.025em;
    }
    .badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: .45rem;
    }
    .badge {
        display: inline-block;
        padding: .24rem .7rem;
        border-radius: 999px;
        font-size: .74rem;
        font-weight: 700;
    }
    .badge-mint {
        background: rgba(89, 213, 197, .12);
        color: #75e4d6;
        border: 1px solid rgba(89, 213, 197, .34);
    }
    .badge-blue {
        background: rgba(131, 186, 245, .12);
        color: #a7d0ff;
        border: 1px solid rgba(131, 186, 245, .3);
    }
    .badge-slate {
        background: rgba(154, 173, 193, .11);
        color: #c6d3df;
        border: 1px solid rgba(154, 173, 193, .22);
    }

    /* Signos vitales: conserva la cuadrícula y sus clases */
    .vital-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: .65rem;
        margin: .7rem 0 .9rem;
    }
    .vital-card {
        background: #0c1929;
        border: 1px solid var(--line);
        border-radius: 12px;
        padding: .7rem .45rem;
        text-align: center;
    }
    .vital-val {
        font-size: 1.05rem;
        font-weight: 800;
        color: var(--accent);
    }
    .vital-lbl {
        font-size: .7rem;
        color: var(--text-muted);
        margin-top: .18rem;
        font-weight: 600;
    }

    /* Tipografía y etiquetas */
    label, .stMarkdown p, .stCaption {
        color: var(--text-main) !important;
    }
    .stCaption, [data-testid="stCaptionContainer"] {
        color: var(--text-muted) !important;
    }

    /* Campos: se mantienen los mismos widgets y sus valores */
    div[data-baseweb="input"],
    div[data-baseweb="base-input"],
    div[data-baseweb="textarea"],
    div[data-baseweb="select"] > div {
        background-color: var(--surface-soft) !important;
        border: 1px solid #304761 !important;
        color: var(--text-main) !important;
        border-radius: 10px !important;
        box-shadow: none !important;
    }
    input, textarea,
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] div {
        color: #f3f7fb !important;
        background-color: transparent !important;
    }
    input::placeholder, textarea::placeholder {
        color: #71869d !important;
    }
    div[data-baseweb="select"] svg,
    div[data-testid="stDateInput"] svg {
        fill: #a8bacb !important;
        color: #a8bacb !important;
    }
    ul[data-baseweb="menu"] {
        background-color: var(--surface-raised) !important;
        border: 1px solid var(--line) !important;
    }
    ul[data-baseweb="menu"] li { color: #f3f7fb !important; }
    ul[data-baseweb="menu"] li:hover { background-color: #223852 !important; }

    /* Expanders existentes */
    div[data-testid="stExpander"] {
        background: linear-gradient(145deg, #14243a, #101d30) !important;
        border: 1px solid var(--line) !important;
        border-radius: 13px !important;
        overflow: hidden;
    }
    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary:hover,
    div[data-testid="stExpander"] summary:focus {
        background-color: transparent !important;
        color: #f5f9fd !important;
    }
    div[data-testid="stExpander"] summary p,
    div[data-testid="stExpander"] summary span,
    div[data-testid="stExpander"] summary svg {
        color: #f5f9fd !important;
        fill: #f5f9fd !important;
    }

    /* Botones: mismas etiquetas, callbacks y acciones */
    div.stButton > button,
    div.stDownloadButton > button {
        border-radius: 10px;
        font-weight: 750;
        font-size: .9rem;
        min-height: 2.55rem;
        background: #1a2c44;
        color: #f5f9fd;
        border: 1px solid #35516d;
        transition: all .16s ease;
        box-shadow: 0 3px 10px rgba(0, 0, 0, .10);
    }
    div.stButton > button:hover,
    div.stDownloadButton > button:hover {
        border-color: var(--accent);
        color: var(--accent);
        transform: translateY(-1px);
    }
    div.stButton > button[kind="primary"],
    div.stDownloadButton > button[kind="primary"] {
        background: linear-gradient(135deg, #69dfcf 0%, #39aaa8 100%);
        color: #062327 !important;
        border: none;
        box-shadow: 0 6px 18px rgba(57, 170, 168, .18);
    }
    div.stButton > button[kind="primary"] p,
    div.stDownloadButton > button[kind="primary"] p {
        color: #062327 !important;
        font-weight: 800;
    }
    div.stButton > button[kind="primary"]:hover {
        filter: brightness(1.06);
        color: #062327 !important;
    }

    /* Radio, selectbox y separadores */
    div[role="radiogroup"] label { color: var(--text-main) !important; }
    hr { border-color: var(--line) !important; }

    /* Adaptación móvil sin cambiar el orden de los módulos */
    @media (max-width: 640px) {
        .block-container {
            padding-left: .85rem;
            padding-right: .85rem;
        }
        .vital-grid { grid-template-columns: repeat(2, 1fr); }
        .brand-title { font-size: 1.28rem; }
        .patient-banner { padding: .8rem .9rem; }
    }
    </style>
""", unsafe_allow_html=True)

# --- CONEXIÓN A SUPABASE ---
@st.cache_resource
def get_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

try:
    supabase = get_supabase()
except Exception:
    st.error("⚠️ Faltan configurar `SUPABASE_URL` y `SUPABASE_KEY` en los Secrets de Streamlit Cloud.")
    st.stop()

# --- UTILIDADES ---
def calcular_edad(f_nac: date) -> str:
    if not f_nac:
        return "-"
    hoy = date.today()
    anios = hoy.year - f_nac.year - ((hoy.month, hoy.day) < (f_nac.month, f_nac.day))
    meses = (hoy.year - f_nac.year) * 12 + hoy.month - f_nac.month - (hoy.day < f_nac.day)
    if anios >= 2:
        return f"{anios} a, {meses % 12} m"
    elif meses >= 1:
        return f"{meses} meses"
    return f"{(hoy - f_nac).days} días"

def limpiar_pdf(texto: str) -> str:
    if not texto or str(texto).strip() == "":
        return "-"
    s = str(texto)
    for k, v in {"°": " ", "–": "-", "—": "-", "“": '"', "”": '"', "‘": "'", "’": "'", "•": "-", "²": "2"}.items():
        s = s.replace(k, v)
    return s.encode("latin-1", "replace").decode("latin-1")

def generar_pdf_expediente(p: dict, notas: list, vacunas: list) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Encabezado
    pdf.set_fill_color(11, 57, 84)
    pdf.rect(0, 0, 210, 20, "F")
    pdf.set_y(5)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 13)
    pdf.cell(0, 6, limpiar_pdf("ECE PEDIÁTRICO  |  EXPEDIENTE ELECTRÓNICO"), ln=True, align="C")
    pdf.set_font("Arial", "", 8)
    pdf.cell(0, 4.5, limpiar_pdf(f"Fecha de impresión: {date.today().strftime('%d/%m/%Y')}"), ln=True, align="C")
    pdf.set_text_color(20, 20, 20)
    pdf.ln(7)

    def bloque(titulo):
        pdf.ln(2)
        pdf.set_fill_color(232, 240, 250)
        pdf.set_font("Arial", "B", 10)
        pdf.cell(0, 7, limpiar_pdf(titulo), ln=True, fill=True)
        pdf.set_font("Arial", "", 9)

    def linea(k, v):
        pdf.set_font("Arial", "B", 9)
        pdf.write(5, limpiar_pdf(f"{k}: "))
        pdf.set_font("Arial", "", 9)
        pdf.multi_cell(0, 5, limpiar_pdf(v))

    # 1. Identificación
    bloque("1. IDENTIFICACIÓN")
    f_nac_obj = date.fromisoformat(p["fecha_nacimiento"]) if p.get("fecha_nacimiento") else None
    linea("Paciente", f"{p.get('nombre', '')} ({p.get('sexo', '-')})")
    linea("Fecha de nac. / Edad", f"{p.get('fecha_nacimiento', '-')} | {calcular_edad(f_nac_obj)}")
    linea("Tutor / Parentesco / Tel", f"{p.get('tutor', '-')} ({p.get('parentesco', '-')}) | {p.get('telefono', '-')}")
    linea("Domicilio", p.get("domicilio", "-"))

    # 2. Historia Clínica
    hc = p.get("datos_hc") or {}
    bloque("2. HISTORIA CLÍNICA INICIAL")
    for k, label in [
        ("perinatales", "Antecedentes perinatales"),
        ("ahf", "Antecedentes heredofamiliares"),
        ("motivo", "Motivo / Padecimiento actual"),
        ("exploracion", "Exploración física"),
        ("auxiliares", "Auxiliares"),
        ("dx", "Impresión diagnóstica"),
        ("plan", "Plan inicial"),
    ]:
        if hc.get(k):
            linea(label, hc.get(k))

    # 3. Notas de Evolución
    if notas:
        bloque("3. NOTAS DE EVOLUCIÓN / SEGUIMIENTO")
        for n in notas:
            pdf.set_font("Arial", "B", 9)
            pdf.cell(0, 6, limpiar_pdf(f"Fecha: {n.get('fecha')} | Peso: {n.get('peso') or '-'} kg | Talla: {n.get('talla') or '-'} cm | Temp: {n.get('temp') or '-'} | FC: {n.get('fc') or '-'}"), ln=True)
            pdf.set_font("Arial", "", 9)
            linea("S", n.get("subjetivo"))
            linea("O", n.get("objetivo"))
            linea("A", n.get("analisis"))
            linea("P", n.get("plan"))
            pdf.ln(1)

    # 4. Vacunas
    if vacunas:
        bloque("4. ESQUEMA DE VACUNACIÓN")
        for v in vacunas:
            estado = "Aplicada" if v.get("aplicada") else "Pendiente"
            linea(f"{v.get('biologico')} ({v.get('dosis') or '-'})", f"{estado} | Fecha: {v.get('fecha_aplicacion') or '-'} | Próxima: {v.get('proxima_dosis') or '-'}")

    return pdf.output(dest="S").encode("latin-1", "replace")


# --- SESIÓN DE USUARIO ---
if "user" not in st.session_state:
    st.session_state.user = None
if "paciente_activo" not in st.session_state:
    st.session_state.paciente_activo = None

# --- PANTALLA DE LOGIN / REGISTRO ---
if not st.session_state.user:
    st.markdown("""
        <div class="brand-bar">
            <div class="brand-title">ECE <span>Pediátrico</span></div>
            <div class="brand-subtitle">Expediente Electrónico</div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="card"><div class="card-title">Acceso Médico</div>', unsafe_allow_html=True)
    modo = st.radio("Acceso", ["Iniciar sesión", "Crear cuenta nueva"], horizontal=True, label_visibility="collapsed")
    email = st.text_input("Correo electrónico")
    password = st.text_input("Contraseña", type="password")

    if modo == "Iniciar sesión":
        if st.button("Entrar", type="primary", use_container_width=True):
            try:
                res = supabase.auth.sign_in_with_password({"email": email, "password": password})
                st.session_state.user = res.user
                st.rerun()
            except Exception as e:
                st.error(f"No se pudo iniciar sesión: {e}")
    else:
        if st.button("Registrarme", type="primary", use_container_width=True):
            try:
                res = supabase.auth.sign_up({"email": email, "password": password})
                st.success("✅ Cuenta creada. Si Supabase pide confirmar correo, revísalo y luego inicia sesión.")
            except Exception as e:
                st.error(f"Error al registrarse: {e}")
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()


# --- USUARIO AUTENTICADO ---
user_id = st.session_state.user.id

st.markdown("""
    <div class="brand-bar">
        <div class="brand-title">ECE <span>Pediátrico</span></div>
        <div class="brand-subtitle">Expediente Electrónico</div>
    </div>
""", unsafe_allow_html=True)

# Menú compacto
col_nav1, col_nav2 = st.columns([3, 1])
seccion = col_nav1.selectbox(
    "Sección",
    ["👥 Mis Pacientes", "📋 Historia Clínica", "📝 Notas de Evolución", "💉 Vacunas", "📄 Exportar PDF"],
    label_visibility="collapsed"
)
if col_nav2.button("Salir", use_container_width=True):
    supabase.auth.sign_out()
    st.session_state.user = None
    st.session_state.paciente_activo = None
    st.rerun()

# Cargar pacientes del médico
resp_pac = supabase.table("pacientes").select("*").eq("user_id", user_id).order("updated_at", desc=True).execute()
pacientes = resp_pac.data or []

# Franja con badges del paciente activo
p_act = st.session_state.paciente_activo
if p_act:
    f_nac_p = date.fromisoformat(p_act["fecha_nacimiento"]) if p_act.get("fecha_nacimiento") else None
    st.markdown(f"""
        <div class="patient-banner">
            <div class="patient-name">{p_act['nombre']}</div>
            <div class="badge-row">
                <span class="badge badge-mint">● Activo</span>
                <span class="badge badge-blue">{calcular_edad(f_nac_p)}</span>
                <span class="badge badge-slate">{p_act.get('sexo') or '-'}</span>
                <span class="badge badge-slate">Tel: {p_act.get('telefono') or '-'}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)


# ==========================================
# 1. MIS PACIENTES
# ==========================================
if seccion == "👥 Mis Pacientes":
    st.markdown('<div class="card"><div class="card-title">Buscar o seleccionar paciente</div>', unsafe_allow_html=True)
    busqueda = st.text_input("Buscar por nombre o teléfono", placeholder="Ej. Mateo, 844...")
    filtrados = [
        p for p in pacientes
        if busqueda.lower() in (p.get("nombre") or "").lower()
        or busqueda.lower() in (p.get("telefono") or "").lower()
    ]

    if not filtrados:
        st.caption("Aún no tienes pacientes guardados con ese criterio.")
    else:
        for p in filtrados:
            c1, c2 = st.columns([3, 1.2])
            f_nac_i = date.fromisoformat(p["fecha_nacimiento"]) if p.get("fecha_nacimiento") else None
            c1.write(f"**{p['nombre']}** — {calcular_edad(f_nac_i)} • Tel: {p.get('telefono') or '-'}")
            if c2.button("Abrir", key=f"open_{p['id']}", use_container_width=True):
                st.session_state.paciente_activo = p
                st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    with st.expander("➕ Registrar nuevo paciente"):
        n_nombre = st.text_input("Nombre completo *")
        c1, c2 = st.columns(2)
        n_fnac = c1.date_input("Fecha de nacimiento", value=date(2022, 1, 1), max_value=date.today())
        n_sexo = c2.selectbox("Sexo", ["Masculino", "Femenino"])
        n_tutor = st.text_input("Nombre del tutor")
        c3, c4 = st.columns(2)
        n_par = c3.text_input("Parentesco")
        n_tel = c4.text_input("Teléfono")
        n_dom = st.text_area("Domicilio", height=68)

        if st.button("Guardar paciente", type="primary", use_container_width=True):
            if not n_nombre.strip():
                st.error("El nombre es obligatorio.")
            else:
                nuevo = {
                    "user_id": user_id,
                    "nombre": n_nombre.strip(),
                    "fecha_nacimiento": str(n_fnac),
                    "sexo": n_sexo,
                    "tutor": n_tutor,
                    "parentesco": n_par,
                    "telefono": n_tel,
                    "domicilio": n_dom,
                    "datos_hc": {}
                }
                res = supabase.table("pacientes").insert(nuevo).execute()
                if res.data:
                    st.session_state.paciente_activo = res.data[0]
                    st.success("✅ Paciente creado y seleccionado.")
                    st.rerun()


# ==========================================
# 2. HISTORIA CLÍNICA
# ==========================================
elif seccion == "📋 Historia Clínica":
    if not p_act:
        st.warning("Primero selecciona o crea un paciente en **👥 Mis Pacientes**.")
    else:
        hc = p_act.get("datos_hc") or {}
        st.markdown('<div class="card"><div class="card-title">Historia Clínica Inicial</div>', unsafe_allow_html=True)
        perinatales = st.text_area("Antecedentes perinatales (G/P/A, parto, APGAR, Silverman, RN)", value=hc.get("perinatales", ""), height=90)
        ahf = st.text_area("Antecedentes heredofamiliares", value=hc.get("ahf", ""), height=80)
        motivo = st.text_area("Motivo de consulta / Padecimiento actual", value=hc.get("motivo", ""), height=90)
        exploracion = st.text_area("Exploración física", value=hc.get("exploracion", ""), height=100)
        auxiliares = st.text_area("Auxiliares de diagnóstico (Lab / Gabinete)", value=hc.get("auxiliares", ""), height=80)
        dx = st.text_area("Impresión diagnóstica", value=hc.get("dx", ""), height=80)
        plan = st.text_area("Plan terapéutico inicial", value=hc.get("plan", ""), height=100)

        if st.button("💾 Guardar Historia Clínica", type="primary", use_container_width=True):
            nuevo_hc = {
                "perinatales": perinatales, "ahf": ahf, "motivo": motivo,
                "exploracion": exploracion, "auxiliares": auxiliares,
                "dx": dx, "plan": plan
            }
            supabase.table("pacientes").update({"datos_hc": nuevo_hc}).eq("id", p_act["id"]).execute()
            st.session_state.paciente_activo["datos_hc"] = nuevo_hc
            st.success("✅ Historia clínica actualizada.")
        st.markdown('</div>', unsafe_allow_html=True)


# ==========================================
# 3. NOTAS DE EVOLUCIÓN / SEGUIMIENTO
# ==========================================
elif seccion == "📝 Notas de Evolución":
    if not p_act:
        st.warning("Primero selecciona un paciente en **👥 Mis Pacientes**.")
    else:
        with st.expander("➕ Agregar nueva nota de evolución", expanded=True):
            c1, c2, c3 = st.columns(3)
            ev_fecha = c1.date_input("Fecha", value=date.today())
            ev_peso = c2.number_input("Peso (kg)", min_value=0.0, step=0.1, value=0.0)
            ev_talla = c3.number_input("Talla (cm)", min_value=0.0, step=0.5, value=0.0)

            c4, c5, c6, c7 = st.columns(4)
            ev_temp = c4.text_input("Temp (°C)")
            ev_fc = c5.text_input("FC")
            ev_fr = c6.text_input("FR")
            ev_sat = c7.text_input("SatO2 %")

            ev_s = st.text_area("S — Subjetivo", height=75)
            ev_o = st.text_area("O — Objetivo / Exploración", height=75)
            ev_a = st.text_area("A — Análisis / Diagnóstico", height=75)
            ev_p = st.text_area("P — Plan", height=85)

            if st.button("Guardar nota de evolución", type="primary", use_container_width=True):
                supabase.table("notas_evolucion").insert({
                    "user_id": user_id,
                    "paciente_id": p_act["id"],
                    "fecha": str(ev_fecha),
                    "peso": ev_peso if ev_peso > 0 else None,
                    "talla": ev_talla if ev_talla > 0 else None,
                    "temp": ev_temp, "fc": ev_fc, "fr": ev_fr, "sat": ev_sat,
                    "subjetivo": ev_s, "objetivo": ev_o, "analisis": ev_a, "plan": ev_p
                }).execute()
                st.success("✅ Nota agregada al expediente.")
                st.rerun()

        st.markdown("### Historial de seguimiento")
        notas = supabase.table("notas_evolucion").select("*").eq("paciente_id", p_act["id"]).order("fecha", desc=True).execute().data or []
        if not notas:
            st.caption("Sin notas de evolución registradas aún.")
        for n in notas:
            with st.expander(f"📅 {n['fecha']}  •  Peso: {n.get('peso') or '-'} kg  •  {(n.get('analisis') or '')[:40]}"):
                st.markdown(f"""
                    <div class="vital-grid">
                        <div class="vital-card"><div class="vital-val">{n.get('temp') or '-'}</div><div class="vital-lbl">Temp °C</div></div>
                        <div class="vital-card"><div class="vital-val">{n.get('fc') or '-'}</div><div class="vital-lbl">FC lpm</div></div>
                        <div class="vital-card"><div class="vital-val">{n.get('fr') or '-'}</div><div class="vital-lbl">FR rpm</div></div>
                        <div class="vital-card"><div class="vital-val">{n.get('sat') or '-'}%</div><div class="vital-lbl">SatO₂</div></div>
                    </div>
                """, unsafe_allow_html=True)
                st.write(f"**S:** {n.get('subjetivo') or '-'}")
                st.write(f"**O:** {n.get('objetivo') or '-'}")
                st.write(f"**A:** {n.get('analisis') or '-'}")
                st.write(f"**P:** {n.get('plan') or '-'}")


# ==========================================
# 4. VACUNAS
# ==========================================
elif seccion == "💉 Vacunas":
    if not p_act:
        st.warning("Primero selecciona un paciente en **👥 Mis Pacientes**.")
    else:
        with st.expander("➕ Registrar vacuna o dosis", expanded=True):
            v_bio = st.selectbox("Biológico", [
                "BCG", "Hepatitis B", "Hexavalente", "Rotavirus",
                "Neumococo", "Influenza", "SRP", "DPT", "Varicela", "Hepatitis A", "Otra"
            ])
            c1, c2 = st.columns(2)
            v_dosis = c1.text_input("Dosis (ej. 1a, 2a, Refuerzo)")
            v_ap = c2.checkbox("¿Aplicada?", value=True)
            c3, c4 = st.columns(2)
            v_fap = c3.date_input("Fecha de aplicación", value=date.today())
            v_prox = c4.date_input("Próxima dosis (opcional)", value=date.today())
            v_notas = st.text_input("Notas / Lote")

            if st.button("Guardar vacuna", type="primary", use_container_width=True):
                supabase.table("vacunas").insert({
                    "user_id": user_id,
                    "paciente_id": p_act["id"],
                    "biologico": v_bio,
                    "dosis": v_dosis,
                    "aplicada": v_ap,
                    "fecha_aplicacion": str(v_fap) if v_ap else None,
                    "proxima_dosis": str(v_prox),
                    "notas": v_notas
                }).execute()
                st.success("✅ Vacuna registrada.")
                st.rerun()

        vacunas = supabase.table("vacunas").select("*").eq("paciente_id", p_act["id"]).order("created_at", desc=True).execute().data or []
        if not vacunas:
            st.caption("Sin registros de vacunas aún.")
        for v in vacunas:
            icono = "✅" if v.get("aplicada") else "⏳"
            st.write(f"{icono} **{v['biologico']}** ({v.get('dosis') or '-'}) — Aplicada: {v.get('fecha_aplicacion') or 'Pendiente'} • Próxima: {v.get('proxima_dosis') or '-'}")


# ==========================================
# 5. EXPORTAR PDF
# ==========================================
elif seccion == "📄 Exportar PDF":
    if not p_act:
        st.warning("Primero selecciona un paciente en **👥 Mis Pacientes**.")
    else:
        notas = supabase.table("notas_evolucion").select("*").eq("paciente_id", p_act["id"]).order("fecha", desc=True).execute().data or []
        vacunas = supabase.table("vacunas").select("*").eq("paciente_id", p_act["id"]).order("created_at", desc=True).execute().data or []

        pdf_bytes = generar_pdf_expediente(p_act, notas, vacunas)
        st.download_button(
            label=f"📥 Descargar Expediente PDF — {p_act['nombre']}",
            data=pdf_bytes,
            file_name=f"ECE_Pediatrico_{p_act['nombre'].replace(' ', '_')}_{date.today()}.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )
