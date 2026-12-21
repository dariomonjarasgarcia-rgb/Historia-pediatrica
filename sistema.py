import streamlit as st
from supabase import create_client, Client
from fpdf import FPDF
from datetime import date

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="DarxPed | Expediente Pediátrico",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- ESTILO PROFESIONAL MINIMALISTA ---
st.markdown("""
    <style>
    .stApp { background-color: #f8fafc; color: #0f172a; }
    .block-container { padding-top: 1rem; padding-bottom: 2rem; max-width: 980px; }

    /* Ocultar el ruido visual de la barra superior */
    header[data-testid="stHeader"] { background: transparent; height: 2.2rem; }
    div[data-testid="stToolbar"] { visibility: hidden; }

    /* Barra de marca minimalista */
    .brand-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.6rem 0.2rem 0.85rem 0.2rem;
        border-bottom: 1px solid #e2e8f0;
        margin-bottom: 1rem;
    }
    .brand-title {
        font-size: 1.35rem;
        font-weight: 800;
        color: #0f172a;
        letter-spacing: -0.02em;
        margin: 0;
    }
    .brand-title span {
        color: #0f62fe;
    }
    .brand-subtitle {
        font-size: 0.78rem;
        color: #64748b;
        font-weight: 500;
    }

    /* Tarjetas limpias */
    .card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1rem 1.15rem;
        margin-bottom: 0.85rem;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
    }
    .card-title {
        color: #0f172a;
        font-weight: 700;
        font-size: 0.95rem;
        margin-bottom: 0.55rem;
        padding-bottom: 0.45rem;
        border-bottom: 1px solid #f1f5f9;
    }

    /* Botones e inputs limpios */
    div.stButton > button, div.stDownloadButton > button {
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.9rem;
        min-height: 2.5rem;
        border: 1px solid #cbd5e1;
    }
    div.stButton > button[kind="primary"] {
        background-color: #0f172a;
        color: #ffffff;
        border: none;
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
    pdf.cell(0, 6, limpiar_pdf("DARXPED  |  EXPEDIENTE PEDIÁTRICO"), ln=True, align="C")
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
            <div>
                <div class="brand-title">Darx<span>Ped</span></div>
                <div class="brand-subtitle">Expediente Pediátrico Digital</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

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
    st.stop()


# --- USUARIO AUTENTICADO ---
user_id = st.session_state.user.id
user_email = st.session_state.user.email

st.markdown("""
    <div class="brand-bar">
        <div class="brand-title">Darx<span>Ped</span></div>
        <div class="brand-subtitle">Consultorio</div>
    </div>
""", unsafe_allow_html=True)

# Menú compacto (no se corta en celular)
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

# Si hay paciente activo, mostrar una franja discreta
p_act = st.session_state.paciente_activo
if p_act:
    f_nac_p = date.fromisoformat(p_act["fecha_nacimiento"]) if p_act.get("fecha_nacimiento") else None
    st.info(f"**Paciente activo:** {p_act['nombre']} ({calcular_edad(f_nac_p)})")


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
                st.success(f"Expediente de {p['nombre']} abierto. Cambia de sección arriba.")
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
            with st.expander(f"📅 {n['fecha']}  •  Peso: {n.get('peso') or '-'} kg  •  { (n.get('analisis') or '')[:40] }"):
                st.write(f"**Signos:** Temp {n.get('temp') or '-'} | FC {n.get('fc') or '-'} | FR {n.get('fr') or '-'} | SatO2 {n.get('sat') or '-'}%")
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
            file_name=f"DarxPed_{p_act['nombre'].replace(' ', '_')}_{date.today()}.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )
