import streamlit as st
import numpy as np

st.set_page_config(page_title="Dimensionamento Gru Alusic", layout="wide")

st.title("🏗️ Calcolo e Dimensionamento Gru a Bandiera (Alusic)")
st.markdown("""
Questo applicativo permette di dimensionare il braccio e il piantone di una gru a bandiera leggera utilizzando i profili in alluminio del catalogo **Alusic**.
Il database integra i codici articolo ufficiali e le relative proprietà geometriche strutturali.
""")

# DATABASE ESPANSO PROFILI STRUTTURALI ALUSIC
# Ix, Iy in cm4 | Wx, Wy in cm3 | Area in mm2 | peso in kg/m
PROFILI_ALUSIC = {
    "084.101.012 - 45x45 Pesante (Cava 8)": {"Ix": 13.25, "Iy": 13.25, "Wx": 5.88, "Wy": 5.88, "Area": 721.0, "peso": 1.95},
    "084.101.015 - 45x60 Pesante (Cava 8)": {"Ix": 25.43, "Iy": 14.99, "Wx": 8.48, "Wy": 6.66, "Area": 750.0, "peso": 2.04},
    "084.101.018 - 45x90 Pesante (Cava 8)": {"Ix": 83.10, "Iy": 23.30, "Wx": 18.46, "Wy": 10.35, "Area": 1284.0, "peso": 3.47},
    "084.101.023 - 90x90 Pesante (Cava 8)": {"Ix": 170.58, "Iy": 170.80, "Wx": 37.90, "Wy": 37.90, "Area": 2081.0, "peso": 5.62},
    "084.101.025 - 90x135 Pesante (Cava 8)": {"Ix": 410.20, "Iy": 195.40, "Wx": 60.70, "Wy": 43.40, "Area": 3620.0, "peso": 9.80},
    "084.101.026 - 90x180 Pesante (Cava 8)": {"Ix": 1102.00, "Iy": 294.80, "Wx": 122.45, "Wy": 65.51, "Area": 3677.0, "peso": 9.93},
}

col1, col2 = st.columns(2)

with col1:
    st.header("1. Dati di Input (Carichi e Geometria)")
    P = st.number_input("Portata utile in punta (kg)", min_value=5, max_value=500, value=50, step=5)
    P_p = st.number_input("Peso del paranco / carrello (kg)", min_value=0, max_value=100, value=10, step=1)
    L = st.number_input("Sbraccio utile del braccio L (metri)", min_value=0.5, max_value=6.0, value=2.0, step=0.1)
    H = st.number_input("Altezza del piantone H (metri)", min_value=1.0, max_value=5.0, value=2.5, step=0.1)
    gamma_d = st.number_input("Coefficiente dinamico di sicurezza (gamma)", min_value=1.0, max_value=2.0, value=1.4, step=0.05)
    limite_freccia = st.selectbox("Limite freccia ammissibile", ["L/300", "L/400", "L/500"], index=0)

with col2:
    st.header("2. Selezione Componenti Alusic")
    profilo_braccio_nome = st.selectbox("Seleziona il profilo per il BRACCIO", list(PROFILI_ALUSIC.keys()), index=4)
    profilo_piantone_nome = st.selectbox("Seleziona il profilo per il PIANTONE", list(PROFILI_ALUSIC.keys()), index=3)
    tipo_fissaggio = st.radio("Tipo di Fissaggio alla base", ["A Pavimento (Tassellato su soletta)", "A Terra (Su fondazione/plinto dedicato)"])

# Costanti materiale (Alluminio EN AW-6060 T6)
E = 70000  # MPa (N/mm2)
sigma_amm = 90.0  # MPa (Valore prudenziale con coefficiente di sicurezza strutturale)

# Estrazione dati profili selezionati
b_data = PROFILI_ALUSIC[profilo_braccio_nome]
p_data = PROFILI_ALUSIC[profilo_piantone_nome]

# Conversioni in unità di misura coerenti per le formule (Newton e Millimetri)
F_carico = ((P * gamma_d) + P_p) * 9.81  # Forza concentrata totale in N
L_mm = L * 1000
H_mm = H * 1000
q_braccio = (b_data["peso"] * 9.81) / 1000  # Peso lineare del profilo braccio in N/mm

# --- COMPORTAMENTO MECCANICO DEL BRACCIO (Trave a sbalzo) ---
st.subheader("📊 Verifiche del Braccio")

