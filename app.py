import streamlit as st
import numpy as np

st.set_page_config(page_title="Dimensionamento Gru Alusic V2", layout="wide")

st.title("🏗️ Calcolo e Dimensionamento Gru a Bandiera (Alusic)")
st.markdown("""
Questo applicativo permette di dimensionare una gru a bandiera leggera utilizzando i profili strutturali e le vie di corsa del catalogo **Alusic**.
Il database integra le principali linee prodotto (**AC, BH, IM, MC, KS**) con i codici articolo ufficiali.
""")

# DATABASE ESTESO PROFILI ALUSIC (AC, BH, IM, MC, KS)
# Unità: Ix, Iy in cm4 | Wx, Wy in cm3 | Area in mm2 | peso in kg/m
PROFILI_ALUSIC = {
    # --- LINEA AC / BH / IM (Profili Standard e Leggeri) ---
    "084.101.001 - AC 20x20 Standard": {"Ix": 0.72, "Iy": 0.72, "Wx": 0.72, "Wy": 0.72, "Area": 162.0, "peso": 0.44},
    "084.101.005 - BH 30x30 Standard": {"Ix": 2.87, "Iy": 2.87, "Wx": 1.91, "Wy": 1.91, "Area": 322.0, "peso": 0.87},
    "084.101.008 - IM 40x40 Standard": {"Ix": 9.12, "Iy": 9.12, "Wx": 4.56, "Wy": 4.56, "Area": 585.0, "peso": 1.58},
    "084.101.011 - IM 40x80 Standard": {"Ix": 68.40, "Iy": 18.20, "Wx": 17.10, "Wy": 9.10, "Area": 1052.0, "peso": 2.84},
    
    # --- LINEA MC / SERIE PESANTE (Cava 8 / 10 - Ottimi per Piantoni e Bracci strutturali) ---
    "084.101.012 - MC 45x45 Pesante (Cava 8)": {"Ix": 13.25, "Iy": 13.25, "Wx": 5.88, "Wy": 5.88, "Area": 721.0, "peso": 1.95},
    "084.101.015 - MC 45x60 Pesante (Cava 8)": {"Ix": 25.43, "Iy": 14.99, "Wx": 8.48, "Wy": 6.66, "Area": 750.0, "peso": 2.04},
    "084.101.018 - MC 45x90 Pesante (Cava 8)": {"Ix": 83.10, "Iy": 23.30, "Wx": 18.46, "Wy": 10.35, "Area": 1284.0, "peso": 3.47},
    "084.101.020 - MC 45x180 Extra-Pesante": {"Ix": 684.30, "Iy": 49.80, "Wx": 76.03, "Wy": 22.13, "Area": 2840.0, "peso": 7.67},
    "084.101.023 - MC 90x90 Pesante (Cava 8)": {"Ix": 170.58, "Iy": 170.80, "Wx": 37.90, "Wy": 37.90, "Area": 2081.0, "peso": 5.62},
    "084.101.025 - MC 90x135 Pesante (Cava 8)": {"Ix": 410.20, "Iy": 195.40, "Wx": 60.70, "Wy": 43.40, "Area": 3620.0, "peso": 9.80},
    "084.101.026 - MC 90x180 Pesante (Cava 8)": {"Ix": 1102.00, "Iy": 294.80, "Wx": 122.45, "Wy": 65.51, "Area": 3677.0, "peso": 9.93},
    
    # --- LINEA KS (Movimentazione Carichi e Vie di Corsa) ---
    "084.301.002 - KS Canalina Guida Carrello 45x61": {"Ix": 42.10, "Iy": 26.40, "Wx": 12.80, "Wy": 11.73, "Area": 1110.0, "peso": 3.00},
    "084.301.010 - KS Profilo Carroponte Alto 90x120": {"Ix": 385.00, "Iy": 210.00, "Wx": 58.50, "Wy": 46.60, "Area": 2950.0, "peso": 7.96},
    "084.301.015 - KS Profilo Rinforzato Via di Corsa 90x200": {"Ix": 1580.00, "Iy": 410.00, "Wx": 158.00, "Wy": 91.10, "Area": 4810.0, "peso": 12.98}
}

