"""
🏥 DASHBOARD DE SURVEILLANCE TEMPS RÉEL - PITIÉ-SALPÊTRIÈRE
Application Streamlit pour monitorer l'hôpital au jour le jour
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import os

# === CONFIGURATION PAGE ===
st.set_page_config(
    page_title="Pitié-Salpêtrière | Dashboard Temps Réel",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# === STYLES ===
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .alert-critical { background-color: #fee; border-left: 4px solid #f44; }
    .alert-warning { background-color: #fef3cd; border-left: 4px solid #ff9800; }
    .alert-ok { background-color: #e8f5e9; border-left: 4px solid #4caf50; }
    </style>
""", unsafe_allow_html=True)

# === CHARGEMENT DES DONNÉES ===
@st.cache_data
def load_dashboard_data():
    """Charger les données du dashboard"""
    data = {}
    
    # Données quotidiennes d'hospitalisations
    if os.path.exists('data_logiciel/pitie_donnees_quotidiennes.csv'):
        data['daily'] = pd.read_csv('data_logiciel/pitie_donnees_quotidiennes.csv')
        data['daily']['Date'] = pd.to_datetime(data['daily']['Date'])
    
    # Données de personnel
    if os.path.exists('data_logiciel/pitie_personnel_quotidien.csv'):
        data['personnel'] = pd.read_csv('data_logiciel/pitie_personnel_quotidien.csv')
        data['personnel']['Date'] = pd.to_datetime(data['personnel']['Date'])
    
    # Données résumées quotidiennes
    if os.path.exists('data_logiciel/pitie_donnees_quotidiennes_resumees.csv'):
        data['daily_resumee'] = pd.read_csv('data_logiciel/pitie_donnees_quotidiennes_resumees.csv')
        data['daily_resumee']['Date'] = pd.to_datetime(data['daily_resumee']['Date'])
    
    return data

# Charger les données
data = load_dashboard_data()

if not data or 'daily' not in data:
    st.error("❌ Les données du dashboard ne sont pas disponibles")
    st.write("Veuillez exécuter: `python3 generate_daily_data.py` et `python3 generate_personnel_data.py`")
    st.stop()

# === RÉCUPÉRER LES DONNÉES ===
daily = data['daily']
personnel = data.get('personnel')
daily_resumee = data.get('daily_resumee')

# Obtenir la date la plus récente
today = daily['Date'].max()
yesterday = today - timedelta(days=1)

# === EN-TÊTE ===
st.markdown("# 🏥 PITIÉ-SALPÊTRIÈRE - SURVEILLANCE TEMPS RÉEL")
st.markdown(f"**Date actuelle**: {today.strftime('%A %d %B %Y')} | **Mise à jour**: {datetime.now().strftime('%H:%M:%S')}")

# === SIDEBAR - FILTRES ===
st.sidebar.markdown("## 🎯 Filtres")

# Sélection de la date
date_range = st.sidebar.date_input(
    "Sélectionnez la plage de dates:",
    value=(today - timedelta(days=30), today),
    min_value=daily['Date'].min(),
    max_value=daily['Date'].max(),
    key="date_range"
)

if len(date_range) == 2:
    start_date, end_date = date_range[0], date_range[1]
    daily_filtered = daily[(daily['Date'] >= pd.to_datetime(start_date)) & 
                           (daily['Date'] <= pd.to_datetime(end_date))]
else:
    daily_filtered = daily

# Sélection des disciplines
all_disciplines = daily['Discipline'].unique()
selected_disciplines = st.sidebar.multiselect(
    "Disciplines à afficher:",
    all_disciplines,
    default=list(all_disciplines)
)

if selected_disciplines:
    daily_filtered = daily_filtered[daily_filtered['Discipline'].isin(selected_disciplines)]

# === ONGLETS PRINCIPAUX ===
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Vue d'ensemble",
    "🏥 Par Service",
    "👨‍⚕️ Personnel",
    "📈 Trends"
])

