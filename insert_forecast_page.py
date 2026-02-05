"""Script pour insérer la page Prévisions & Simulation dans app.py"""

forecast_page_code = '''# ==================== PAGE 4: PRÉVISIONS & SIMULATION ====================
elif page == "🔮 Prévisions & Simulation":
    st.header("🔮 Prévisions & Simulation - 30 jours")
    st.subheader("Ajustez les facteurs de risque pour simuler les prévisions")
    
    from forecast_simulation import ForecastSimulator
    
    @st.cache_resource
    def load_simulator():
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
                detail_df = forecast.copy()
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

'''

# Lire app.py
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Trouver la position
target = '# ==================== PAGE 4'
if target in content:
    insert_pos = content.find(target)
    if insert_pos != -1:
        new_content = content[:insert_pos] + forecast_page_code + '\n' + content[insert_pos:]
        
        # Renommer les pages suivantes
        new_content = new_content.replace('# ==================== PAGE 5:', '# ==================== PAGE 5:')
        new_content = new_content.replace('# ==================== PAGE 6:', '# ==================== PAGE 6:')
        
        with open('app.py', 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print("✅ Page Prévisions & Simulation insérée avec succès!")
else:
    print("❌ Impossible de trouver la position d'insertion")
