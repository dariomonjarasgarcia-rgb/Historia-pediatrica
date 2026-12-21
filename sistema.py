    /* Labels en modo oscuro */
    label, .stMarkdown p, .stCaption {
        color: #e2e8f0 !important;
    }

    /* Inputs, textareas y selectboxes con fondo oscuro real */
    div[data-baseweb="input"],
    div[data-baseweb="base-input"],
    div[data-baseweb="textarea"],
    div[data-baseweb="select"] > div {
        background-color: #0f172a !important;
        border-color: #2c3e5a !important;
        color: #f8fafc !important;
        border-radius: 10px !important;
    }
    input, textarea, div[data-baseweb="select"] span, div[data-baseweb="select"] div {
        color: #f8fafc !important;
        background-color: transparent !important;
    }
    input::placeholder, textarea::placeholder {
        color: #64748b !important;
    }
    /* Iconos de flecha y calendario en campos */
    div[data-baseweb="select"] svg,
    div[data-testid="stDateInput"] svg {
        fill: #94a3b8 !important;
        color: #94a3b8 !important;
    }
    /* Menú desplegable abierto */
    ul[data-baseweb="menu"] {
        background-color: #131e33 !important;
        border: 1px solid #24344d !important;
    }
    ul[data-baseweb="menu"] li {
        color: #f8fafc !important;
    }
    ul[data-baseweb="menu"] li:hover {
        background-color: #1e2d45 !important;
    }

    /* Expanders (encabezado oscuro) */
    div[data-testid="stExpander"] {
        background-color: #131e33 !important;
        border: 1px solid #24344d !important;
        border-radius: 12px !important;
        overflow: hidden;
    }
    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary:hover,
    div[data-testid="stExpander"] summary:focus {
        background-color: #131e33 !important;
        color: #f8fafc !important;
    }
    div[data-testid="stExpander"] summary p,
    div[data-testid="stExpander"] summary span,
    div[data-testid="stExpander"] summary svg {
        color: #f8fafc !important;
        fill: #f8fafc !important;
    }
