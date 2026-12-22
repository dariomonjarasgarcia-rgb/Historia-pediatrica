import streamlit as st
from supabase import create_client, Client
from fpdf import FPDF
from datetime import date, datetime, timedelta, timezone

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="ECE Pediátrico | Expediente Electrónico",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- ESTILO OSCURO CON ACENTOS TURQUESA / MENTA ---
st.markdown("""
    <style>
    .stApp { background-color: #0b1220; color: #e2e8f0; }
    .block-container { padding-top: 1rem; padding-bottom: 2.5rem; max-width: 980px; }
    header[data-testid="stHeader"] { background: transparent; height: 2.2rem; }
    div[data-testid="stToolbar"] { visibility: hidden; }

    .brand-bar {
        display: flex; align-items: center; justify-content: space-between;
        padding: 0.7rem 0.25rem 0.9rem 0.25rem;
        border-bottom: 1px solid #1e2d45; margin-bottom: 1.1rem;
    }
    .brand-title { font-size: 1.4rem; font-weight: 800; color: #f8fafc; letter-spacing: -0.02em; margin: 0; }
    .brand-title span { color: #4fd1c5; }
    .brand-subtitle { font-size: 0.78rem; color: #94a3b8; font-weight: 500; }

    .card {
        background: #131e33; border: 1px solid #24344d; border-radius: 14px;
        padding: 1.05rem 1.2rem; margin-bottom: 0.9rem;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
    }
    .card-title {
        color: #f8fafc; font-weight: 700; font-size: 0.98rem;
        margin-bottom: 0.65rem; padding-bottom: 0.45rem; border-bottom: 1px solid #1e2d45;
    }

    .trial-bar {
        background: rgba(79, 209, 197, 0.12); border: 1px solid rgba(79, 209, 197, 0.35);
        border-radius: 10px; padding: 0.55rem 0.9rem; margin-bottom: 0.9rem;
        font-size: 0.85rem; color: #e2e8f0; display: flex; justify-content: space-between; align-items: center;
    }
    .trial-bar strong { color: #4fd1c5; }

    .patient-banner {
        background: linear-gradient(135deg, #132238 0%, #0f1b2e 100%);
        border: 1px solid #26415c; border-left: 4px solid #4fd1c5;
        border-radius: 14px; padding: 0.85rem 1.1rem; margin: 0.75rem 0 1rem 0;
    }
    .patient-name { font-size: 1.12rem; font-weight: 700; color: #f8fafc; margin-bottom: 0.35rem; }
    .badge-row { display: flex; flex-wrap: wrap; gap: 0.45rem; }
    .badge { display: inline-block; padding: 0.2rem 0.65rem; border-radius: 999px; font-size: 0.76rem; font-weight: 600; }
    .badge-mint { background: rgba(79, 209, 197, 0.16); color: #4fd1c5; border: 1px solid rgba(79, 209, 197, 0.35); }
    .badge-blue { background: rgba(56, 189, 248, 0.14); color: #7dd3fc; border: 1px solid rgba(56, 189, 248, 0.3); }
    .badge-slate { background: rgba(148, 163, 184, 0.14); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.28); }

    .vital-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.55rem; margin: 0.6rem 0 0.85rem 0; }
    .vital-card { background: #0f172a; border: 1px solid #24344d; border-radius: 10px; padding: 0.55rem 0.4rem; text-align: center; }
    .vital-val { font-size: 1rem; font-weight: 700; color: #4fd1c5; }
    .vital-lbl { font-size: 0.7rem; color: #94a3b8; margin-top: 0.1rem; }

    label, .stMarkdown p, .stCaption { color: #e2e8f0 !important; }
    div[data-baseweb="input"], div[data-baseweb="base-input"], div[data-baseweb="textarea"], div[data-baseweb="select"] > div {
        background-color: #0f172a !important; border-color: #2c3e5a !important; color: #f8fafc !important; border-radius: 10px !important;
    }
    input, textarea, div[data-baseweb="select"] span, div[data-baseweb="select"] div { color: #f8fafc !important; background-color: transparent !important; }
    input::placeholder, textarea::placeholder { color: #64748b !important; }
    div[data-baseweb="select"] svg, div[data-testid="stDateInput"] svg { fill: #94a3b8 !important; color: #94a3b8 !important; }
    ul[data-baseweb="menu"] { background-color: #131e33 !important; border: 1px solid #24344d !important; }
    ul[data-baseweb="menu"] li { color: #f8fafc !important; }
    ul[data-baseweb="menu"] li:hover { background-color: #1e2d45 !important; }

    div[data-testid="stExpander"] { background-color: #131e33 !important; border: 1px solid #24344d !important; border-radius: 12px !important; overflow: hidden; }
    div[data-testid="stExpander"] summary, div[data-testid="stExpander"] summary:hover, div[data-testid="stExpander"] summary:focus {
        background-color: #131e33 !important; color: #f8fafc !important;
    }
    div[data-testid="stExpander"] summary p, div[data-testid="stExpander"] summary span, div[data-testid="stExpander"] summary svg {
        color: #f8fafc !important; fill: #f8fafc !important;
    }

    div.stButton > button, div.stDownloadButton > button {
        border-radius: 10px; font-weight: 700; font-size: 0.88rem; min-height: 2.55rem;
        background-color: #1a2842; color: #f8fafc; border: 1px solid #2e4263; transition: all 0.15s ease;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover { border-color: #4fd1c5; color: #4fd1c5; }
    div.stButton > button[kind="primary"], div.stDownloadButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4fd1c5 0%, #38b2ac 100%); color: #062126 !important; border: none;
    }
    div.stButton > button[kind="primary"] p, div.stDownloadButton > button[kind="primary"] p { color: #062126 !important; }
    div.stButton > button[kind="primary"]:hover { filter: brightness(1.06); color: #062126 !important; }

    @media (max-width: 640px) { .vital-grid { grid-template-columns: repeat(2, 1fr); } }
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

MP_LINK = st.secrets.get("MP_LINK_PRO", "https://www.mercadopago.com.mx")

# Correo maestro desde Secrets (puedes agregar más correos aquí si lo deseas)
ADMIN_EMAILS = [
    st.secrets.get("ADMIN_EMAIL", "").strip().lower(),
]

# --- UTILIDADES ---
def obtener_o_crear_suscripcion(user_id: str, email: str) -> dict:
    res = supabase.table("suscripciones").select("*").eq("user_id", user_id).execute()
    if res.data:
        return res.data[0]
    vigencia = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat()
    nueva = {
        "user_id": user_id,
        "email": email,
        "plan": "prueba",
        "estatus": "prueba",
        "vigencia_hasta": vigencia,
    }
    ins = supabase.table("suscripciones").insert(nueva).execute()
    return ins.data[0] if ins.data else nueva

def calcular_dias_restantes(vigencia_iso: str) -> int:
    if not vigencia_iso:
        return 0
    try:
        vig = datetime.fromisoformat(vigencia_iso.replace("Z", "+00:00"))
        delta = (vig - datetime.now(timezone.utc)).days
        return max(0, delta)
    except Exception:
        return 0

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

    bloque("1. IDENTIFICACIÓN")
    f_nac_obj = date.fromisoformat(p["fecha_nacimiento"]) if p.get("fecha_nacimiento") else None
    linea("Paciente", f"{p.get('nombre', '')} ({p.get('sexo', '-')})")
    linea("Fecha de nac. / Edad", f"{p.get('fecha_nacimiento', '-')} | {calcular_edad(f_nac_obj)}")
    linea("Tutor / Parentesco / Tel", f"{p.get('tutor', '-')} ({p.get('parentesco', '-')}) | {p.get('telefono', '-')}")
    linea("Domicilio", p.get("domicilio", "-"))

    hc = p.get("datos_hc") or {}
    bloque("2. HISTORIA CLÍNICA INICIAL")
    for k, label in [
        ("ahf", "Antecedentes heredofamiliares (AHF)"),
        ("perinatales", "Antecedentes perinatales"),
        ("apnp", "Antecedentes personales no patológicos (APNP)"),
        ("app", "Antecedentes personales patológicos (APP)"),
        ("motivo", "Motivo / Padecimiento actual"),
        ("ipas", "Interrogatorio por aparatos y sistemas (IPAS)"),
    ]:
        if hc.get(k):
            linea(label, hc.get(k))

    som_sv = [
        f"Peso: {hc.get('hc_peso') or '-'} kg",
        f"Talla: {hc.get('hc_talla') or '-'} cm",
        f"PC: {hc.get('hc_pc') or '-'} cm",
        f"Temp: {hc.get('hc_temp') or '-'} C",
        f"FC: {hc.get('hc_fc') or '-'} lpm",
        f"FR: {hc.get('hc_fr') or '-'} rpm",
        f"TA: {hc.get('hc_ta') or '-'} mmHg",
        f"SatO2: {hc.get('hc_sat') or '-'} %",
    ]
    if any(hc.get(k) for k in ("hc_peso", "hc_talla", "hc_pc", "hc_temp", "hc_fc", "hc_fr", "hc_ta", "hc_sat")):
        linea("Somatometría y signos vitales", " | ".join(som_sv))

    for k, label in [
        ("exploracion", "Exploración física"),
        ("auxiliares", "Auxiliares de diagnóstico"),
        ("dx", "Impresión diagnóstica"),
        ("plan", "Plan terapéutico inicial"),
        ("pronostico", "Pronóstico"),
    ]:
        if hc.get(k):
            linea(label, hc.get(k))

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
if "seccion" not in st.session_state:
    st.session_state.seccion = "👥 Mis Pacientes"

# --- PANTALLA DE LOGIN / REGISTRO ---
if not st.session_state.user:
    st.markdown("""
        <div class="brand-bar">
            <div class="brand-title">ECE <span>Pediátrico</span></div>
            <div class="brand-subtitle">30 días gratis • $99 MXN/mes</div>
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
        if st.button("Registrarme (30 días gratis)", type="primary", use_container_width=True):
            try:
                res = supabase.auth.sign_up({"email": email, "password": password})
                st.success("✅ Cuenta creada con 30 días de prueba gratis. Si Supabase pide confirmar correo, revísalo y luego inicia sesión.")
            except Exception as e:
                st.error(f"Error al registrarse: {e}")
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()


# --- USUARIO AUTENTICADO ---
user_id = st.session_state.user.id
user_email = st.session_state.user.email or ""

st.markdown("""
    <div class="brand-bar">
        <div class="brand-title">ECE <span>Pediátrico</span></div>
        <div class="brand-subtitle">Expediente Electrónico</div>
    </div>
""", unsafe_allow_html=True)

# Verificar suscripción (con pase maestro para el administrador)
es_admin = user_email.strip().lower() in [e for e in ADMIN_EMAILS if e]

if es_admin:
    sub = {"estatus": "activa", "plan": "maestra"}
    estatus_sub = "activa"
    dias_restantes = 9999
    tiene_acceso = True
else:
    sub = obtener_o_crear_suscripcion(user_id, user_email)
    estatus_sub = sub.get("estatus", "prueba")
    dias_restantes = calcular_dias_restantes(sub.get("vigencia_hasta"))
    tiene_acceso = (estatus_sub == "activa") or (estatus_sub == "prueba" and dias_restantes > 0)

if not tiene_acceso:
    st.markdown("""
        <div class="card" style="text-align:center; padding: 2rem 1.2rem;">
            <div class="card-title" style="border:none; font-size:1.25rem;">Tu prueba gratuita de 30 días ha finalizado</div>
            <p style="color:#94a3b8; margin-bottom:1.2rem;">
                Activa tu plan <strong>Pro</strong> por solo <strong>$99 MXN / mes</strong> para seguir gestionando tus expedientes pediátricos sin límite.
            </p>
        </div>
    """, unsafe_allow_html=True)
    st.link_button("💳 Suscribirme con Mercado Pago ($99 MXN/mes)", MP_LINK, type="primary", use_container_width=True)
    if st.button("Cerrar sesión", use_container_width=True):
        supabase.auth.sign_out()
        st.session_state.user = None
        st.session_state.paciente_activo = None
        st.rerun()
    st.stop()

# Aviso discreto solo para usuarios en periodo de prueba (nunca para admin)
if not es_admin and estatus_sub == "prueba":
    st.markdown(f"""
        <div class="trial-bar">
            <span>🎁 Prueba gratis: te quedan <strong>{dias_restantes} días</strong></span>
            <span>Plan Pro: <strong>$99 MXN/mes</strong></span>
        </div>
    """, unsafe_allow_html=True)

# Menú compacto con botones
n1, n2, n3 = st.columns(3)
if n1.button("👥 Pacientes", use_container_width=True, type="primary" if st.session_state.seccion == "👥 Mis Pacientes" else "secondary"):
    st.session_state.seccion = "👥 Mis Pacientes"
    st.rerun()
if n2.button("📋 Historia", use_container_width=True, type="primary" if st.session_state.seccion == "📋 Historia Clínica" else "secondary"):
    st.session_state.seccion = "📋 Historia Clínica"
    st.rerun()
if n3.button("📝 Notas", use_container_width=True, type="primary" if st.session_state.seccion == "📝 Notas de Evolución" else "secondary"):
    st.session_state.seccion = "📝 Notas de Evolución"
    st.rerun()

n4, n5, n6 = st.columns(3)
if n4.button("💉 Vacunas", use_container_width=True, type="primary" if st.session_state.seccion == "💉 Vacunas" else "secondary"):
    st.session_state.seccion = "💉 Vacunas"
    st.rerun()
if n5.button("📄 PDF", use_container_width=True, type="primary" if st.session_state.seccion == "📄 Exportar PDF" else "secondary"):
    st.session_state.seccion = "📄 Exportar PDF"
    st.rerun()
if n6.button("Salir", use_container_width=True):
    supabase.auth.sign_out()
    st.session_state.user = None
    st.session_state.paciente_activo = None
    st.rerun()

seccion = st.session_state.seccion

resp_pac = supabase.table("pacientes").select("*").eq("user_id", user_id).order("updated_at", desc=True).execute()
pacientes = resp_pac.data or []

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
                st.session_state.seccion = "📋 Historia Clínica"
                st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    if p_act:
        with st.expander(f"✏️ Editar o eliminar a {p_act['nombre']}"):
            e_nombre = st.text_input("Nombre completo *", value=p_act.get("nombre", ""), key="ed_nom")
            c1, c2 = st.columns(2)
            fn_val = date.fromisoformat(p_act["fecha_nacimiento"]) if p_act.get("fecha_nacimiento") else date(2022, 1, 1)
            e_fnac = c1.date_input("Fecha de nacimiento", value=fn_val, max_value=date.today(), key="ed_fnac")
            e_sexo = c2.selectbox("Sexo", ["Masculino", "Femenino"], index=0 if p_act.get("sexo") == "Masculino" else 1, key="ed_sexo")
            e_tutor = st.text_input("Nombre del tutor", value=p_act.get("tutor") or "", key="ed_tut")
            c3, c4 = st.columns(2)
            e_par = c3.text_input("Parentesco", value=p_act.get("parentesco") or "", key="ed_par")
            e_tel = c4.text_input("Teléfono", value=p_act.get("telefono") or "", key="ed_tel")
            e_dom = st.text_area("Domicilio", value=p_act.get("domicilio") or "", height=68, key="ed_dom")

            if st.button("Guardar cambios", type="primary", use_container_width=True):
                datos_act = {
                    "nombre": e_nombre.strip(),
                    "fecha_nacimiento": str(e_fnac),
                    "sexo": e_sexo,
                    "tutor": e_tutor,
                    "parentesco": e_par,
                    "telefono": e_tel,
                    "domicilio": e_dom,
                }
                res = supabase.table("pacientes").update(datos_act).eq("id", p_act["id"]).execute()
                if res.data:
                    st.session_state.paciente_activo = res.data[0]
                    st.success("✅ Datos del paciente actualizados.")
                    st.rerun()

            st.divider()
            confirmar_del = st.checkbox("Confirmo que deseo eliminar este paciente y sus registros", key="chk_del")
            if st.button("🗑️ Eliminar paciente", use_container_width=True, disabled=not confirmar_del):
                supabase.table("notas_evolucion").delete().eq("paciente_id", p_act["id"]).execute()
                supabase.table("vacunas").delete().eq("paciente_id", p_act["id"]).execute()
                supabase.table("pacientes").delete().eq("id", p_act["id"]).execute()
                st.session_state.paciente_activo = None
                st.success("Paciente eliminado.")
                st.rerun()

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
                    st.session_state.seccion = "📋 Historia Clínica"
                    st.success("✅ Paciente creado y seleccionado.")
                    st.rerun()

    if not es_admin and estatus_sub == "prueba":
        st.link_button("💳 Activar Plan Pro ($99 MXN/mes) con Mercado Pago", MP_LINK, use_container_width=True)


# ==========================================
# 2. HISTORIA CLÍNICA
# ==========================================
elif seccion == "📋 Historia Clínica":
    if not p_act:
        st.warning("Primero selecciona o crea un paciente en **👥 Pacientes**.")
    else:
        hc = p_act.get("datos_hc") or {}
        st.markdown('<div class="card"><div class="card-title">Historia Clínica Inicial</div>', unsafe_allow_html=True)
        ahf = st.text_area("Antecedentes heredofamiliares (AHF)", value=hc.get("ahf", ""), height=80)
        perinatales = st.text_area("Antecedentes perinatales (G/P/A, parto, APGAR, Silverman, RN)", value=hc.get("perinatales", ""), height=90)
        apnp = st.text_area("Antecedentes personales no patológicos (APNP: alimentación, desarrollo, vivienda, higiene)", value=hc.get("apnp", ""), height=90)
        app = st.text_area("Antecedentes personales patológicos (APP: alergias, cirugías, hospitalizaciones, transfusiones, fármacos)", value=hc.get("app", ""), height=90)
        motivo = st.text_area("Motivo de consulta / Padecimiento actual", value=hc.get("motivo", ""), height=90)
        ipas = st.text_area("Interrogatorio por aparatos y sistemas (IPAS)", value=hc.get("ipas", ""), height=85)

        st.markdown("**Somatometría y signos vitales**")
        s1, s2, s3, s4 = st.columns(4)
        hc_peso = s1.text_input("Peso (kg)", value=hc.get("hc_peso", ""))
        hc_talla = s2.text_input("Talla (cm)", value=hc.get("hc_talla", ""))
        hc_pc = s3.text_input("PC (cm)", value=hc.get("hc_pc", ""))
        hc_temp = s4.text_input("Temp (°C)", value=hc.get("hc_temp", ""))

        s5, s6, s7, s8 = st.columns(4)
        hc_fc = s5.text_input("FC (lpm)", value=hc.get("hc_fc", ""))
        hc_fr = s6.text_input("FR (rpm)", value=hc.get("hc_fr", ""))
        hc_ta = s7.text_input("TA (mmHg)", value=hc.get("hc_ta", ""))
        hc_sat = s8.text_input("SatO2 (%)", value=hc.get("hc_sat", ""))

        exploracion = st.text_area("Exploración física", value=hc.get("exploracion", ""), height=100)
        auxiliares = st.text_area("Auxiliares de diagnóstico (Lab / Gabinete)", value=hc.get("auxiliares", ""), height=80)
        dx = st.text_area("Impresión diagnóstica", value=hc.get("dx", ""), height=80)
        plan = st.text_area("Plan terapéutico inicial", value=hc.get("plan", ""), height=100)
        pronostico = st.text_area("Pronóstico", value=hc.get("pronostico", ""), height=68)

        if st.button("💾 Guardar Historia Clínica", type="primary", use_container_width=True):
            nuevo_hc = {
                "ahf": ahf, "perinatales": perinatales, "apnp": apnp, "app": app,
                "motivo": motivo, "ipas": ipas,
                "hc_peso": hc_peso, "hc_talla": hc_talla, "hc_pc": hc_pc, "hc_temp": hc_temp,
                "hc_fc": hc_fc, "hc_fr": hc_fr, "hc_ta": hc_ta, "hc_sat": hc_sat,
                "exploracion": exploracion, "auxiliares": auxiliares,
                "dx": dx, "plan": plan, "pronostico": pronostico,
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
        st.warning("Primero selecciona un paciente en **👥 Pacientes**.")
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
        st.warning("Primero selecciona un paciente en **👥 Pacientes**.")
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
        st.warning("Primero selecciona un paciente en **👥 Pacientes**.")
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
