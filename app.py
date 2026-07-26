import streamlit as st
import ollama
from pypdf import PdfReader
import pandas as pd
from prompts import SYSTEM_PROMPT, DOC_ANALYSIS_PROMPT

# 1. Configuration de la page
st.set_page_config(
    page_title="zZlta — Your Investments Second Brain",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Styles CSS Zelta Pro (Minimaliste, Premium, Zéro Emoji)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        background-color: #F4F6F6 !important;
        color: #103B47;
    }

    .stApp {
        background-color: #F4F6F6;
    }

    /* Colors */
    :root {
        --zz-dark: #103B47;
        --zz-orange: #E26D00;
        --zz-light-bg: #EAEFEF;
        --zz-border: #D1DEE1;
        --zz-card-bg: #FFFFFF;
    }

    /* Top Brand Bar */
    .brand-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 15px;
        border-bottom: 1px solid var(--zz-border);
        margin-bottom: 20px;
    }

    .brand-logo-text {
        font-size: 2.8rem;
        font-weight: 800;
        color: var(--zz-dark);
        line-height: 1;
        letter-spacing: -1.5px;
    }

    .brand-zeta-symbol {
        color: var(--zz-orange);
        font-family: serif;
        font-weight: 400;
    }

    .brand-tagline {
        font-size: 0.75rem;
        font-weight: 700;
        color: #5A7B84;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-top: 6px;
    }

    /* KPI Cards Top */
    .kpi-card {
        background-color: var(--zz-card-bg);
        border: 1px solid var(--zz-border);
        border-radius: 8px;
        padding: 12px 16px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }
    
    .kpi-title {
        font-size: 0.75rem;
        color: #5A7B84;
        font-weight: 600;
        text-transform: uppercase;
    }

    .kpi-value {
        font-size: 1.3rem;
        font-weight: 700;
        color: var(--zz-dark);
        margin-top: 2px;
    }

    /* Security Workspace Banner */
    .workspace-banner {
        background-color: #FFFFFF;
        border-left: 4px solid var(--zz-orange);
        border-top: 1px solid var(--zz-border);
        border-right: 1px solid var(--zz-border);
        border-bottom: 1px solid var(--zz-border);
        border-radius: 6px;
        padding: 12px 18px;
        margin-bottom: 20px;
        font-size: 0.88rem;
        color: var(--zz-dark);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    /* Sidebar customization */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid var(--zz-border);
    }

    /* Custom Input and Buttons */
    .stButton > button {
        background-color: #FFFFFF;
        color: var(--zz-dark);
        border: 1px solid var(--zz-border);
        border-radius: 6px;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        border-color: var(--zz-orange);
        color: var(--zz-orange);
        background-color: #FFFDFB;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 6px 6px 0px 0px;
        padding: 12px 24px;
        background-color: #EAEFEF;
        color: #5A7B84;
        font-weight: 600;
    }

    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: var(--zz-dark) !important;
        font-weight: 700 !important;
        border-top: 3px solid var(--zz-orange) !important;
    }
</style>
""", unsafe_allow_html=True)

# 3. Sidebar (Contrôle & Configuration)
with st.sidebar:
    st.markdown("""
        <div style='margin-bottom: 20px;'>
            <div style='font-size: 2.2rem; font-weight: 800; color: #103B47;'>z<span style='color:#E26D00;'>ζ</span>lta</div>
            <div style='font-size: 0.65rem; color: #5A7B84; letter-spacing: 1.5px; font-weight: 700;'>YOUR INVESTMENTS SECOND BRAIN</div>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("**Profil d'Analyse AI**")
    profile_mode = st.radio(
        "Niveau d'explication :",
        ["Ingenieur Tech (Simple / Direct)", "Audit Financier & Juridique Pro"]
    )

    st.markdown("---")
    st.markdown("**Actions BVC Suivies**")
    selected_stocks = st.multiselect(
        "Portefeuille :",
        ["Attijariwafa Bank", "Maroc Telecom", "Marsa Morocco", "TGCC", "Label Vie", "Douja Prom Addoha"],
        default=["Attijariwafa Bank", "Maroc Telecom", "Marsa Morocco"]
    )

    st.markdown("---")
    model_name = st.text_input("Modele Ollama Local", value="gemma3:4b")
    st.caption("Donnees 100% privees sur cet ordinateur")

# Preparation du prompt selon le profil
if "Ingenieur Tech" in profile_mode:
    persona_instruction = "\n\nCONTEXTE: L'utilisateur est un ingenieur tech sans culture financiere. Explique les concepts boursiers avec des analogies du monde du logiciel et du dev (ex: risque de liquidite = rate limit API). Langage simple, ultra-direct, aucun emoji."