# Momento flettente massimo all'incastro (Carico concentrato in punta + carico distribuito peso proprio)
M_max_braccio = (F_carico * L_mm) + ((q_braccio * (L_mm**2)) / 2) # N*mm
W_x_b = b_data["Wx"] * 1000 # Conversione da cm3 a mm3
sigma_f_b = M_max_braccio / W_x_b

# Calcolo della freccia elastica massima (Flessione verticale)
I_x_b = b_data["Ix"] * 10000 # Conversione da cm4 a mm4
freccia_calc = (F_carico * (L_mm**3)) / (3 * E * I_x_b) + (q_braccio * (L_mm**4)) / (8 * E * I_x_b)

divisore_freccia = int(limite_freccia.split("/")[1])
freccia_amm = L_mm / divisore_freccia

# Interfaccia grafica risultati braccio
c_b1, c_b2 = st.columns(2)
with c_b1:
    st.metric("Tensione di flessione max sul braccio", f"{sigma_f_b:.2f} MPa", help="Deve essere inferiore alla sigma ammissibile della lega")
    if sigma_f_b <= sigma_amm:
        st.success(f"✅ VERIFICATO A RESISTENZA (<= {sigma_amm} MPa)")
    else:
        st.error(f"❌ NON VERIFICATO A RESISTENZA (> {sigma_amm} MPa). Scegliere un profilo con Wx maggiore.")

with c_b2:
    st.metric("Freccia calcolata in punta", f"{freccia_calc:.2f} mm", delta=f"Limite ammissibile: {freccia_amm:.2f} mm", delta_color="inverse")
    if freccia_calc <= freccia_amm:
        st.success("✅ VERIFICATO A DEFORMAZIONE")
    else:
        st.error("❌ FRECCIA ECCESSIVA! Il paranco potrebbe scivolare. Scegliere un profilo più alto (Ix maggiore).")


# --- COMPORTAMENTO MECCANICO DEL PIANTONE (Pressoflessione alla base) ---
st.subheader("📊 Verifiche del Piantone (Colonna)")

P_colonna_tot = (p_data["peso"] * H) * 9.81 # Peso proprio totale della colonna in N
N_tot = F_carico + (q_braccio * L_mm) + P_colonna_tot # Forza assiale totale alla base
M_b = M_max_braccio # Il momento si trasferisce rigidamente alla base

Area_p = p_data["Area"] # Già in mm2 nel dizionario
W_x_p = p_data["Wx"] * 1000 # Conversione da cm3 a mm3

# Formula di Navier per la pressoflessione
sigma_tot_p = (N_tot / Area_p) + (M_b / W_x_p)

c_p1, c_p2 = st.columns(2)
with c_p1:
    st.metric("Tensione combinata massima alla base del piantone", f"{sigma_tot_p:.2f} MPa")
    if sigma_tot_p <= sigma_amm:
        st.success(f"✅ VERIFICATO A PRESSOFLESSIONE (<= {sigma_amm} MPa)")
    else:
        st.error("❌ COLONNA SOVRACCARICA! Scegliere un codice Alusic con sezione più robusta.")

with c_p2:
    st.metric("Momento Ribaltante alla base (Mb)", f"{M_b / 1e6:.3f} kNm")
    st.info(f"Sforzo Normale di Compressione (N): {N_tot:.1f} N")


# --- MECCANICA DI ANCORAGGIO / FISSAGGIO ---
st.subheader("🔩 Analisi delle Reazioni del Vincolo")
if "Pavimento" in tipo_fissaggio:
    st.markdown("**Raccomandazione Alusic per Piastra a Pavimento:**")
    st.write("Verificare accuratamente lo spessore della soletta industriale. Si consiglia l'uso di ancoranti chimici certificati.")
    d_anchor = 200 # mm interasse geometrico ipotetico tra i tasselli della piastra
    T_max_tassello = (M_b / (2 * d_anchor)) - (N_tot / 4)
    st.metric("Trazione stimata sul singolo tassello più sollecitato", f"{T_max_tassello / 1000:.2f} kN")
else:
    st.markdown("**Dimensionamento di massima del Plinto di Fondazione:**")
    # Calcolo semplificato del volume per garantire un fattore di stabilità pari a 1.5 contro il ribaltamento
    Volume_min = (M_b * 1.5) / (24000 * 0.5) / 1e6 
    st.write(f"Volume minimo consigliato dello scavo/plinto in calcestruzzo: **{max(0.1, Volume_min):.3f} m³**")

st.caption("Nota bene: Questo script esegue un calcolo preliminare secondo scienza delle costruzioni. Per la produzione in officina e l'installazione è obbligatorio sottoporre il report a firma di un ingegnere strutturista.")