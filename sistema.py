import streamlit as st
from fpdf import FPDF
from datetime import date

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="DarxPed | Historia Clínica Pediátrica",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- ESTILO VISUAL MODERNO (DARXPED) ---
st.markdown("""
    <style>
    /* Fondo general limpio */
    .stApp {
        background-color: #f3f6fa;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }

    /* Encabezado principal tipo banner */
    .hero-card {
        background: linear-gradient(135deg, #0b3954 0%, #0f62fe 100%);
        color: white;
        padding: 1.4rem 1.8rem;
        border-radius: 14px;
        margin-bottom: 1.2rem;
        box-shadow: 0 6px 18px rgba(11, 57, 84, 0.16);
    }
    .hero-card h1 {
        color: #ffffff !important;
        margin: 0;
        font-size: 1.85rem;
        font-weight: 700;
        letter-spacing: -0.3px;
    }
    .hero-card p {
        color: #dbeafe;
        margin: 0.35rem 0 0 0;
        font-size: 0.95rem;
    }

    /* Barra lateral */
    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e2e8f0;
    }
    section[data-testid="stSidebar"] h2 {
        color: #0b3954;
        font-size: 1.05rem;
        font-weight: 700;
        border-bottom: 2px solid #e2e8f0;
        padding-bottom: 0.35rem;
    }

    /* Pestañas modernas */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #ffffff;
        padding: 8px 10px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #f1f5f9;
        border-radius: 8px;
        padding: 8px 14px;
        color: #334155;
        font-weight: 600;
        font-size: 0.88rem;
        border: none;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #e2e8f0;
        color: #0b3954;
    }
    .stTabs [aria-selected="true"] {
        background-color: #0b3954 !important;
        color: #ffffff !important;
    }

    /* Tarjetas de sección */
    .section-card {
        background-color: #ffffff;
        padding: 1.1rem 1.3rem 0.6rem 1.3rem;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        margin-bottom: 0.9rem;
    }
    .section-title {
        color: #0b3954;
        font-size: 1.05rem;
        font-weight: 700;
        margin-bottom: 0.6rem;
        border-left: 4px solid #0f62fe;
        padding-left: 10px;
    }

    /* Métricas */
    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        padding: 10px 14px;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #0f62fe;
    }

    /* Botón principal */
    div.stDownloadButton > button {
        background: linear-gradient(135deg, #0b3954 0%, #0f62fe 100%);
        color: white;
        font-weight: 700;
        border-radius: 10px;
        padding: 0.7rem 1.2rem;
        border: none;
        box-shadow: 0 4px 12px rgba(15, 98, 254, 0.25);
    }
    div.stDownloadButton > button:hover {
        opacity: 0.95;
        transform: translateY(-1px);
    }
    </style>
""", unsafe_allow_html=True)

# --- FUNCIONES AUXILIARES ---
def calcular_edad(f_nac: date) -> str:
    hoy = date.today()
    anios = hoy.year - f_nac.year - ((hoy.month, hoy.day) < (f_nac.month, f_nac.day))
    meses = (hoy.year - f_nac.year) * 12 + hoy.month - f_nac.month - (hoy.day < f_nac.day)
    if anios >= 2:
        return f"{anios} años, {meses % 12} meses"
    elif meses >= 1:
        return f"{meses} meses"
    else:
        return f"{(hoy - f_nac).days} días"

def limpiar_pdf(texto: str) -> str:
    """Convierte caracteres especiales para evitar errores en FPDF clásico."""
    if not texto or str(texto).strip() == "":
        return "No referido / Sin dato"
    reemplazos = {
        "°": " ", "–": "-", "—": "-", "“": '"', "”": '"',
        "‘": "'", "’": "'", "•": "-", "²": "2"
    }
    s = str(texto)
    for k, v in reemplazos.items():
        s = s.replace(k, v)
    return s.encode("latin-1", "replace").decode("latin-1")

