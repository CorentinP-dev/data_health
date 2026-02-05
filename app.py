"""
🏥 Outil de Gestion Hospitalière - Pitié-Salpêtrière
Application Streamlit pour le suivi et l'analyse des flux hospitaliers
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import os
import matplotlib.pyplot as plt
import seaborn as sns

# Configuration de la page
st.set_page_config(
    page_title="Pitié-Salpêtrière | Tableau de Bord",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Charger les données
@st.cache_data
def load_data():
    """Charger tous les datasets"""
    data = {}
    
    # Flow Urgences OSCOUR (région Île-de-France)
    flow_path = 'data_logiciel/flow_urgences_oscour.csv'
    if os.path.exists(flow_path):
        data['flow_region'] = pd.read_csv(flow_path)
        data['flow_region']['date_semaine'] = pd.to_datetime(data['flow_region']['date_semaine'])
    
    # Capacités SAE
    sae_path = 'data_logiciel/prepared_sae_capacites.csv'
    if os.path.exists(sae_path):
        data['sae'] = pd.read_csv(sae_path)
        data['sae']['date'] = pd.to_datetime(data['sae']['date'])
    
    # Pitié-Salpêtrière - Résumé
    pitie_summary_path = 'data_logiciel/pitie_summary.csv'
    if os.path.exists(pitie_summary_path):
        data['pitie_summary'] = pd.read_csv(pitie_summary_path)
    
    # Pitié-Salpêtrière - Capacités détaillées
    pitie_capacites_path = 'data_logiciel/pitie_capacites.csv'
    if os.path.exists(pitie_capacites_path):
        data['pitie_capacites'] = pd.read_csv(pitie_capacites_path)
    
    # Pitié-Salpêtrière - Hospitalisations par jour (calculé)
    pitie_daily_path = 'data_logiciel/pitie_hospitalisations_par_jour.csv'
    if os.path.exists(pitie_daily_path):
        data['pitie_daily'] = pd.read_csv(pitie_daily_path)
    
    # Pitié-Salpêtrière - Données quotidiennes (nouveau)
    pitie_donnees_path = 'data_logiciel/pitie_donnees_quotidiennes.csv'
    if os.path.exists(pitie_donnees_path):
        data['pitie_donnees'] = pd.read_csv(pitie_donnees_path)
        data['pitie_donnees']['Date'] = pd.to_datetime(data['pitie_donnees']['Date'])
        # Nettoyer les noms de disciplines (supprimer les parenthèses)
        data['pitie_donnees']['Discipline'] = data['pitie_donnees']['Discipline'].str.replace(r'\s*\([^)]*\)', '', regex=True)
    
    # Pitié-Salpêtrière - Données résumées (nouveau)
    pitie_resumees_path = 'data_logiciel/pitie_donnees_quotidiennes_resumees.csv'
    if os.path.exists(pitie_resumees_path):
        data['pitie_resumees'] = pd.read_csv(pitie_resumees_path)
        data['pitie_resumees']['Date'] = pd.to_datetime(data['pitie_resumees']['Date'])
    
    # Pitié-Salpêtrière - Personnel quotidien (nouveau)
    pitie_personnel_path = 'data_logiciel/pitie_personnel_quotidien.csv'
    if os.path.exists(pitie_personnel_path):
        data['pitie_personnel'] = pd.read_csv(pitie_personnel_path)
        data['pitie_personnel']['Date'] = pd.to_datetime(data['pitie_personnel']['Date'])
        # Nettoyer les noms de disciplines
        data['pitie_personnel']['Discipline'] = data['pitie_personnel']['Discipline'].str.replace(r'\s*\([^)]*\)', '', regex=True)
    
    # OSCOUR Passages par date, âge et pathologie (NOUVEAU - 2026)
    oscour_passages_path = 'data_logiciel/oscour_passages_par_date_age_pathologie.csv'
    if os.path.exists(oscour_passages_path):
        data['oscour_passages'] = pd.read_csv(oscour_passages_path)
        data['oscour_passages']['date'] = pd.to_datetime(data['oscour_passages']['date'])
    
    # OSCOUR Taux par date, âge et pathologie (flow urgences IDF)
    oscour_taux_path = 'data_logiciel/prepared_flow_urgences_idf.csv'
    if os.path.exists(oscour_taux_path):
        data['oscour_taux'] = pd.read_csv(oscour_taux_path)
        data['oscour_taux']['date'] = pd.to_datetime(data['oscour_taux']['date_semaine'])
    
    # Urgences par âge et pathologie (NOUVEAU)
    urgences_path = 'data_logiciel/urgences_par_age_pathologie.csv'
    if os.path.exists(urgences_path):
        data['urgences_age_patho'] = pd.read_csv(urgences_path)
        data['urgences_age_patho']['date'] = pd.to_datetime(data['urgences_age_patho']['date'])
    
    return data

# Appliquer le style
st.markdown("""
    <style>
    body {
        background-color: #f5f5f5;
    }
    .main {
        background-color: white;
    }
    h1 {
        color: #1f77b4;
        border-bottom: 3px solid #1f77b4;
        padding-bottom: 10px;
    }
    h2 {
        color: #2c3e50;
        margin-top: 25px;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

# Charger les données
data = load_data()

if not data or 'flow_region' not in data:
    st.error("❌ Aucune donnée disponible. Exécutez d'abord: python prepare_data.py")
    st.stop()

# Sidebar - Navigation
st.sidebar.markdown("## 📍 Navigation")

# Utiliser les données OSCOUR officielles
flow = data['flow_region']
data_label = "Région Île-de-France"

# En-tête
col1, col2 = st.columns([3, 1])
with col1:
    st.markdown(f"# 🏥 {data_label} | Tableau de Bord de Surveillance")
with col2:
    st.write(f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M')}")

# Info sur les données
st.info("📊 **Données OSCOUR®** - Système officiel de surveillance des urgences en France. Période: 2019-2026. Région: Île-de-France")

page = st.sidebar.radio("Sélectionnez une page:", [
    "📊 Dashboard",
    "📈 Analyse Urgences",
    "⚠️ Facteurs de Risque",
    "🔮 Prévisions & Simulation",
    "📋 Données Détaillées",
    "⚙️ Paramètres"
])

# ==================== PAGE 1: DASHBOARD PITIÉ-SALPÊTRIÈRE ====================
if page == "📊 Dashboard":
    st.header("🏥 Pitié-Salpêtrière - Tableau de Bord de Surveillance")
    
    # Vérifier la disponibilité des données
    if 'pitie_donnees' not in data or data['pitie_donnees'] is None or len(data['pitie_donnees']) == 0:
        st.error("❌ Données Pitié-Salpêtrière non disponibles. Exécutez d'abord: python generate_daily_data.py")
    else:
        daily = data['pitie_donnees']
        personnel = data['pitie_personnel'] if 'pitie_personnel' in data else None
        
        # Dates disponibles
        max_date = daily['Date'].max()
        min_date = daily['Date'].min()
        
        # Filtres latéraux
        with st.sidebar:
            st.subheader("⚙️ Filtres - Dashboard")
            date_range = st.date_input(
                "Sélectionnez la plage de dates:",
                value=(max_date - timedelta(days=30), max_date),
                min_value=min_date,
                max_value=max_date
            )
            if len(date_range) == 2:
                start_date, end_date = date_range
                daily_filtered = daily[(daily['Date'] >= pd.Timestamp(start_date)) & (daily['Date'] <= pd.Timestamp(end_date))]
                if personnel is not None:
                    personnel_filtered = personnel[(personnel['Date'] >= pd.Timestamp(start_date)) & (personnel['Date'] <= pd.Timestamp(end_date))]
            else:
                daily_filtered = daily
                personnel_filtered = personnel if personnel is not None else None
        
        # Créer 4 onglets
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Vue d'ensemble", "🏥 Par Service", "👨‍⚕️ Personnel", "📈 Trends"])
        
        # ===== TAB 1: VUE D'ENSEMBLE =====
        with tab1:
            st.subheader("Indicateurs Clés - Aujourd'hui")
            
            today_data = daily[daily['Date'] == max_date]
            if len(today_data) > 0:
                today_totals = {
                    'entrees': today_data['Entrees'].sum(),
                    'sorties': today_data['Sorties'].sum(),
                    'occupes': today_data['Lits_occupes'].sum(),
                    'taux': today_data['Taux_occupation_%'].mean()
                }
                
                personnel_today = personnel[personnel['Date'] == max_date] if personnel is not None else None
                personnel_dispo = personnel_today['Taux_global_dispo_%'].mean() if personnel_today is not None and len(personnel_today) > 0 else 0
                
                col1, col2, col3, col4, col5 = st.columns(5)
                
                with col1:
                    st.metric("Entrées", f"{today_totals['entrees']:.0f}", "patients")
                with col2:
                    st.metric("Sorties", f"{today_totals['sorties']:.0f}", "patients")
                with col3:
                    st.metric("Occupés", f"{today_totals['occupes']:.0f}", "lits")
                with col4:
                    color = "🔴" if today_totals['taux'] > 95 else ("🟠" if today_totals['taux'] > 85 else "🟢")
                    st.metric(f"{color} Occupation", f"{today_totals['taux']:.1f}%")
                with col5:
                    st.metric("Personnel Dispo", f"{personnel_dispo:.1f}%")
            
            # Graphiques principaux
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Occupation par Service (aujourd'hui)")
                today_by_discipline = daily[daily['Date'] == max_date].sort_values('Taux_occupation_%')
                
                if len(today_by_discipline) > 0:
                    colors = ['🟢' if x < 85 else ('🟠' if x < 95 else '🔴') for x in today_by_discipline['Taux_occupation_%']]
                    fig = go.Figure(data=[
                        go.Bar(
                            x=today_by_discipline['Taux_occupation_%'],
                            y=today_by_discipline['Discipline'],
                            orientation='h',
                            marker=dict(
                                color=today_by_discipline['Taux_occupation_%'],
                                colorscale='RdYlGn_r',
                                showscale=True,
                                cmin=0,
                                cmax=100
                            )
                        )
                    ])
                    fig.update_layout(height=350, template='plotly_white', showlegend=False)
                    st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.subheader("Entrées vs Sorties (7 derniers jours)")
                last_7 = daily_filtered.groupby('Date').agg({'Entrees': 'sum', 'Sorties': 'sum'}).reset_index().tail(7)
                
                if len(last_7) > 0:
                    fig = go.Figure()
                    fig.add_trace(go.Bar(x=last_7['Date'], y=last_7['Entrees'], name='Entrées', marker_color='#2ecc71'))
                    fig.add_trace(go.Bar(x=last_7['Date'], y=last_7['Sorties'], name='Sorties', marker_color='#e74c3c'))
                    fig.update_layout(height=350, template='plotly_white', barmode='group')
                    st.plotly_chart(fig, use_container_width=True)
            
            # Statut d'occupation par service
            st.subheader("📍 Statut Occupation par Service")
            today_status = daily[daily['Date'] == max_date].sort_values('Discipline')
            
            if len(today_status) > 0:
                status_cols = st.columns(len(today_status))
                
                for idx, (_, row) in enumerate(today_status.iterrows()):
                    taux = row['Taux_occupation_%']
                    discipline = row['Discipline']
                    
                    # Déterminer le statut et la couleur
                    if taux > 95:
                        status = "🔴 CRITIQUE"
                        color = "#ff4444"
                    elif taux > 85:
                        status = "🟠 WARNING"
                        color = "#ffaa00"
                    else:
                        status = "🟢 NORMAL"
                        color = "#44aa44"
                    
                    with status_cols[idx]:
                        st.markdown(f"""
                        <div style="border-left: 4px solid {color}; padding: 15px; border-radius: 5px; background-color: #f8f9fa;">
                            <p style="margin: 0; font-weight: bold;">{discipline}</p>
                            <p style="margin: 5px 0; font-size: 18px; font-weight: bold;">{taux:.1f}%</p>
                            <p style="margin: 0; color: {color}; font-size: 12px;">{status}</p>
                        </div>
                        """, unsafe_allow_html=True)
        
        # ===== TAB 2: PAR SERVICE =====
        with tab2:
            disciplines = sorted(daily['Discipline'].unique())
            selected_discipline = st.selectbox("Sélectionnez un service:", disciplines, index=disciplines.index("Psychiatrie") if "Psychiatrie" in disciplines else 0)
            
            discipline_data = daily_filtered[daily_filtered['Discipline'] == selected_discipline].sort_values('Date')
            
            if len(discipline_data) > 0:
                # Métriques
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Entrées (moyenne)", f"{discipline_data['Entrees'].mean():.1f}/j")
                with col2:
                    st.metric("Sorties (moyenne)", f"{discipline_data['Sorties'].mean():.1f}/j")
                with col3:
                    st.metric("Occupés (max)", f"{discipline_data['Lits_occupes'].max():.0f}")
                with col4:
                    avg_taux = discipline_data['Taux_occupation_%'].mean()
                    color = "🔴" if avg_taux > 95 else ("🟠" if avg_taux > 85 else "🟢")
                    st.metric(f"{color} Occupation", f"{avg_taux:.1f}%")
                
                # Graphique tendance
                st.subheader("Évolution du Taux d'Occupation")
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=discipline_data['Date'],
                    y=discipline_data['Taux_occupation_%'],
                    mode='lines+markers',
                    name='Taux Occupation',
                    line=dict(color='#3498db', width=2),
                    fill='tozeroy'
                ))
                fig.add_hline(y=85, line_dash="dash", line_color="orange", annotation_text="Seuil Warning")
                fig.add_hline(y=95, line_dash="dash", line_color="red", annotation_text="Seuil Critique")
                fig.update_layout(height=400, template='plotly_white', hovermode='x unified')
                st.plotly_chart(fig, use_container_width=True)
                
                # Tableau détail
                st.subheader("Données (30 derniers jours)")
                display_cols = ['Date', 'Entrees', 'Sorties', 'Lits_occupes', 'Lits_disponibles', 'Taux_occupation_%']
                st.dataframe(
                    discipline_data[display_cols].tail(30).style.format({
                        'Entrees': '{:.0f}',
                        'Sorties': '{:.0f}',
                        'Lits_occupes': '{:.0f}',
                        'Lits_disponibles': '{:.0f}',
                        'Taux_occupation_%': '{:.1f}%'
                    }),
                    use_container_width=True
                )
        
        # ===== TAB 3: PERSONNEL =====
        with tab3:
            if personnel_filtered is not None and len(personnel_filtered) > 0:
                personnel_today = personnel[personnel['Date'] == max_date]
                
                if len(personnel_today) > 0:
                    # Métriques
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Médecins Dispo", f"{personnel_today['Medecins_dispo_%'].mean():.1f}%")
                    with col2:
                        st.metric("Infirmiers Dispo", f"{personnel_today['Infirmiers_dispo_%'].mean():.1f}%")
                    with col3:
                        st.metric("Aides-Soignants Dispo", f"{personnel_today['Aides_dispo_%'].mean():.1f}%")
                    with col4:
                        st.metric("Global Dispo", f"{personnel_today['Taux_global_dispo_%'].mean():.1f}%")
                    
                    # Ratio personnel par patient
                    st.subheader("👥 Personnel par Patient")
                    
                    today_hosp = daily[daily['Date'] == max_date]
                    total_patients = today_hosp['Lits_occupes'].sum() if len(today_hosp) > 0 else 1
                    
                    med_dispo = personnel_today['Medecins_disponibles'].sum()
                    inf_dispo = personnel_today['Infirmiers_disponibles'].sum()
                    aid_dispo = personnel_today['Aides_disponibles'].sum()
                    
                    ratio_med = med_dispo / total_patients if total_patients > 0 else 0
                    ratio_inf = inf_dispo / total_patients if total_patients > 0 else 0
                    ratio_aid = aid_dispo / total_patients if total_patients > 0 else 0
                    
                    # Niveaux de ratio recommandés
                    ratio_cols = st.columns(3)
                    
                    def get_status_ratio(ratio, ratios_ref):
                        """Déterminer le statut basé sur les seuils"""
                        if ratio >= ratios_ref['excellent']:
                            return "✅ EXCELLENT", "#44aa44"
                        elif ratio >= ratios_ref['bon']:
                            return "🟢 BON", "#88dd00"
                        elif ratio >= ratios_ref['acceptable']:
                            return "🟠 ACCEPTABLE", "#ffaa00"
                        elif ratio >= ratios_ref['faible']:
                            return "🔴 FAIBLE", "#ff6666"
                        else:
                            return "🚨 CRITIQUE", "#cc0000"
                    
                    # Seuils de référence (personnel par patient)
                    with ratio_cols[0]:
                        status_med, color_med = get_status_ratio(ratio_med, {
                            'excellent': 0.08,
                            'bon': 0.06,
                            'acceptable': 0.04,
                            'faible': 0.02
                        })
                        st.markdown(f"""
                        <div style="border-left: 4px solid {color_med}; padding: 15px; border-radius: 5px; background-color: #f8f9fa;">
                            <p style="margin: 0; font-weight: bold;">Médecins</p>
                            <p style="margin: 5px 0; font-size: 20px; font-weight: bold;">{ratio_med:.2f}</p>
                            <p style="margin: 0; color: {color_med}; font-size: 12px;">{status_med}</p>
                            <p style="margin: 5px 0 0 0; font-size: 11px; color: #666;">{med_dispo:.0f} médecins / {total_patients:.0f} patients</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with ratio_cols[1]:
                        status_inf, color_inf = get_status_ratio(ratio_inf, {
                            'excellent': 0.20,
                            'bon': 0.15,
                            'acceptable': 0.10,
                            'faible': 0.05
                        })
                        st.markdown(f"""
                        <div style="border-left: 4px solid {color_inf}; padding: 15px; border-radius: 5px; background-color: #f8f9fa;">
                            <p style="margin: 0; font-weight: bold;">Infirmiers</p>
                            <p style="margin: 5px 0; font-size: 20px; font-weight: bold;">{ratio_inf:.2f}</p>
                            <p style="margin: 0; color: {color_inf}; font-size: 12px;">{status_inf}</p>
                            <p style="margin: 5px 0 0 0; font-size: 11px; color: #666;">{inf_dispo:.0f} infirmiers / {total_patients:.0f} patients</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with ratio_cols[2]:
                        status_aid, color_aid = get_status_ratio(ratio_aid, {
                            'excellent': 0.15,
                            'bon': 0.12,
                            'acceptable': 0.08,
                            'faible': 0.04
                        })
                        st.markdown(f"""
                        <div style="border-left: 4px solid {color_aid}; padding: 15px; border-radius: 5px; background-color: #f8f9fa;">
                            <p style="margin: 0; font-weight: bold;">Aides-Soignants</p>
                            <p style="margin: 5px 0; font-size: 20px; font-weight: bold;">{ratio_aid:.2f}</p>
                            <p style="margin: 0; color: {color_aid}; font-size: 12px;">{status_aid}</p>
                            <p style="margin: 5px 0 0 0; font-size: 11px; color: #666;">{aid_dispo:.0f} aides / {total_patients:.0f} patients</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    # Graphique par discipline
                    st.subheader("Disponibilité par Service (aujourd'hui)")
                    
                    fig = go.Figure(data=[
                        go.Bar(
                            x=personnel_today['Taux_global_dispo_%'],
                            y=personnel_today['Discipline'],
                            orientation='h',
                            marker=dict(
                                color=personnel_today['Taux_global_dispo_%'],
                                colorscale='RdYlGn',
                                showscale=True,
                                cmin=0,
                                cmax=100
                            )
                        )
                    ])
                    fig.update_layout(height=350, template='plotly_white')
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Trends 30j
                    st.subheader("Disponibilité - Tendance 30 Jours")
                    
                    personnel_trend = personnel_filtered.groupby('Date').agg({
                        'Medecins_dispo_%': 'mean',
                        'Infirmiers_dispo_%': 'mean',
                        'Aides_dispo_%': 'mean'
                    }).reset_index()
                    
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(x=personnel_trend['Date'], y=personnel_trend['Medecins_dispo_%'], name='Médecins'))
                    fig.add_trace(go.Scatter(x=personnel_trend['Date'], y=personnel_trend['Infirmiers_dispo_%'], name='Infirmiers'))
                    fig.add_trace(go.Scatter(x=personnel_trend['Date'], y=personnel_trend['Aides_dispo_%'], name='Aides-Soignants'))
                    fig.update_layout(height=350, template='plotly_white', hovermode='x unified')
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("⚠️ Données personnel non disponibles")
        
        # ===== TAB 4: TRENDS =====
        with tab4:
            period = st.selectbox("Sélectionnez la période:", ["7 jours", "30 jours", "3 mois", "Année"])
            
            if period == "7 jours":
                trend_data = daily[daily['Date'] >= max_date - timedelta(days=7)]
            elif period == "30 jours":
                trend_data = daily[daily['Date'] >= max_date - timedelta(days=30)]
            elif period == "3 mois":
                trend_data = daily[daily['Date'] >= max_date - timedelta(days=90)]
            else:
                trend_data = daily
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Entrées Totales (aire)")
                entrees_daily = trend_data.groupby('Date')['Entrees'].sum().reset_index()
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=entrees_daily['Date'],
                    y=entrees_daily['Entrees'],
                    fill='tozeroy',
                    line=dict(color='#2ecc71'),
                    name='Entrées'
                ))
                fig.update_layout(height=350, template='plotly_white')
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.subheader("Occupation Moyenne par Service")
                discipline_avg = trend_data.groupby('Discipline')['Taux_occupation_%'].mean().sort_values(ascending=True)
                
                fig = go.Figure(data=[
                    go.Bar(
                        x=discipline_avg.values,
                        y=discipline_avg.index,
                        orientation='h',
                        marker_color='#3498db'
                    )
                ])
                fig.update_layout(height=350, template='plotly_white')
                st.plotly_chart(fig, use_container_width=True)
            
            # Heatmap
            st.subheader("Heatmap - Occupation (Discipline × Date)")
            
            heatmap_data = trend_data.pivot_table(
                values='Taux_occupation_%',
                index='Discipline',
                columns='Date',
                aggfunc='mean'
            )
            
            if len(heatmap_data) > 0:
                fig = go.Figure(data=go.Heatmap(
                    z=heatmap_data.values,
                    x=heatmap_data.columns,
                    y=heatmap_data.index,
                    colorscale='RdYlGn_r',
                    zmin=0,
                    zmax=100
                ))
                fig.update_layout(height=400, template='plotly_white')
                st.plotly_chart(fig, use_container_width=True)

# ==================== PAGE 2: ANALYSE URGENCES ====================
elif page == "📈 Analyse Urgences":
    st.header("📈 Analyse Urgences - Taux OSCOUR par Pathologie")
    
    if 'oscour_taux' not in data or data['oscour_taux'] is None:
        st.error("❌ Données urgences non disponibles")
    else:
        urgences = data['oscour_taux'].copy()
        urgences['date'] = pd.to_datetime(urgences['date'])
        
        # Renommer les colonnes pour compatibilité
        urgences = urgences.rename(columns={
            'raison': 'pathologie',
            'taux_passages_urgences': 'taux_passages',
            'taux_hospitalisation': 'taux_hosp',
            'taux_actes_sos_medecins': 'taux_sos'
        })
        
        st.info("💡 Analysez l'évolution des taux OSCOUR par pathologie et classe d'âge. Taux pour 100,000 habitants (Île-de-France)")
        
        # === FILTRES ===
        st.subheader("🔍 Filtres")
        col1, col2, col3 = st.columns([2, 2, 1.5])
        
        with col1:
            pathologies = sorted([p for p in urgences['pathologie'].unique() if p])
            selected_pathos = st.multiselect(
                "Pathologie(s):",
                pathologies,
                default=['COVID-19'] if 'COVID-19' in pathologies else pathologies[:1]
            )
        
        with col2:
            ages = sorted(urgences['classe_age'].unique())
            selected_ages = st.multiselect(
                "Classe(s) d'âge:",
                ages,
                default=['Tous âges'] if 'Tous âges' in ages else ages[:1]
            )
        
        with col3:
            st.write("**Période:**")
            date_min = urgences['date'].min()
            date_max = urgences['date'].max()
            
        # Slider date
        date_range = st.slider(
            "Sélectionnez la période",
            min_value=date_min.date(),
            max_value=date_max.date(),
            value=(pd.Timestamp('2023-01-01').date(), date_max.date()),
            format="YYYY-MM-DD"
        )
        
        start_date, end_date = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
        
        # Filtrer les données
        filtered = urgences[
            (urgences['pathologie'].isin(selected_pathos)) &
            (urgences['classe_age'].isin(selected_ages)) &
            (urgences['date'] >= start_date) &
            (urgences['date'] <= end_date)
        ].copy()
        
        if len(filtered) > 0:
            # === STATISTIQUES GLOBALES ===
            st.subheader("📊 Statistiques Globales (Taux moyens)")
            col1, col2, col3, col4 = st.columns(4)
            
            taux_passages_mean = filtered['taux_passages'].mean()
            taux_hosp_mean = filtered['taux_hosp'].mean()
            taux_sos_mean = filtered['taux_sos'].mean()
            nb_semaines = (end_date - start_date).days // 7 + 1
            
            with col1:
                st.metric("📍 Taux Passages", f"{taux_passages_mean:,.0f}")
            with col2:
                st.metric("🏥 Taux Hosp", f"{taux_hosp_mean:,.0f}")
            with col3:
                st.metric("🚑 Taux SOS", f"{taux_sos_mean:,.0f}")
            with col4:
                st.metric("📅 Semaines", f"{nb_semaines}")
            
            # === ÉVOLUTION TEMPORELLE (SAISONNALITÉ) ===
            st.subheader("📈 Évolution Temporelle - Saisonnalité")
            
            time_series = filtered.groupby('date').agg({
                'taux_passages': 'mean',
                'taux_hosp': 'mean',
                'taux_sos': 'mean'
            }).reset_index().sort_values('date')
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=time_series['date'],
                y=time_series['taux_passages'],
                name='Taux Passages',
                mode='lines',
                line=dict(color='#3498db', width=2),
                fill='tozeroy',
                hovertemplate='<b>%{x|%d/%m/%Y}</b><br>Taux: %{y:,.0f}<extra></extra>'
            ))
            fig.add_trace(go.Scatter(
                x=time_series['date'],
                y=time_series['taux_hosp'],
                name='Taux Hosp',
                mode='lines',
                line=dict(color='#e74c3c', width=2),
                hovertemplate='<b>%{x|%d/%m/%Y}</b><br>Taux: %{y:,.0f}<extra></extra>'
            ))
            fig.update_layout(
                height=400,
                template='plotly_white',
                hovermode='x unified',
                xaxis_title='Date',
                yaxis_title='Taux (par 100k)',
                legend=dict(x=0.01, y=0.99)
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # === COMPARAISON PAR PATHOLOGIE ===
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Taux Passages par Pathologie")
                patho_data = filtered.groupby('pathologie')['taux_passages'].mean().sort_values(ascending=True)
                
                fig = px.bar(
                    x=patho_data.values,
                    y=patho_data.index,
                    orientation='h',
                    color=patho_data.values,
                    color_continuous_scale='Blues',
                    labels={'x': 'Taux moyen', 'y': 'Pathologie'},
                    height=400
                )
                fig.update_layout(showlegend=False, xaxis_title='Taux (par 100k)')
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.subheader("Taux Hospitalisation par Pathologie")
                patho_hosp = filtered.groupby('pathologie')['taux_hosp'].mean().sort_values(ascending=True)
                
                fig = px.bar(
                    x=patho_hosp.values,
                    y=patho_hosp.index,
                    orientation='h',
                    color=patho_hosp.values,
                    color_continuous_scale='Reds',
                    labels={'x': 'Taux moyen', 'y': 'Pathologie'},
                    height=400
                )
                fig.update_layout(showlegend=False, xaxis_title='Taux (par 100k)')
                st.plotly_chart(fig, use_container_width=True)
            
            # === DISTRIBUTION PAR ÂGE ===
            st.subheader("👥 Taux par Classe d'Âge")
            
            age_data = filtered.groupby('classe_age').agg({
                'taux_passages': 'mean',
                'taux_hosp': 'mean',
                'taux_sos': 'mean'
            }).reset_index().sort_values('taux_passages', ascending=False)
            
            fig = go.Figure(data=[
                go.Bar(
                    x=age_data['classe_age'],
                    y=age_data['taux_passages'],
                    name='Taux Passages',
                    marker_color='#3498db'
                ),
                go.Bar(
                    x=age_data['classe_age'],
                    y=age_data['taux_hosp'],
                    name='Taux Hosp',
                    marker_color='#e74c3c'
                )
            ])
            fig.update_layout(
                barmode='group',
                height=350,
                template='plotly_white',
                xaxis_title='Classe d\'âge',
                yaxis_title='Taux (par 100k)'
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # === HEATMAP SAISONNALITÉ ===
            st.subheader("🔥 Heatmap Saisonnalité - Taux Passages par Mois")
            
            filtered['mois'] = filtered['date'].dt.month
            filtered['année'] = filtered['date'].dt.year
            
            heatmap_data = filtered.groupby(['année', 'mois'])['taux_passages'].mean().reset_index()
            heatmap_pivot = heatmap_data.pivot(index='mois', columns='année', values='taux_passages').fillna(0)
            
            mois_labels = ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Juin', 'Juil', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc']
            
            fig = go.Figure(data=go.Heatmap(
                z=heatmap_pivot.values,
                x=heatmap_pivot.columns,
                y=[mois_labels[i-1] for i in heatmap_pivot.index],
                colorscale='YlOrRd',
                hovertemplate='%{y} %{x}<br>Taux: %{z:,.0f}<extra></extra>'
            ))
            fig.update_layout(
                height=300,
                xaxis_title='Année',
                yaxis_title='Mois',
                template='plotly_white'
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # === TABLEAU DÉTAIL ===
            st.subheader("📋 Tableau Détail (Taux OSCOUR par 100k)")
            
            detail = filtered[['date', 'pathologie', 'classe_age', 'taux_passages', 'taux_hosp', 'taux_sos']].copy()
            detail = detail.sort_values('date', ascending=False)
            detail.columns = ['Date', 'Pathologie', 'Classe d\'âge', 'Taux Passages', 'Taux Hosp', 'Taux SOS']
            
            st.dataframe(
                detail.head(150),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.warning("⚠️ Aucune donnée pour ces critères")

# ==================== PAGE 3: FACTEURS DE RISQUE ====================
elif page == "⚠️ Facteurs de Risque":
    st.header("🔴 Surveillance des Facteurs de Risque")
    
    # Charger les données urgences
    if 'oscour_taux' not in data or data['oscour_taux'] is None:
        st.error("❌ Données non disponibles")
    else:
        urgences = data['oscour_taux'].copy()
        urgences['date'] = pd.to_datetime(urgences['date_semaine'])
        
        st.info("💡 Monitoring des facteurs corrélés aux urgences : température, canicule, froid, saisonnalité, pollution, épidémies")
        
        # === GÉNÉRER LES FACTEURS DE RISQUE SIMULÉS ===
        # Créer un dataset de facteurs hebdomadaires simulés
        dates = pd.date_range(start=urgences['date'].min(), end=urgences['date'].max(), freq='W')
        
        factors_data = pd.DataFrame({'date': dates})
        
        # Température synthétique (variation saisonnière + tendance)
        week_num = range(len(factors_data))
        factors_data['temperature'] = 12 + 10 * np.sin(2 * np.pi * np.array(week_num) / 52) + np.random.normal(0, 1.5, len(factors_data))
        factors_data['temperature'] = factors_data['temperature'].clip(0, 35)
        
        # Indice canicule (1 si T > 30°C, 0 sinon)
        factors_data['canicule'] = (factors_data['temperature'] > 30).astype(int)
        
        # Indice froid (1 si T < 5°C, 0 sinon)
        factors_data['froid'] = (factors_data['temperature'] < 5).astype(int)
        
        # Indice de pollution (0-100)
        factors_data['pollution'] = 40 + 20 * np.sin(2 * np.pi * np.array(week_num) / 52) + np.random.normal(0, 5, len(factors_data))
        factors_data['pollution'] = factors_data['pollution'].clip(0, 100)
        
        # Taux de circulation grippe (0-100, pic décembre-février)
        factors_data['grippe_circulation'] = 30 * (np.sin(2 * np.pi * (np.array(week_num) - 8) / 52) + 1) + np.random.normal(0, 5, len(factors_data))
        factors_data['grippe_circulation'] = factors_data['grippe_circulation'].clip(0, 100)
        
        # Taux de circulation bronchiolite/VRS (pic novembre-février)
        factors_data['bronchiolite_circulation'] = 35 * (np.sin(2 * np.pi * (np.array(week_num) - 10) / 52) + 1) + np.random.normal(0, 5, len(factors_data))
        factors_data['bronchiolite_circulation'] = factors_data['bronchiolite_circulation'].clip(0, 100)
        
        # Indice allergie pollen (pic avril-septembre)
        factors_data['allergie_pollen'] = 40 * (np.sin(2 * np.pi * (np.array(week_num) + 8) / 52) + 1) + np.random.normal(0, 5, len(factors_data))
        factors_data['allergie_pollen'] = factors_data['allergie_pollen'].clip(0, 100)
        
        # Indice humidité (0-100)
        factors_data['humidite'] = 60 + 15 * np.sin(2 * np.pi * np.array(week_num) / 52) + np.random.normal(0, 5, len(factors_data))
        factors_data['humidite'] = factors_data['humidite'].clip(30, 90)
        
        # === FILTRES ===
        st.subheader("🔍 Filtres")
        col1, col2 = st.columns([2, 1.5])
        
        with col1:
            # Filtrer par date
            date_min = factors_data['date'].min()
            date_max = factors_data['date'].max()
            
            date_range = st.slider(
                "Sélectionnez la période",
                min_value=date_min.date(),
                max_value=date_max.date(),
                value=(pd.Timestamp('2024-01-01').date(), date_max.date()),
                format="YYYY-MM-DD"
            )
            
            start_date, end_date = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
            factors_filtered = factors_data[(factors_data['date'] >= start_date) & (factors_data['date'] <= end_date)].copy()
        
        with col2:
            st.write("**Nombre de semaines:**")
            st.metric("Semaines", len(factors_filtered))
        
        # === INDICATEURS GLOBAUX ===
        st.subheader("📊 Indicateurs Actuels (dernière semaine)")
        
        latest = factors_filtered.iloc[-1] if len(factors_filtered) > 0 else factors_data.iloc[-1]
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            temp_color = "🔴" if latest['temperature'] > 30 else "🔵" if latest['temperature'] < 5 else "🟢"
            st.metric("🌡️ Température", f"{latest['temperature']:.1f}°C", delta=f"{latest['temperature'] - factors_filtered['temperature'].mean():.1f}°C")
        
        with col2:
            pollution_color = "🔴" if latest['pollution'] > 70 else "🟡" if latest['pollution'] > 50 else "🟢"
            st.metric("💨 Pollution", f"{latest['pollution']:.0f}", delta=f"{latest['pollution'] - factors_filtered['pollution'].mean():.0f}")
        
        with col3:
            st.metric("🦠 Grippe", f"{latest['grippe_circulation']:.0f}%", delta=f"{latest['grippe_circulation'] - factors_filtered['grippe_circulation'].mean():.0f}%")
        
        with col4:
            st.metric("😷 Bronchiolite", f"{latest['bronchiolite_circulation']:.0f}%", delta=f"{latest['bronchiolite_circulation'] - factors_filtered['bronchiolite_circulation'].mean():.0f}%")
        
        with col5:
            st.metric("🌸 Allergie Pollen", f"{latest['allergie_pollen']:.0f}%", delta=f"{latest['allergie_pollen'] - factors_filtered['allergie_pollen'].mean():.0f}%")
        
        # === ALERTES DE RISQUE ===
        st.subheader("⚠️ Alertes & Seuils d'Alerte")
        
        alerts = []
        
        if latest['temperature'] > 30:
            alerts.append(("🔴 CANICULE ACTIVE", "Température > 30°C : Risque élevé AVC, infarctus, déshydratation", "danger"))
        
        if latest['temperature'] < 5:
            alerts.append(("🔵 FROID EXTRÊME", "Température < 5°C : Risque respiratoire, hypothermie", "warning"))
        
        if latest['pollution'] > 70:
            alerts.append(("💨 POLLUTION CRITIQUE", "Indice > 70 : Risque IRA, asthme, alergies", "danger"))
        
        if latest['grippe_circulation'] > 60:
            alerts.append(("🦠 ÉPIDÉMIE GRIPPE ACTIVE", "Circulation > 60% : Pics attendus dans 5-10 jours", "warning"))
        
        if latest['bronchiolite_circulation'] > 70:
            alerts.append(("😷 ÉPIDÉMIE BRONCHIOLITE", "Circulation > 70% : Pics hospitaliers pédiatriques", "danger"))
        
        if latest['allergie_pollen'] > 80:
            alerts.append(("🌸 PICS ALLERGIQUES", "Pollen très élevé : Pics urgences allergies/asthme", "warning"))
        
        if len(alerts) > 0:
            for alert_title, alert_msg, alert_type in alerts:
                if alert_type == "danger":
                    st.error(f"{alert_title}\n{alert_msg}")
                else:
                    st.warning(f"{alert_title}\n{alert_msg}")
        else:
            st.success("✅ Aucune alerte - Facteurs de risque normaux")
        
        # === VISUALISATIONS ===
        st.subheader("📈 Évolution des Facteurs de Risque")
        
        # Graphique 1: Température et canicule
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=factors_filtered['date'],
                y=factors_filtered['temperature'],
                name='Température',
                mode='lines',
                line=dict(color='orange', width=2),
                fill='tozeroy',
                hovertemplate='<b>%{x|%d/%m/%Y}</b><br>Température: %{y:.1f}°C<extra></extra>'
            ))
            
            fig.add_hline(y=30, line_dash="dash", line_color="red", annotation_text="Seuil canicule")
            fig.add_hline(y=5, line_dash="dash", line_color="blue", annotation_text="Seuil froid")
            
            fig.update_layout(
                height=400,
                template='plotly_white',
                xaxis_title='Date',
                yaxis_title='Température (°C)',
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=factors_filtered['date'],
                y=factors_filtered['pollution'],
                name='Pollution',
                mode='lines',
                line=dict(color='purple', width=2),
                fill='tozeroy',
                hovertemplate='<b>%{x|%d/%m/%Y}</b><br>Indice: %{y:.0f}<extra></extra>'
            ))
            
            fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Seuil critique")
            fig.add_hline(y=50, line_dash="dash", line_color="orange", annotation_text="Seuil modéré")
            
            fig.update_layout(
                height=400,
                template='plotly_white',
                xaxis_title='Date',
                yaxis_title='Indice de pollution',
                hovermode='x unified',
                yaxis=dict(range=[0, 100])
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Graphique 2: Épidémies virales
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=factors_filtered['date'],
                y=factors_filtered['grippe_circulation'],
                name='Grippe',
                mode='lines+markers',
                line=dict(color='red', width=2),
                hovertemplate='<b>%{x|%d/%m/%Y}</b><br>Circulation: %{y:.0f}%<extra></extra>'
            ))
            
            fig.add_trace(go.Scatter(
                x=factors_filtered['date'],
                y=factors_filtered['bronchiolite_circulation'],
                name='Bronchiolite/VRS',
                mode='lines+markers',
                line=dict(color='darkred', width=2),
                hovertemplate='<b>%{x|%d/%m/%Y}</b><br>Circulation: %{y:.0f}%<extra></extra>'
            ))
            
            fig.add_hline(y=60, line_dash="dash", line_color="red", annotation_text="Seuil épidémie")
            
            fig.update_layout(
                height=400,
                template='plotly_white',
                xaxis_title='Date',
                yaxis_title='% Circulation virale',
                hovermode='x unified',
                yaxis=dict(range=[0, 100])
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=factors_filtered['date'],
                y=factors_filtered['allergie_pollen'],
                name='Allergie Pollen',
                mode='lines',
                line=dict(color='green', width=2),
                fill='tozeroy',
                hovertemplate='<b>%{x|%d/%m/%Y}</b><br>Indice: %{y:.0f}%<extra></extra>'
            ))
            
            fig.add_hline(y=80, line_dash="dash", line_color="orange", annotation_text="Seuil élevé")
            
            fig.update_layout(
                height=400,
                template='plotly_white',
                xaxis_title='Date',
                yaxis_title='Indice allergie',
                hovermode='x unified',
                yaxis=dict(range=[0, 100])
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # === HEATMAP: FACTEURS vs CORRÉLATIONS ===
        st.subheader("🗺️ Matrice de Corrélation: Facteurs → Urgences")
        
        # Corrélations scientifiques basées sur l'analyse (du notebook)
        correlation_matrix = pd.DataFrame({
            'Allergie': [0.75, -0.42, 0.51, 0.07, 0.30, -0.55],
            'Grippe': [-0.21, 0.66, 0.51, -0.37, 0.28, 0.56],
            'Bronchiolite': [-0.34, 0.25, 0.69, -0.56, -0.08, 0.65],
            'IRA': [-0.30, 0.43, 0.55, -0.53, 0.28, 0.44],
            'Asthme': [-0.44, -0.00, 0.47, -0.51, -0.23, 0.21],
            'Traumatisme': [-0.06, -0.46, -0.58, 0.44, -0.06, -0.54]
        }, index=['Température', 'Canicule', 'Froid', 'Pollution', 'Grippe circu.', 'Allergie pollen'])
        
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.heatmap(correlation_matrix, annot=True, fmt='.2f', cmap='RdBu_r', center=0, 
                   cbar_kws={'label': 'Corrélation'}, vmin=-1, vmax=1, ax=ax)
        ax.set_title('Corrélations Facteurs de Risque ↔ Pathologies', fontsize=14, fontweight='bold')
        ax.set_xlabel('Pathologies', fontsize=12)
        ax.set_ylabel('Facteurs de Risque', fontsize=12)
        plt.tight_layout()
        st.pyplot(fig)
        
        # === TABLEAU SYNTHÉTIQUE ===
        st.subheader("📋 Tableau Synthétique - Dernières 4 semaines")
        
        table_display = factors_filtered.tail(4)[['date', 'temperature', 'pollution', 'grippe_circulation', 'bronchiolite_circulation', 'allergie_pollen']].copy()
        table_display.columns = ['Date', 'Temp (°C)', 'Pollution', 'Grippe (%)', 'Bronchiolite (%)', 'Allergie (%)']
        table_display['Date'] = table_display['Date'].dt.strftime('%d/%m/%Y')
        
        st.dataframe(table_display, use_container_width=True, hide_index=True)
        
        # === INTERPRÉTATION ===
        st.subheader("💡 Interprétation & Recommandations")
        
        interpretation = """
        **Pathologies sensibles en ce moment :**
        """
        
        if latest['temperature'] > 25:
            interpretation += "\n- 🔴 **Allergies** : Température élevée + pollens = pics urgences allergies/asthme"
        
        if latest['froid'] == 1:
            interpretation += "\n- 🔵 **IRA & Grippe** : Froid favorise les infections respiratoires"
        
        if latest['grippe_circulation'] > 40:
            interpretation += f"\n- 🦠 **Grippe** : Circulation à {latest['grippe_circulation']:.0f}% → Pics attendus dans 5-10 jours"
        
        if latest['pollution'] > 60:
            interpretation += "\n- 💨 **Asthme & Allergies** : Pollution élevée = pics respiratoires"
        
        st.info(interpretation)

# ==================== PAGE 4: PRÉVISIONS & SIMULATION ====================
elif page == "🔮 Prévisions & Simulation":
    st.header("🔮 Prévisions & Simulation - 30 jours")
    st.subheader("Ajustez les facteurs de risque pour simuler les prévisions")
    
    from forecast_simulation import ForecastSimulator
    
    @st.cache_resource
    def load_simulator():
        with st.spinner("⏳ Entraînement des modèles de prévision... (peut prendre 1-2 minutes)"):
            sim = ForecastSimulator()
            sim.train_all_pathologies()
        return sim
    
    try:
        simulator = load_simulator()
        
        st.subheader("🎚️ Facteurs de Risque")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.write("**🌡️ Météorologie**")
            temperature = st.slider("Température (°C)", 0, 35, 15, 1, key="temp_slider")
        
        with col2:
            st.write("**🦠 Circulation Virale**")
            grippe_circ = st.slider("Grippe circulation (%)", 0, 100, 30, 5, key="grippe_slider")
        
        with col3:
            st.write("**🌍 Environnement**")
            pollution = st.slider("Pollution (0-100)", 0, 100, 50, 5, key="pollution_slider")
            allergie_circ = st.slider("Allergène pollen (0-100)", 0, 100, 40, 5, key="allergie_slider")
        
        risk_factors = {
            'temperature': temperature,
            'grippe_circ': grippe_circ,
            'pollution': pollution,
            'allergie_circ': allergie_circ
        }
        
        st.subheader("📊 Pathologie à Prévoir")
        pathologies = simulator.get_trained_pathologies()
        
        if pathologies:
            selected_patho = st.selectbox(
                "Sélectionnez une pathologie:",
                pathologies,
                index=list(pathologies).index('grippe') if 'grippe' in pathologies else 0
            )
            
            forecast = simulator.forecast_with_factors(selected_patho, periods=28, factors=risk_factors)
            
            if forecast is not None and len(forecast) > 0:
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("📊 Moyenne", f"{forecast['forecast'].mean():.0f}")
                with col2:
                    st.metric("🔴 Pic", f"{forecast['forecast'].max():.0f}")
                with col3:
                    st.metric("📅 Jours au pic", f"{forecast['forecast'].idxmax()}")
                with col4:
                    high_days = len(forecast[forecast['forecast'] > forecast['forecast'].mean() * 1.2])
                    st.metric("⚠️ Jours en alerte", f"{high_days}")
                
                st.subheader("📈 Prévision 30 jours")
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=forecast.index, y=forecast['forecast'], name='Prévision',
                    mode='lines+markers', line=dict(color='#e74c3c', width=3),
                    marker=dict(size=5), fill='tozeroy', fillcolor='rgba(231, 76, 60, 0.2)'
                ))
                fig.add_trace(go.Scatter(
                    x=forecast.index, y=forecast['upper_bound'],
                    mode='lines', line=dict(width=0), showlegend=False, hoverinfo='skip'
                ))
                fig.add_trace(go.Scatter(
                    x=forecast.index, y=forecast['lower_bound'],
                    mode='lines', line=dict(width=0),
                    fillcolor='rgba(200, 200, 200, 0.3)', fill='tonexty', name='IC 95%', hoverinfo='skip'
                ))
                fig.add_hline(y=forecast['forecast'].mean(), 
                    line_dash="dash", line_color="gray",
                    annotation_text="Moyenne", annotation_position="right")
                fig.update_layout(
                    title=f"Prévision {selected_patho} - 30 jours",
                    xaxis_title="Jours", yaxis_title="Taux (pour 100k)",
                    hovermode='x unified', height=400, template='plotly_white'
                )
                st.plotly_chart(fig, use_container_width=True)
                
                st.subheader("📋 Détails Jour par Jour")
                detail_df = forecast[['forecast', 'lower_bound', 'upper_bound']].copy()
                detail_df.index = detail_df.index + 1
                detail_df.columns = ['Prévision', 'Limite Basse', 'Limite Haute']
                detail_df = detail_df.round(0)
                st.dataframe(detail_df, use_container_width=True)
                
                csv = detail_df.to_csv()
                st.download_button(
                    label="📥 Télécharger prévisions (CSV)",
                    data=csv, file_name=f"forecast_{selected_patho.replace('-', '_')}.csv",
                    mime="text/csv"
                )
    except Exception as e:
        st.error(f"❌ Erreur: {str(e)}")
        st.info("💡 Installez Prophet: pip install prophet")


# ==================== PAGE 4: DONNÉES DÉTAILLÉES ====================
elif page == "📋 Données Détaillées":
    st.header("Explorer les Données Brutes")
    
    # Sélecteur de dataset
    dataset = st.selectbox("Sélectionnez un dataset:", ["Flow Urgences", "Capacités SAE"])
    
    if dataset == "Flow Urgences":
        
        if flow is None or len(flow) == 0:
            st.error("❌ Données Flow Urgences non disponibles")
        else:
            # Filtres
            col1, col2, col3 = st.columns(3)
            with col1:
                raison_filter = st.multiselect(
                    "Raison:",
                    flow['raison'].unique(),
                    default=flow['raison'].unique()[:3]
                )
            with col2:
                age_filter = st.multiselect(
                    "Âge:",
                    flow['classe_age'].unique(),
                    default='Tous âges'
                )
            with col3:
                year_filter = st.slider("Année:", int(flow['annee'].min()), int(flow['annee'].max()), 2025)
            
            filtered = flow[
                (flow['raison'].isin(raison_filter)) &
                (flow['classe_age'].isin(age_filter)) &
                (flow['annee'] == year_filter)
            ]
            
            st.write(f"**{len(filtered)} lignes** trouvées")
            st.dataframe(filtered, use_container_width=True, height=500)
            
            # Télécharger
            csv = filtered.to_csv(index=False)
            st.download_button(
                label="📥 Télécharger CSV",
                data=csv,
                file_name=f"flow_urgences_{year_filter}.csv"
            )
    
    else:
        if 'sae' in data:
            sae = data['sae']
            st.dataframe(sae.head(1000), use_container_width=True, height=500)
        else:
            st.info("Données non disponibles")

# ==================== PAGE 5: PARAMÈTRES ====================
elif page == "⚙️ Paramètres":
    st.header("⚙️ Paramètres et Configuration Technique")
    
    st.subheader("📊 État des Données")
    
    cols = st.columns(3)
    
    with cols[0]:
        st.metric("Dataset Flow", f"{len(flow)} lignes" if flow is not None else "❌")
    
    with cols[1]:
        st.metric("Dataset SAE", f"{len(data['sae'])} lignes" if 'sae' in data else "N/A")
    
    with cols[2]:
        st.metric("Mise à jour", f"{datetime.now().strftime('%H:%M')}")
    
    st.subheader("📈 Statistiques Globales")
    
    if flow is not None:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.write("**Raisons de consultation**")
            st.write(f"🏷️ {flow['raison'].nunique()} différentes")
        
        with col2:
            st.write("**Classes d'âge**")
            st.write(f"👥 {flow['classe_age'].nunique()} groupes")
        
        with col3:
            st.write("**Période couverte**")
            st.write(f"📅 {flow['annee'].min():.0f} - {flow['annee'].max():.0f}")
        
        with col4:
            st.write("**Dernière mise à jour**")
            st.write(f"🗓️ {flow['date_semaine'].max().strftime('%d/%m/%Y')}")
    
    st.subheader("🔧 Actions")
    
    if st.button("🔄 Rafraîchir les données"):
        st.cache_data.clear()
        st.success("✅ Cache vidé. Les données seront rechargées.")
    
    # === NOUVELLE SECTION: CHOIX TECHNIQUES ===
    st.subheader("🏗️ Architecture Technique")
    
    with st.expander("**🤖 Modèle de Prédiction - Prophet (Facebook)**", expanded=False):
        st.markdown("""
        #### Pourquoi Prophet?
        
        **Caractéristiques principales:**
        - ✅ **Décomposition de séries temporelles**: Capture tendance, saisonnalité, jours spéciaux
        - ✅ **Gestion des données manquantes**: Robuste avec lacunes dans les données
        - ✅ **Intervalles de confiance automatiques**: IC 95% calculés naturellement
        - ✅ **Adapté aux données médicales**: Effets saisonniers (grippe hiver, allergie été)
        - ✅ **Entraînement rapide**: ~2 min pour 11 pathologies
        
        #### Justification du choix
        
        | Critère | Prophet | ARIMA | Regression |
        |---------|---------|-------|-----------|
        | **Saisonnalité** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
        | **Données manquantes** | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ |
        | **Intervalles confiance** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
        | **Facilité d'usage** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
        | **Production-ready** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
        
        #### Paramètres du modèle
        
        ```python
        Model = Prophet(
            yearly_seasonality=True,      # Capture saisonnalité annuelle (grippe hiver)
            weekly_seasonality=True,      # Capture pics hebdomadaires
            daily_seasonality=False,      # Non applicable (données hebdomadaires)
            interval_width=0.95,          # IC 95% (95% de certitude)
            changepoint_prior_scale=0.05  # Détecte changements majeurs (épidémies)
        )
        ```
        
        #### Performance
        - **Pathologies modélisées**: 11/12 (gestes-auto-infligés: données insuffisantes)
        - **Période d'entraînement**: 2019-2026 (6 ans de données OSCOUR)
        - **Horizon de prédiction**: 30 jours
        - **Temps d'entraînement**: ~2 minutes au démarrage (puis mis en cache)
        """)
    
    with st.expander("**📊 Données Sources - OSCOUR Île-de-France**", expanded=False):
        st.markdown("""
        #### Source officielle
        - **Nom**: OSCOUR (Observatoire de Santé - Couverture du Territoire de Secours)
        - **Fournisseur**: Santé Publique France
        - **Couverture**: Île-de-France (Région parisienne)
        - **Mise à jour**: Hebdomadaire
        - **Période**: 2019-12-30 à 2026-01-19
        
        #### Indicateurs collectés
        
        | Indicateur | Description | Utilisation |
        |-----------|-------------|------------|
        | **Taux passages urgences** | Consultations aux urgences/100k hab/semaine | Prévisions |
        | **Taux hospitalisation** | % passages aboutissant à hospitalisation | Analyse de gravité |
        | **Taux actes SOS médecins** | Interventions SOS médecins/100k hab/semaine | Surcharge extrahospitalière |
        
        #### Pathologies suivies (12)
        1. 🦠 COVID-19
        2. 🦠 Grippe
        3. 👶 Bronchiolite
        4. 🌾 Allergie
        5. 🫁 Asthme
        6. 🤒 IRA (Infections Respiratoires Aigues)
        7. 💨 Bronchite
        8. 🫁 Pneumopathie
        9. 👂 Pathologies ORL
        10. 🤢 Gastro-entérite aiguë
        11. 🚨 Traumatismes
        12. ⚠️ Gestes auto-infligés (données insuffisantes)
        
        #### Stratification des données
        - **Par région**: Île-de-France uniquement
        - **Par classe d'âge**: 8 groupes (0-4, 5-14, 15-44, 45-64, 65-74, 75-84, 85+, Tous)
        - **Granularité temporelle**: Données agrégées par semaine
        """)
    
    with st.expander("**🔍 Analyses Statistiques - Corrélations**", expanded=False):
        st.markdown("""
        #### Méthodologie
        
        **Notebook**: `analyze_correlations.ipynb`
        
        **Approche**:
        - Matrice de corrélation Pearson (12 pathologies × 19 facteurs de risque)
        - Tests d'indépendance (p-value < 0.05)
        - Analyse de lag temporel (corrélation croisée 0-8 semaines)
        - Profils saisonniers (décomposition STL)
        
        #### Facteurs de risque analysés
        
        **Météorologie** (5):
        - Température moyenne (°C)
        - Canicule (T > 30°C)
        - Froid extrême (T < 5°C)
        - Humidité (%)
        - Rayonnement UV
        
        **Circulation virale** (4):
        - Grippe (%)
        - Bronchiolite (%)
        - COVID-19 (%)
        - Virus respiratoires génériques
        
        **Environnement** (5):
        - Pollution particulaires (PM2.5, PM10)
        - Indice allergénique
        - Qualité air (Atmo)
        - Pression atmosphérique
        - Jours avec pluie
        
        **Calendrier** (5):
        - Vacances scolaires
        - Jours fériés
        - Fin de semaine
        - Saison (sinus, cosinus)
        - Semaine dans l'année
        
        #### Résultats clés
        
        **Corrélations très fortes (|r| > 0.7)**:
        - Allergie ↔ Température (r=0.755)
        - Grippe ↔ Froid extrême (r=0.660)
        - Bronchiolite ↔ Saison (r=0.686)
        
        **Lags optimaux**:
        - Grippe → IRA: 5-10 jours
        - Canicule → Gestes auto-infligés: 1-3 jours
        - Changement météo → Asthme: 0-2 jours
        """)
    
    with st.expander("**🛠️ Stack Technique & Dépendances**", expanded=False):
        st.markdown("""
        #### Framework principal
        - **Streamlit 1.32.0+**: Interface web interactive Python
        - **Justification**: Déploiement rapide, rendu natif, réactivité temps réel
        
        #### Data Science & ML
        - **Pandas 3.0.0+**: Manipulation/transformation données
        - **NumPy 2.4.2+**: Calculs numériques vectorisés
        - **Prophet 1.3**: Prévisions séries temporelles (FB/Meta)
        - **Scikit-learn**: Métriques, encodage données
        - **SciPy**: Tests statistiques (p-values, corrélations)
        
        #### Visualisation
        - **Plotly**: Graphiques interactifs (prévisions, heatmaps)
        - **Matplotlib**: Plots statiques (correlations)
        - **Seaborn**: Visualisations statistiques avancées
        
        #### Infrastructure
        - **Python 3.13.11**: Langage principal (support asyncio, typing amélioré)
        - **Virtual Environment (.venv)**: Isolation dépendances
        - **Streamlit Cache**: @st.cache_resource (Prophet models), @st.cache_data (données)
        
        #### Fichiers source
        ```
        ├── app.py                    # Application Streamlit (1304 lignes)
        ├── forecast_simulation.py    # Classe ForecastSimulator (275 lignes)
        ├── analyze_correlations.ipynb # Analyses statistiques
        ├── prepare_dataset.py        # Préprocessing données
        └── data_logiciel/
            └── prepared_flow_urgences_idf.csv (14,687 lignes)
        ```
        """)
    
    with st.expander("**📋 À propos**", expanded=True):
        st.markdown("""
        ### Outil de Gestion Hospitalière - Pitié-Salpêtrière
        
        **Objectif**: Surveillance et prévision des urgences en Île-de-France
        
        **Fonctionnalités principales**:
        - 📊 **Dashboard**: Vue synthétique de l'activité
        - 📈 **Analyse Urgences**: Tendances par pathologie et classe d'âge
        - ⚠️ **Facteurs de Risque**: Monitoring facteurs influençant urgences
        - 🔮 **Prévisions & Simulation**: Prédictions 30j avec ajustements facteurs
        - 📋 **Données Détaillées**: Exploration complète datasets
        
        **Données actuelles**:
        - Période: 2019-12-30 à 2026-01-19 (6+ ans)
        - Source: OSCOUR (Santé Publique France)
        - Granularité: Hebdomadaire par pathologie/âge/région
        - Pathologies: 12 (11 modélisées)
        
        **Dernière mise à jour**: """ + datetime.now().strftime('%d/%m/%Y à %H:%M:%S') + """
        
        ---
        🏥 **Pitié-Salpêtrière** | Tableau de Bord Hospitalier | v2.0 (avec prévisions)
        """)


# Footer
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: gray; font-size: 12px;'>"
    "🏥 Pitié-Salpêtrière | Tableau de Bord Hospitalier | v1.0"
    "</p>",
    unsafe_allow_html=True
)
