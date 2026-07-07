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
    
    P = st.number_input("Port