# ==================== TAB 1: VUE D'ENSEMBLE ====================
with tab1:
    st.header("📊 Vue d'ensemble - Pitié-Salpêtrière")
    
    # Données du jour
    today_data = daily[daily['Date'] == today]
    
    # MÉTRIQUES GLOBALES
    st.subheader("🔢 Indicateurs Clés (Jour: {})".format(today.strftime('%d/%m/%Y')))
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    total_entrees = today_data['Entrees'].sum()
    total_sorties = today_data['Sorties'].sum()
    total_occupes = today_data['Lits_occupes'].sum()
    total_lits = today_data['Lits_total'].sum()
    taux_occupation = (total_occupes / total_lits * 100) if total_lits > 0 else 0
    
    with col1:
        st.metric(
            "📥 Entrées",
            f"{int(total_entrees)}",
            delta=f"+{int(total_entrees - yesterday_data['Entrees'].sum() if (yesterday_data := daily[daily['Date'] == yesterday]).shape[0] > 0 else 0)}"
        )
    
    with col2:
        st.metric(
            "📤 Sorties",
            f"{int(total_sorties)}",
            delta=f"{int(total_sorties - yesterday_data['Sorties'].sum() if (yesterday_data := daily[daily['Date'] == yesterday]).shape[0] > 0 else 0)}"
        )
    
    with col3:
        st.metric(
            "🛏️ Occupés",
            f"{int(total_occupes)}/{int(total_lits)}",
        )
    
    with col4:
        # Alerter si occupation trop haute
        if taux_occupation > 95:
            color = "🔴"
        elif taux_occupation > 85:
            color = "🟠"
        else:
            color = "🟢"
        
        st.metric(
            "📈 Occupation",
            f"{taux_occupation:.1f}%",
            delta=f"{color}",
            delta_color="inverse" if taux_occupation > 90 else "normal"
        )
    
    with col5:
        if personnel is not None:
            personnel_today = personnel[personnel['Date'] == today]
            avg_personnel_dispo = personnel_today['Taux_global_dispo_%'].mean()
            st.metric(
                "👥 Personnel",
                f"{avg_personnel_dispo:.1f}%",
                delta="Disponible"
            )
        else:
            st.metric("👥 Personnel", "N/A")
    
    # GRAPHIQUES D'OCCUPATION
    st.subheader("📊 Graphiques")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Taux d'occupation par discipline (aujourd'hui)**")
        
        today_by_discipline = daily[daily['Date'] == today].sort_values('Taux_occupation_%', ascending=True)
        
        fig = px.bar(
            today_by_discipline,
            x='Taux_occupation_%',
            y='Discipline',
            orientation='h',
            color='Taux_occupation_%',
            color_continuous_scale=['green', 'orange', 'red'],
            range_color=[0, 100],
            height=400
        )
        fig.update_layout(template='plotly_white', showlegend=False, xaxis_title='Taux %')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.write("**Entrées vs Sorties (7 derniers jours)**")
        
        last_7days = daily_filtered.groupby('Date')[['Entrees', 'Sorties']].sum().reset_index()
        last_7days = last_7days.tail(7)
        
        fig = go.Figure()
        fig.add_trace(go.Bar(x=last_7days['Date'], y=last_7days['Entrees'], name='Entrées', marker_color='green'))
        fig.add_trace(go.Bar(x=last_7days['Date'], y=last_7days['Sorties'], name='Sorties', marker_color='red'))
        fig.update_layout(barmode='group', height=400, template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)