else:
    persona_instruction = "\n\nCONTEXTE: L'utilisateur souhaite une analyse financiere et juridique detaillee (ratios PER, Yield, EBITDA, etude des clauses d'engagements). Sois rigoureux, technique et precis."

# 4. En-tête Principal & Logo zZlta
col_brand, col_status = st.columns([3, 1])

with col_brand:
    st.markdown("""
        <div class="brand-header">
            <div style="display: flex; align-items: center; gap: 18px;">
                <svg width="60" height="60" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M50 15C35 15 25 25 25 40C20 42 15 48 15 55C15 65 22 72 32 73C35 80 42 85 50 85C58 85 65 80 68 73C78 72 85 65 85 55C85 48 80 42 75 40C75 25 65 15 50 15Z" fill="#103B47"/>
                    <path d="M22 62L40 45L52 55L78 25" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M68 25H78V35" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <div>
                    <div class="brand-logo-text">z<span class="brand-zeta-symbol">ζ</span>lta</div>
                    <div class="brand-tagline">YOUR INVESTMENTS SECOND BRAIN</div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

with col_status:
    st.markdown("""
        <div style="text-align: right; padding-top: 5px;">
            <span style="background-color: #103B47; color: #FFFFFF; padding: 6px 12px; border-radius: 4px; font-size: 0.75rem; font-weight: 700;">GEMMA 3 LOCAL</span>
            <div style="font-size: 0.75rem; color: #5A7B84; margin-top: 6px; font-weight: 600;">Confidentialite Garantie</div>
        </div>
    """, unsafe_allow_html=True)

# 5. Bandeau de Metriques BVC en Direct
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.markdown('<div class="kpi-card"><div class="kpi-title">Indice MASI (BVC)</div><div class="kpi-value">13,420.50 MAD</div></div>', unsafe_allow_html=True)
with kpi2:
    st.markdown('<div class="kpi-card"><div class="kpi-title">Volume du Jour</div><div class="kpi-value">142.8 M MAD</div></div>', unsafe_allow_html=True)
with kpi3:
    st.markdown('<div class="kpi-card"><div class="kpi-title">Tendance Globale</div><div class="kpi-value" style="color: #059669;">+0.45%</div></div>', unsafe_allow_html=True)
with kpi4:
    st.markdown('<div class="kpi-card"><div class="kpi-title">Niveau de Risque</div><div class="kpi-value" style="color: #E26D00;">Modere</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Banner Espace Prive
st.markdown("""
    <div class="workspace-banner">
        <div><strong>Espace d'Analyse Prive :</strong> Les conversations et documents sont traites localement sur votre processeur. Aucun transfert cloud.</div>
        <div style="font-size: 0.75rem; font-weight: 700; color: #E26D00; text-transform: uppercase;">Mode Hors-Ligne</div>
    </div>
""", unsafe_allow_html=True)

# 6. Onglets d'Interactions
tab_chat, tab_simulator, tab_pdf, tab_signals = st.tabs([
    "Assistant zZlta", 
    "Simulateur de Scenarios (BVC)",
    "Audit PDF & Risques Legaux", 
    "Flux d'Information BVC"
])

# ==========================================
# TAB 1: Chatbot Principal
# ==========================================
with tab_chat:
    st.subheader("Discussion & Explications Financieres")
    
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Bonjour. Je suis zZlta, votre second cerveau d'investissement local. Je peux vous aider a decoder la Bourse de Casablanca, analyser une action ou traduire du vocabulaire financier. Que souhaitez-vous analyser ?"}
        ]

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**Questions d'Analyse Rapide :**")
    q1, q2, q3 = st.columns(3)
    prompt_click = None
    if q1.button("Analyse Pire/Meilleur cas : Maroc Telecom"):
        prompt_click = "Analyse le pire des cas (worst case) et le meilleur des cas (best case) si j'investis dans Maroc Telecom."
    if q2.button("Expliquer PER et Dividend Yield"):
        prompt_click = "Explique-moi le PER et le Dividend Yield de maniere simple sans aucun jargon."
    if q3.button("Avertissements legaux BVC"):
        prompt_click = "Quels sont les principaux risques legaux et clauses d'avertissement a connaitre avant d'investir a la Bourse de Casablanca ?"

    user_input = st.chat_input("Posez votre question a zZlta...") or prompt_click

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Analyse locale en cours par zZlta..."):
                try:
                    full_system = SYSTEM_PROMPT + persona_instruction
                    formatted_messages = [{"role": "system", "content": full_system}] + st.session_state.messages
                    
                    response = ollama.chat(
                        model=model_name,
                        messages=formatted_messages,
                        options={"think": False}
                    )
                    reply = response["message"]["content"]
                    st.markdown(reply)
                    st.session_state.messages.append({"role": "assistant", "content": reply})
                except Exception as e:
                    st.error(f"Erreur de connexion au modele local : {str(e)}")

# ==========================================
# TAB 2: Simulateur Pire/Meilleur Cas
# ==========================================
with tab_simulator:
    st.subheader("Simulateur d'Investissement & Analyse de Risque")
    st.caption("Evaluez l'impact financier de votre investissement selon differents scenarios de marche.")
    
    col_sim1, col_sim2 = st.columns(2)
    with col_sim1:
        sim_stock = st.selectbox("Selectionner l'action :", selected_stocks)
        sim_amount = st.number_input("Montant d'investissement (MAD) :", min_value=1000, value=10000, step=1000)
    
    with col_sim2:
        sim_horizon = st.selectbox("Horizon de placement :", ["Court terme (1 à 6 mois)", "Moyen terme (1 à 3 ans)", "Long terme (5 ans et +)"])
        run_sim = st.button("Lancer la Simulation de Scenarios")

    if run_sim:
        with st.spinner("Generation des scenarios pire/meilleur cas..."):
            try:
                sim_prompt = f"Effectue une analyse financiere de scenario pour un investissement de {sim_amount} MAD dans l'action {sim_stock} sur un horizon {sim_horizon}.\nPresente le resultat sous forme de deux sections tres nettes:\n1. Pire des cas (Worst Case): Pertes potentielles, facteurs de risque et causes.\n2. Meilleur des cas (Best Case): Gains potentiels, catalyseurs de hausse.\n3. Recommandation de prudence."
                
                response = ollama.chat(
                    model=model_name,
                    messages=[{"role": "user", "content": sim_prompt + persona_instruction}],
                    options={"think": False}
                )
                st.markdown("---")
                st.markdown(response["message"]["content"])
            except Exception as e:
                st.error(f"Erreur de simulation : {str(e)}")

# ==========================================
# TAB 3: Audit PDF & Risques Légaux
# ==========================================
with tab_pdf:
    st.subheader("Audit Prive de Documents Financiers")
    st.caption("Deposez un prospectus d'emission AMMC, un rapport annuel ou un contrat bancaire.")

    uploaded_file = st.file_uploader("Televerser un fichier PDF", type=["pdf"])

    if uploaded_file is not None:
        pdf_reader = PdfReader(uploaded_file)
        extracted_text = ""
        for page in pdf_reader.pages:
            extracted_text += page.extract_text() or ""

        st.success(f"Document importe avec succes : {uploaded_file.name} ({len(extracted_text)} caracteres extraits)")

        if st.button("Executer l'Audit des Clauses de Risque"):
            with st.spinner("Analyse et extraction des clauses juridiques par zZlta..."):
                try:
                    analysis_prompt = DOC_ANALYSIS_PROMPT + persona_instruction + "\n\nTEXTE DU DOCUMENT:\n" + extracted_text[:4000]
                    response = ollama.chat(
                        model=model_name,
                        messages=[{"role": "user", "content": analysis_prompt}],
                        options={"think": False}
                    )
                    st.markdown("### Rapport d'Audit Juridique & Financier")
                    st.write(response["message"]["content"])
                except Exception as e:
                    st.error(f"Erreur d'analyse : {str(e)}")

# ==========================================
# TAB 4: Flux d'Information BVC
# ==========================================
with tab_signals:
    st.subheader("Suivi des Valeurs & Alertes")
    
    for stock in selected_stocks:
        with st.expander(f"Actualites & Signaux : {stock}", expanded=True):
            if "Attijariwafa" in stock:
                st.markdown("**COMMUNIQUE AMMC** : Validation de la notice d'information pour l'emission d'un emprunt obligataire subordonne.")
                st.caption("Bourse de Casablanca • Commande officielle")
            elif "Telecom" in stock:
                st.markdown("**REGULATION** : Evaluation de la decision de l'ANRT et impact sur la distribution des dividendes.")
                st.caption("Presse Financiere BVC")
            elif "Marsa" in stock:
                st.markdown("**CROISSANCE** : Progression de +14% des volumes de conteneurs traites au port de Casablanca.")
                st.caption("Rapport d'activite BVC")
            else:
                st.markdown(f"**SUIVI** : Stabilite des cours et des volumes d'echange sur la valeur {stock}.")
                st.caption("Flux Marche")