# Configurazione Layout di Input
col1, col2 = st.columns(2)

with col1:
    st.header("1. Configurazione della Gru")
    tipo_struttura = st.selectbox("Seleziona la tipologia costruttiva", ["Fissaggio a Muro (Solo braccio)", "Fissaggio a Colonna (Braccio + Piantone)"])
    
    P = st.number_input("Portata utile in punta (kg)", min_value=2, max_value=1000, value=50, step=5)
    P_p = st.number_input("Peso del paranco / carrello (kg)", min_value=0, max_value=150, value=10, step=1)
    L = st.number_input("Sbraccio utile del braccio L (metri)", min_value=0.3, max_value=8.0, value=2.0, step=0.1)
    
    if tipo_struttura == "Fissaggio a Colonna (Braccio + Piantone)":
        H = st.number_input("Altezza del piantone H (metri)", min_value=1.0, max_value=6.0, value=2.5, step=0.1)
    else:
        H = 0.0 # Non rilevante per fissaggio a muro

    gamma_d = st.number_input("Coefficiente dinamico di sicurezza", min_value=1.0, max_value=2.0, value=1.4, step=0.05)
    limite_freccia = st.selectbox("Limite freccia ammissibile (Flessione)", ["L/300", "L/400", "L/500"], index=0)

with col2:
    st.header("2. Selezione Componenti Alusic")
    profilo_braccio_nome = st.selectbox("Seleziona il profilo per il BRACCIO", list(PROFILI_ALUSIC.keys()), index=9) # Default 90x135
    
    if tipo_struttura == "Fissaggio a Colonna (Braccio + Piantone)":
        profilo_piantone_nome = st.selectbox("Seleziona il profilo per il PIANTONE", list(PROFILI_ALUSIC.keys()), index=10) # Default 90x180
        tipo_fissaggio = st.radio("Tipo di ancoraggio della colonna", ["A Pavimento (Tassellato)", "A Terra (Su plinto in calcestruzzo)"])
    else:
        st.info("ℹ️ Fissaggio a Muro selezionato. Il calcolo verificherà le reazioni sulla staffa a parete.")

# Costanti materiale (Alluminio Alusic EN AW-6060 T6)
E = 70000  # MPa (N/mm2)
sigma_amm = 90.0  # MPa

# Estrazione dati
b_data = PROFILI_ALUSIC[profilo_braccio_nome]

# Conversioni unità metriche -> meccaniche (N, mm)
F_carico = ((P * gamma_d) + P_p) * 9.81  
L_mm = L * 1000
q_braccio = (b_data["peso"] * 9.81) / 1000  

# ==================== VERIFICA BRACCIO ====================
st.header("📊 Verifiche Meccaniche: BRACCIO")

M_max_braccio = (F_carico * L_mm) + ((q_braccio * (L_mm**2)) / 2) 
W_x_b = b_data["Wx"] * 1000 
sigma_f_b = M_max_braccio / W_x_b

I_x_b = b_data["Ix"] * 10000 
freccia_calc = (F_carico * (L_mm**3)) / (3 * E * I_x_b) + (q_braccio * (L_mm**4)) / (8 * E * I_x_b)

divisore_freccia = int(limite_freccia.split("/")[1])
freccia_amm = L_mm / divisore_freccia

cb1, cb2 = st.columns(2)
with cb1:
    st.metric("Tensione di flessione max (σ)", f"{sigma_f_b:.2f} MPa")
    if sigma_f_b <= sigma_amm:
        st.success(f"✅ VERIFICATO A RESISTENZA (<= {sigma_amm} MPa)")
    else:
        st.error(f"❌ SOVRACCARICO! Scegliere un profilo Alusic con Wx maggiore.")

with cb2:
    st.metric("Freccia in punta calcolata", f"{freccia_calc:.2f} mm", delta=f"Limite: {freccia_amm:.2f} mm", delta_color="inverse")
    if freccia_calc <= freccia_amm:
        st.success("✅ VERIFICATO A FRECCIA (L'alluminio non flette eccessivamente)")
    else:
        st.error("❌ FRECCIA ECCESSIVA! Il carrello potrebbe muoversi da solo. Usare un profilo più alto (linea MC/KS).")


# ==================== LOGICA CONDIZIONALE VETTORI DI CALCOLO ====================
if tipo_struttura == "Fissaggio a Colonna (Braccio + Piantone)":
    st.header("📊 Verifiche Meccaniche: PIANTONE")
    p_data = PROFILI_ALUSIC[profilo_piantone_nome]
    
    P_colonna_tot = (p_data["peso"] * H) * 9.81 
    N_tot = F_carico + (q_braccio * L_mm) + P_colonna_tot 
    M_b = M_max_braccio 

    Area_p = p_data["Area"] 
    W_x_p = p_data["Wx"] * 1000 

    sigma_tot_p = (N_tot / Area_p) + (M_b / W_x_p)

    cp1, cp2 = st.columns(2)
    with cp1:
        st.metric("Tensione combinata pressoflessione", f"{sigma_tot_p:.2f} MPa")
        if sigma_tot_p <= sigma_amm:
            st.success(f"✅ PIANTONE VERIFICATO (<= {sigma_amm} MPa)")
        else:
            st.error("❌ PIANTONE NON VERIFICATO. Incrementare la sezione della colonna.")
            
    with cp2:
        st.metric("Momento flettente alla base (Mb)", f"{M_b / 1e6:.3f} kNm")
        st.info(f"Sforzo normale verticale (N): {N_tot:.1f} N")

    st.subheader("🔩 Analisi di Fondazione e Ancoraggi")
    if "Pavimento" in tipo_fissaggio:
        d_anchor = 250 
        T_max_tassello = (M_b / (2 * d_anchor)) - (N_tot / 4)
        st.metric("Trazione max stimata sul tassello di base", f"{max(0.0, T_max_tassello / 1000):.2f} kN")
    else:
        Volume_min = (M_b * 1.5) / (24000 * 0.5) / 1e6 
        st.write(f"Volume minimo raccomandato del blocco in calcestruzzo: **{max(0.1, Volume_min):.3f} m³**")

else:
    # ==================== CASO: FISSAGGIO A MURO ====================
    st.header("🧱 Verifica Ancoraggi: CONTROPIASTRA A MURO")
    st.markdown("""
    Nel fissaggio a parete, il momento flettente generato dal braccio si traduce in una **coppia di forze di trazione** sui tasselli superiori e uno **sforzo di taglio** verticale dovuto al peso complessivo della gru.
    """)
    
    # Ipotizziamo una piastra standard a muro con interasse verticale utile tra i bulloni superiori e inferiori pari a h_piastra
    h_piastra = st.number_input("Interasse verticale dei tasselli a muro (mm)", min_value=100, max_value=600, value=300, step=50)
    num_tasselli_trazione = st.slider("Numero di tasselli superiori soggetti a trazione", min_value=1, max_value=4, value=2)
    
    # Taglio Totale alla parete (Forza peso verticale)
    V_taglio_tot = F_carico + (q_braccio * L_mm)
    
    # Forza di trazione indotta dal Momento Ribaltante
    # M = T * h_piastra -> T = M / h_piastra
    Trazione_totale_staffe = M_max_braccio / h_piastra
    Trazione_singolo_bullone = Trazione_totale_staffe / num_tasselli_trazione
    Taglio_singolo_bullone = V_taglio_tot / (num_tasselli_trazione * 2) # Assumendo 4 bulloni totali sulla piastra
    
    cm1, cm2 = st.columns(2)
    with cm1:
        st.metric("Trazione di strappo su singolo tassello sup.", f"{Trazione_singolo_bullone / 1000:.2f} kN")
        st.caption("Verificare sui manuali tecnici (es. Fischer/Hilti) l'idoneità del tassello chimico/meccanico su mattoni o calcestruzzo per questo tiro.")
    with cm2:
        st.metric("Taglio verticale su singolo tassello", f"{Taglio_singolo_bullone / 1000:.2f} kN")
        st.caption("Sforzo di scivolamento verticale agente sui perni.")

st.caption("Nota: Questo software esegue calcoli basati su formule analitiche di Scienza delle Costruzioni. Non sostituisce una modellazione FEM di dettaglio o la firma di un ingegnere abilitato.")