# --- CLASE PDF PROFESIONAL ---
class ExpedientePDF(FPDF):
    def header(self):
        # Barra superior azul marino
        self.set_fill_color(11, 57, 84)
        self.rect(0, 0, 210, 22, "F")
        self.set_y(6)
        self.set_text_color(255, 255, 255)
        self.set_font("Arial", "B", 14)
        self.cell(0, 6, limpiar_pdf("DARXPED  |  HISTORIA CLÍNICA PEDIÁTRICA INTEGRAL"), ln=True, align="C")
        self.set_font("Arial", "", 8.5)
        self.set_text_color(219, 234, 254)
        self.cell(0, 5, limpiar_pdf(f"Fecha de elaboración: {date.today().strftime('%d/%m/%Y')}"), ln=True, align="C")
        self.set_text_color(30, 41, 59)
        self.ln(8)

    def footer(self):
        self.set_y(-14)
        self.set_draw_color(203, 213, 225)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(2)
        self.set_font("Arial", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 6, limpiar_pdf(f"Documento clínico generado con DarxPed  •  Página {self.page_no()}/{{nb}}"), align="C")

    def titulo_bloque(self, numero: str, titulo: str):
        self.ln(3)
        self.set_fill_color(232, 240, 250)
        self.set_draw_color(15, 98, 254)
        self.set_line_width(0.6)
        self.set_text_color(11, 57, 84)
        self.set_font("Arial", "B", 10.5)
        self.cell(0, 7.5, limpiar_pdf(f"  {numero}. {titulo}"), ln=True, fill=True, border="L")
        self.set_line_width(0.2)
        self.set_text_color(30, 41, 59)
        self.ln(1.5)

    def campo(self, etiqueta: str, valor: str):
        self.set_font("Arial", "B", 9)
        self.set_text_color(51, 65, 85)
        self.write(5.2, limpiar_pdf(f"{etiqueta}: "))
        self.set_font("Arial", "", 9)
        self.set_text_color(15, 23, 42)
        self.multi_cell(0, 5.2, limpiar_pdf(valor))
        self.ln(0.6)