# ==================== TAB 2: PAR SERVICE ====================
with tab2:
    st.header("🏥 Détails par Service")
    
    # Sélectionner un service
    service_selected = st.selectbox(
        "Sélectionnez un service:",
        all_disciplines
    )
    
    service_data = daily[daily['Discipline'] == service_selected].sort_values('Date')
    service_today = service_data[service_data['Date'] == today]
    
    if len(service_today) > 0:
        row = service_today.iloc[0]
        
        st.subheader(f"📊 {service_selected}")
        
        # Métriques du service
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("🛏️ Lits Total", int(row['Lits_total']))
        with col2:
            st.metric("📥 Entrées", int(row['Entrees']))
        with col3:
            st.metric("📤 Sorties", int(row['Sorties']))
        with col4:
            st.metric("👥 Occupés", int(row['Lits_occupes']))
        with col5:
            st.metric("📈 Taux", f"{row['Taux_occupation_%']:.1f}%")
        
        # Graphique d'évolution
        st.subheader("📈 Évolution de l'Occupation (30 jours)")
        
        service_last30 = service_data.tail(30)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=service_last30['Date'],
            y=service_last30['Taux_occupation_%'],
            mode='lines+markers',
            name='Taux Occupation',
            line=dict(color='#1f77b4', width=3),
            fill='tozeroy'
        ))
        fig.add_hline(y=85, line_dash="dash", line_color="orange", annotation_text="Alerte (85%)")
        fig.add_hline(y=95, line_dash="dash", line_color="red", annotation_text="Critique (95%)")
        fig.update_layout(height=400, template='plotly_white', hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
        
        # Tableau détaillé
        st.subheader("📋 Historique Récent")
        
        display_cols = ['Date', 'Entrees', 'Sorties', 'Lits_occupes', 'Lits_disponibles', 'Taux_occupation_%']
        display_data = service_last30[display_cols].copy()
        display_data['Date'] = display_data['Date'].dt.strftime('%d/%m/%Y')
        display_data.columns = ['Date', 'Entrées', 'Sorties', 'Occupés', 'Disponibles', 'Taux %']
        
        st.dataframe(display_data, use_container_width=True, hide_index=True)

# ==================== TAB 3: PERSONNEL ====================
with tab3:
    st.header("👨‍⚕️ Disponibilité Personnel")
    
    if personnel is not None:
        st.subheader("📊 Disponibilité Aujourd'hui")
        
        personnel_today = personnel[personnel['Date'] == today]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            avg_med = personnel_today['Medecins_dispo_%'].mean()
            st.metric("👨‍⚕️ Médecins", f"{avg_med:.1f}%", delta="Disponible")
        
        with col2:
            avg_inf = personnel_today['Infirmiers_dispo_%'].mean()
            st.metric("👩‍⚕️ Infirmiers", f"{avg_inf:.1f}%", delta="Disponible")
        
        with col3:
            avg_aides = personnel_today['Aides_dispo_%'].mean()
            st.metric("🩺 Aides-soignants", f"{avg_aides:.1f}%", delta="Disponible")
        
        with col4:
            avg_global = personnel_today['Taux_global_dispo_%'].mean()
            st.metric("📊 Global", f"{avg_global:.1f}%", delta="Disponible")
        
        # Graphique par discipline
        st.subheader("📊 Disponibilité par Service (Aujourd'hui)")
        
        fig = px.bar(
            personnel_today.sort_values('Taux_global_dispo_%', ascending=True),
            x='Taux_global_dispo_%',
            y='Discipline',
            orientation='h',
            color='Taux_global_dispo_%',
            color_continuous_scale=['red', 'orange', 'green'],
            range_color=[0, 100],
            height=400
        )
        fig.update_layout(template='plotly_white', showlegend=False, xaxis_title='Disponibilité %')
        st.plotly_chart(fig, use_container_width=True)
        
        # Évolution personnel
        st.subheader("📈 Tendance Disponibilité (30 jours)")
        
        personnel_30 = personnel[personnel['Date'] >= today - timedelta(days=30)]
        personnel_daily_avg = personnel_30.groupby('Date').agg({
            'Medecins_dispo_%': 'mean',
            'Infirmiers_dispo_%': 'mean',
            'Aides_dispo_%': 'mean',
            'Taux_global_dispo_%': 'mean'
        }).reset_index()
        
        fig = px.line(
            personnel_daily_avg,
            x='Date',
            y=['Medecins_dispo_%', 'Infirmiers_dispo_%', 'Aides_dispo_%'],
            title='Disponibilité Personnel - Tendance',
            labels={'value': 'Disponibilité %', 'variable': 'Personnel'},
            height=400
        )
        fig.update_layout(template='plotly_white', hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Données de personnel non disponibles")

# ==================== TAB 4: TRENDS ====================
with tab4:
    st.header("📈 Tendances et Analyses")
    
    # Sélecteur de période
    period = st.selectbox(
        "Période d'analyse:",
        ["7 jours", "30 jours", "3 mois", "Année"]
    )
    
    if period == "7 jours":
        data_to_plot = daily_filtered.tail(7)
    elif period == "30 jours":
        data_to_plot = daily_filtered.tail(30)
    elif period == "3 mois":
        data_to_plot = daily_filtered.tail(90)
    else:
        data_to_plot = daily_filtered
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Entrées totales par jour**")
        
        daily_total_entrees = data_to_plot.groupby('Date')['Entrees'].sum().reset_index()
        
        fig = px.area(
            daily_total_entrees,
            x='Date',
            y='Entrees',
            title='Flux d\'Entrées',
            height=400
        )
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.write("**Taux occupation moyen par discipline**")
        
        discipline_avg = data_to_plot.groupby('Discipline')['Taux_occupation_%'].mean().sort_values(ascending=False)
        
        fig = px.bar(
            x=discipline_avg.values,
            y=discipline_avg.index,
            orientation='h',
            color=discipline_avg.values,
            color_continuous_scale=['green', 'orange', 'red'],
            range_color=[0, 100],
            height=400
        )
        fig.update_layout(template='plotly_white', showlegend=False, xaxis_title='Taux %')
        st.plotly_chart(fig, use_container_width=True)
    
    # Heatmap d'occupation par jour/discipline
    st.subheader("🔥 Heatmap Occupation par Jour et Service")
    
    heatmap_data = data_to_plot.pivot_table(
        values='Taux_occupation_%',
        index='Discipline',
        columns='Date',
        aggfunc='mean'
    )
    
    fig = px.imshow(
        heatmap_data,
        color_continuous_scale='RdYlGn_r',
        aspect='auto',
        height=400,
        zmin=0,
        zmax=100
    )
    fig.update_layout(title='Taux d\'occupation par Service et Date')
    st.plotly_chart(fig, use_container_width=True)

# === FOOTER ===
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; font-size: 12px;'>
🏥 Pitié-Salpêtrière | Dashboard Surveillance Temps Réel | Données simulées pour démonstration
</div>
""", unsafe_allow_html=True)