def generar_pdf_bytes(d: dict) -> bytes:
    pdf = ExpedientePDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    # 1. Identificación
    pdf.titulo_bloque("1", "FICHA DE IDENTIFICACIÓN")
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(203, 213, 225)
    pdf.set_font("Arial", "B", 9.5)
    pdf.cell(125, 7, limpiar_pdf(f" Paciente: {d['nombre']}"), border=1, fill=True)
    pdf.cell(65, 7, limpiar_pdf(f" Sexo: {d['sexo']}"), border=1, fill=True, ln=True)
    pdf.set_font("Arial", "", 9)
    pdf.cell(65, 6.5, limpiar_pdf(f" F. Nac.: {d['f_nac']}"), border=1)
    pdf.cell(60, 6.5, limpiar_pdf(f" Edad: {d['edad']}"), border=1)
    pdf.cell(65, 6.5, limpiar_pdf(f" Tel.: {d['telefono'] or '-'}"), border=1, ln=True)
    pdf.cell(125, 6.5, limpiar_pdf(f" Tutor: {d['tutor'] or '-'}"), border=1)
    pdf.cell(65, 6.5, limpiar_pdf(f" Parentesco: {d['parentesco'] or '-'}"), border=1, ln=True)
    pdf.multi_cell(190, 6, limpiar_pdf(f" Domicilio: {d['domicilio'] or '-'}"), border=1)

    # 2. Somatometría y Signos Vitales en tabla
    pdf.titulo_bloque("2", "SOMATOMETRÍA Y SIGNOS VITALES")
    pdf.set_font("Arial", "B", 8.5)
    pdf.set_fill_color(241, 245, 249)
    anchos = [38, 38, 38, 38, 38]
    enc_som = ["Peso", "Talla", "IMC", "P. Cefálico", "P. Abdominal"]
    val_som = [f"{d['peso']} kg", f"{d['talla']} cm", d["imc"], f"{d['p_cef'] or '-'} cm", f"{d['p_abd'] or '-'} cm"]
    for i, t in enumerate(enc_som):
        pdf.cell(anchos[i], 6, limpiar_pdf(t), border=1, align="C", fill=True)
    pdf.ln()
    pdf.set_font("Arial", "", 9)
    for i, v in enumerate(val_som):
        pdf.cell(anchos[i], 6.5, limpiar_pdf(v), border=1, align="C")
    pdf.ln()

    pdf.set_font("Arial", "B", 8.5)
    enc_sv = ["Temperatura", "FC", "FR", "SatO2", "TA"]
    val_sv = [f"{d['temp'] or '-'} C", f"{d['fc'] or '-'} lpm", f"{d['fr'] or '-'} rpm", f"{d['sat'] or '-'} %", f"{d['ta'] or '-'} mmHg"]
    for i, t in enumerate(enc_sv):
        pdf.cell(anchos[i], 6, limpiar_pdf(t), border=1, align="C", fill=True)
    pdf.ln()
    pdf.set_font("Arial", "", 9)
    for i, v in enumerate(val_sv):
        pdf.cell(anchos[i], 6.5, limpiar_pdf(v), border=1, align="C")
    pdf.ln()

    # 3. Antecedentes
    pdf.titulo_bloque("3", "ANTECEDENTES PERINATALES Y FAMILIARES")
    pdf.campo("Gesta / Para / Abortos", d["gestas"])
    pdf.campo("Evolución del embarazo", d["evol_preg"])
    pdf.campo("Parto / APGAR / Silverman", f"{d['tipo_p']} | APGAR: {d['apgar'] or '-'} | Silverman: {d['silverman'] or '-'}")
    pdf.campo("Hospitalización RN / Complicaciones", d["hosp_rn"])
    pdf.campo("AHF Positivos", d["ahf_resumen"])
    pdf.campo("Detalle AHF y parentesco", d["ahf_detalles"])

    # 4. Interrogatorio
    pdf.titulo_bloque("4", "INTERROGATORIO POR APARATOS Y SISTEMAS")
    pdf.campo("Motivo de consulta / Padecimiento actual", d["motivo"])
    pdf.campo("Digestivo", d["digestivo"])
    pdf.campo("Respiratorio", d["respiratorio"])
    pdf.campo("Cardiovascular", d["cardio"])
    pdf.campo("Neurológico y desarrollo", d["neuro"])
    pdf.campo("Inmunizaciones", d["inmuno"])

    # 5. Exploración Física
    pdf.titulo_bloque("5", "EXPLORACIÓN FÍSICA")
    pdf.campo("Habitus exterior", d["habitus"])
    pdf.campo("Cabeza y cuello", d["cabeza"])
    pdf.campo("Tórax", d["torax"])
    pdf.campo("Abdomen", d["abdomen"])
    pdf.campo("Extremidades y columna", d["extremidades"])
    pdf.campo("Genitales y ano", d["genitales"])

    # 6. Auxiliares
    pdf.titulo_bloque("6", "AUXILIARES DE DIAGNÓSTICO")
    pdf.campo("Resultados de Laboratorio", d["laboratorio"])
    pdf.campo("Estudios de Gabinete", d["gabinete"])

    # 7. Diagnóstico y Plan
    pdf.titulo_bloque("7", "IMPRESIÓN DIAGNÓSTICA, PLAN Y PRONÓSTICO")
    pdf.campo("Impresión Diagnóstica", d["dx"])
    pdf.campo("Plan Terapéutico y Medicación", d["tratamiento"])
    pdf.campo("Pronóstico", d["pronostico"])

    # Bloque de firma
    pdf.ln(10)
    pdf.set_draw_color(100, 116, 139)
    pdf.line(65, pdf.get_y(), 145, pdf.get_y())
    pdf.ln(2)
    pdf.set_font("Arial", "B", 9)
    pdf.cell(0, 5, limpiar_pdf("Nombre y Firma del Médico"), ln=True, align="C")

    return pdf.output(dest="S").encode("latin-1", "replace")


# --- ENCABEZADO TIPO BANNER ---
st.markdown(f"""
    <div class="hero-card">
        <h1>🩺 DarxPed — Historia Clínica Pediátrica</h1>
        <p>Expediente integral con cálculo automático y exportación profesional a PDF &nbsp;|&nbsp; Fecha: {date.today().strftime('%d/%m/%Y')}</p>
    </div>
""", unsafe_allow_html=True)

# --- BARRA LATERAL: SOMATOMETRÍA Y SIGNOS VITALES ---
with st.sidebar:
    st.markdown("## 📊 Somatometría")
    col_s1, col_s2 = st.columns(2)
    peso = col_s1.number_input("Peso (kg)", min_value=0.0, max_value=200.0, value=0.0, step=0.1)
    talla = col_s2.number_input("Talla (cm)", min_value=0.0, max_value=230.0, value=0.0, step=0.5)
    p_cef = col_s1.text_input("P. Cefálico (cm)")
    p_abd = col_s2.text_input("P. Abdominal (cm)")

    imc_str = "-"
    if peso > 0 and talla > 0:
        imc_val = peso / ((talla / 100) ** 2)
        imc_str = f"{imc_val:.1f} kg/m²"
        st.metric("IMC calculado", imc_str)

    st.markdown("## 🌡️ Signos Vitales")
    col_v1, col_v2 = st.columns(2)
    temp = col_v1.text_input("Temp (°C)")
    fc = col_v2.text_input("FC (lpm)")
    fr = col_v1.text_input("FR (rpm)")
    sat = col_v2.text_input("SatO2 (%)")
    ta = st.text_input("Tensión Arterial (mmHg)")

# --- CUERPO PRINCIPAL (PESTAÑAS) ---
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "👤 Identificación",
    "👶 Antecedentes",
    "🩺 Interrogatorio",
    "🔍 Exploración",
    "🔬 Auxiliares",
    "📝 Plan y PDF"
])

with tab1:
    st.markdown('<div class="section-card"><div class="section-title">Ficha de Identificación</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([2, 1.2, 1])
    nombre = c1.text_input("Nombre completo del paciente *")
    f_nac = c2.date_input("Fecha de nacimiento", value=date(2020, 1, 1), max_value=date.today())
    sexo = c3.selectbox("Sexo", ["Masculino", "Femenino"])

    edad_str = calcular_edad(f_nac)
    st.info(f"**Edad exacta calculada:** {edad_str}")

    c4, c5, c6 = st.columns([2, 1.2, 1.2])
    tutor = c4.text_input("Nombre del padre / madre / tutor")
    parentesco = c5.text_input("Parentesco")
    telefono = c6.text_input("Teléfono de contacto")
    domicilio = st.text_area("Domicilio completo", height=70)
    st.markdown('</div>', unsafe_allow_html=True)

with tab2:
    col_ant1, col_ant2 = st.columns(2)
    with col_ant1:
        st.markdown('<div class="section-card"><div class="section-title">Antecedentes Perinatales</div>', unsafe_allow_html=True)
        gestas = st.text_input("No. Gesta / Para / Abortos")
        evol_preg = st.text_area("Evolución del embarazo", height=80)
        tipo_p = st.selectbox("Tipo de parto", ["Eutócico", "Cesárea", "Fórceps"])
        cp1, cp2 = st.columns(2)
        apgar = cp1.text_input("APGAR (1'/5')")
        silverman = cp2.text_input("Silverman-Andersen")
        hosp_rn = st.text_area("Hospitalización del RN / Complicaciones", height=80)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_ant2:
        st.markdown('<div class="section-card"><div class="section-title">Antecedentes Heredofamiliares</div>', unsafe_allow_html=True)
        st.caption("Marque los antecedentes positivos:")
        c_ahf1, c_ahf2 = st.columns(2)
        diab = c_ahf1.checkbox("Diabetes Mellitus")
        hta = c_ahf2.checkbox("Hipertensión Arterial")
        neoplasia = c_ahf1.checkbox("Cáncer / Neoplasias")
        alergia = c_ahf2.checkbox("Alergias Familiares")
        ahf_detalles = st.text_area("Detalle de AHF y parentesco", height=185)
        st.markdown('</div>', unsafe_allow_html=True)

with tab3:
    st.markdown('<div class="section-card"><div class="section-title">Interrogatorio por Aparatos y Sistemas</div>', unsafe_allow_html=True)
    motivo = st.text_area("Motivo de consulta / Padecimiento actual", height=95)
    col_sys1, col_sys2 = st.columns(2)
    with col_sys1:
        digestivo = st.text_area("Aparato Digestivo", height=85)
        respiratorio = st.text_area("Aparato Respiratorio", height=85)
        cardio = st.text_area("Aparato Cardiovascular", height=85)
    with col_sys2:
        neuro = st.text_area("Neurológico y Desarrollo Psicomotor", height=85)
        inmuno = st.text_area("Inmunizaciones (Esquema de vacunas)", height=85)
    st.markdown('</div>', unsafe_allow_html=True)

with tab4:
    st.markdown('<div class="section-card"><div class="section-title">Exploración Física Detallada</div>', unsafe_allow_html=True)
    usar_normal = st.toggle("⚡ Precargar exploración normal básica (edita solo lo alterado)")
    col_ef1, col_ef2 = st.columns(2)
    with col_ef1:
        habitus = st.text_area("Habitus Exterior", value="Paciente consciente, activo, reactivo, hidratado, sin facies de dolor." if usar_normal else "", height=80)
        cabeza = st.text_area("Cabeza y Cuello (Fontanelas, ojos, oídos, faringe)", value="Normocéfalo, pupilas isocóricas normorreflécticas, conductos auditivos y membranas timpánicas sin alteraciones, faringe no hiperémica, cuello sin adenomegalias." if usar_normal else "", height=95)
        torax = st.text_area("Tórax (Campos pulmonares, ruidos cardiacos)", value="Campos pulmonares con murmullo vesicular conservado, sin estertores ni sibilancias. Ruidos cardiacos rítmicos de buen tono e intensidad." if usar_normal else "", height=95)
    with col_ef2:
        abdomen = st.text_area("Abdomen (Masas, visceromegalias, ruidos)", value="Blando, depresible, no doloroso a la palpación, sin visceromegalias ni masas, peristalsis presente y normal." if usar_normal else "", height=80)
        extremidades = st.text_area("Extremidades y Columna", value="Íntegras, simétricas, llenado capilar menor de 2 segundos, columna alineada." if usar_normal else "", height=95)
        genitales = st.text_area("Genitales y Ano", value="Fenotípicamente acordes a edad y sexo, sin alteraciones macroscópicas." if usar_normal else "", height=95)
    st.markdown('</div>', unsafe_allow_html=True)

with tab5:
    st.markdown('<div class="section-card"><div class="section-title">Auxiliares de Diagnóstico</div>', unsafe_allow_html=True)
    col_ax1, col_ax2 = st.columns(2)
    laboratorio = col_ax1.text_area("Resultados de Laboratorio", height=160)
    gabinete = col_ax2.text_area("Estudios de Gabinete (RX, USG, TAC, etc.)", height=160)
    st.markdown('</div>', unsafe_allow_html=True)

with tab6:
    st.markdown('<div class="section-card"><div class="section-title">Impresión Diagnóstica, Plan y Exportación</div>', unsafe_allow_html=True)
    dx = st.text_area("Impresión Diagnóstica", height=100)
    tratamiento = st.text_area("Plan Terapéutico y Medicación", height=150)
    pronostico = st.text_input("Pronóstico", value="Reservado a evolución / Bueno para la vida y la función")

    st.divider()
    if not nombre.strip():
        st.warning("⚠️ Ingresa el **Nombre del paciente** en la pestaña **Identificación** para generar y descargar el PDF.")
    else:
        ahf_lista = [k for k, v in {
            "Diabetes Mellitus": diab,
            "Hipertensión Arterial": hta,
            "Cáncer / Neoplasias": neoplasia,
            "Alergias Familiares": alergia
        }.items() if v]

        datos_expediente = {
            "nombre": nombre, "f_nac": f_nac.strftime("%d/%m/%Y"), "edad": edad_str,
            "sexo": sexo, "tutor": tutor, "parentesco": parentesco, "telefono": telefono,
            "domicilio": domicilio, "peso": f"{peso:.1f}" if peso > 0 else "-",
            "talla": f"{talla:.1f}" if talla > 0 else "-", "imc": imc_str,
            "p_cef": p_cef, "p_abd": p_abd, "temp": temp, "fc": fc, "fr": fr,
            "sat": sat, "ta": ta, "gestas": gestas, "evol_preg": evol_preg,
            "tipo_p": tipo_p, "apgar": apgar, "silverman": silverman, "hosp_rn": hosp_rn,
            "ahf_resumen": ", ".join(ahf_lista) if ahf_lista else "Negados",
            "ahf_detalles": ahf_detalles, "motivo": motivo, "digestivo": digestivo,
            "respiratorio": respiratorio, "cardio": cardio, "neuro": neuro, "inmuno": inmuno,
            "habitus": habitus, "cabeza": cabeza, "torax": torax, "abdomen": abdomen,
            "extremidades": extremidades, "genitales": genitales, "laboratorio": laboratorio,
            "gabinete": gabinete, "dx": dx, "tratamiento": tratamiento, "pronostico": pronostico
        }

        pdf_bytes = generar_pdf_bytes(datos_expediente)
        st.download_button(
            label="📥 DESCARGAR EXPEDIENTE COMPLETO EN PDF",
            data=pdf_bytes,
            file_name=f"DarxPed_{nombre.strip().replace(' ', '_')}_{date.today()}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    st.markdown('</div>', unsafe_allow_html=True)
