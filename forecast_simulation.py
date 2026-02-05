"""
🔮 Script de Prévision des Urgences avec Facteurs de Risque
Utilise Prophet pour générer des prévisions 1 mois avec ajustements basés sur les facteurs de risque
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

try:
    from prophet import Prophet
except ImportError:
    print("⚠️ Prophet not installed. Install with: pip install prophet")
    Prophet = None

class ForecastSimulator:
    """
    Classe pour générer des prévisions avec simulation de facteurs de risque
    """
    
    def __init__(self, data_path='data_logiciel/prepared_flow_urgences_idf.csv'):
        """
        Initialiser le simulateur avec les données OSCOUR
        
        Args:
            data_path: chemin vers les données flow urgences
        """
        self.data_path = data_path
        self.df = None
        self.models = {}
        self.forecasts = {}
        self.load_data()
    
    def load_data(self):
        """Charger et préparer les données"""
        self.df = pd.read_csv(self.data_path)
        self.df['date'] = pd.to_datetime(self.df['date_semaine'])
        self.df = self.df.sort_values('date')
    
    def prepare_prophet_data(self, pathologie):
        """
        Préparer les données pour Prophet pour une pathologie donnée
        
        Args:
            pathologie: nom de la pathologie
            
        Returns:
            DataFrame avec colonnes 'ds' (date) et 'y' (target)
        """
        patho_data = self.df[self.df['raison'].str.lower() == pathologie.lower()].copy()
        patho_data = patho_data.groupby('date')['taux_passages_urgences'].mean().reset_index()
        patho_data.columns = ['ds', 'y']
        patho_data = patho_data.sort_values('ds')
        return patho_data
    
    def train_model(self, pathologie, verbose=False):
        """
        Entraîner un modèle Prophet pour une pathologie
        
        Args:
            pathologie: nom de la pathologie
            verbose: afficher les détails
            
        Returns:
            Modèle Prophet entraîné
        """
        if Prophet is None:
            return None
        
        # Préparer les données
        patho_data = self.prepare_prophet_data(pathologie)
        
        if len(patho_data) < 10:
            return None
        
        # Créer et entraîner le modèle SANS regresseurs externes
        model = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=True,
            daily_seasonality=False,
            interval_width=0.95,
            changepoint_prior_scale=0.05
        )
        
        try:
            model.fit(patho_data)
            return model
        except Exception as e:
            return None
    
    def train_all_pathologies(self):
        """Entraîner les modèles pour toutes les pathologies"""
        pathologies = self.df['raison'].unique()
        
        for patho in sorted(pathologies):
            model = self.train_model(patho)
            if model is not None:
                self.models[patho]= model
    
    def forecast_with_factors(self, pathologie, periods=28, factors=None):
        """
        Générer une prévision avec ajustement des facteurs de risque
        
        Args:
            pathologie: nom de la pathologie
            periods: nombre de jours à prévoir (défaut 28)
            factors: dict avec facteurs de risque
            
        Returns:
            DataFrame avec prévisions
        """
        if pathologie not in self.models:
            return None
        
        model = self.models[pathologie]
        
        # Facteurs par défaut (normaux)
        if factors is None:
            factors = {
                'temperature': 12.0,
                'grippe_circ': 30.0,
                'pollution': 50.0,
                'allergie_circ': 40.0
            }
        
        # Créer les périodes futures (en semaines)
        future = model.make_future_dataframe(periods=periods//7 + 1)
        
        # Générer la prévision SANS regresseurs
        forecast = model.predict(future)
        
        # Garder les colonnes pertinentes
        forecast = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].copy()
        forecast.columns = ['date', 'forecast', 'lower_bound', 'upper_bound']
        
        # Filtrer uniquement les futures périodes
        today = self.df['date'].max()
        forecast = forecast[forecast['date'] > today].reset_index(drop=True)
        
        # Ajouter des ajustements basés sur les facteurs
        forecast = self._apply_risk_adjustments(pathologie, forecast, factors)
        
        return forecast
        return forecast
    
    def _apply_risk_adjustments(self, pathologie, forecast, factors):
        """
        Appliquer des ajustements basés sur les facteurs de risque connus
        
        Args:
            pathologie: nom de la pathologie
            forecast: DataFrame des prévisions
            factors: dict des facteurs
            
        Returns:
            DataFrame ajusté
        """
        patho_lower = pathologie.lower()
        adjustment_factor = 1.0
        
        # Ajustements spécifiques par pathologie et facteurs
        
        # Grippe
        if 'grippe' in patho_lower:
            adjustment_factor *= 1.0 + (factors.get('grippe_circ', 30) - 30) / 100 * 0.5
        
        # IRA (Infections Respiratoires Aigues)
        if 'ira' in patho_lower:
            temp = factors.get('temperature', 12)
            # Plus froid = plus d'IRA
            if temp < 5:
                adjustment_factor *= 1.3
            elif temp < 10:
                adjustment_factor *= 1.15
            elif temp > 25:
                adjustment_factor *= 0.7
            
            # Pollution augmente IRA
            adjustment_factor *= 1.0 + (factors.get('pollution', 50) - 50) / 100 * 0.3
        
        # Allergie
        if 'allergie' in patho_lower:
            # Plus chaud + plus de pollen = plus d'allergie
            temp = factors.get('temperature', 12)
            if temp > 20:
                adjustment_factor *= 1.0 + (temp - 20) / 5 * 0.2
            
            adjustment_factor *= 1.0 + (factors.get('allergie_circ', 40) - 40) / 100 * 0.4
        
        # Bronchiolite
        if 'bronchiolite' in patho_lower:
            temp = factors.get('temperature', 12)
            # Hiver (froid) augmente bronchiolite
            if temp < 10:
                adjustment_factor *= 1.2
        
        # Bronchite
        if 'bronchite' in patho_lower:
            adjustment_factor *= 1.0 + (factors.get('pollution', 50) - 50) / 100 * 0.4
        
        # Asthme
        if 'asthme' in patho_lower:
            adjustment_factor *= 1.0 + (factors.get('pollution', 50) - 50) / 100 * 0.3
            adjustment_factor *= 1.0 + (factors.get('allergie_circ', 40) - 40) / 100 * 0.2
        
        # Appliquer l'ajustement
        forecast['forecast'] = forecast['forecast'] * adjustment_factor
        forecast['lower_bound'] = forecast['lower_bound'] * adjustment_factor
        forecast['upper_bound'] = forecast['upper_bound'] * adjustment_factor
        
        return forecast
    
    def get_all_pathologies(self):
        """Retourner la liste de toutes les pathologies"""
        return sorted(self.df['raison'].unique().tolist())
    
    def get_trained_pathologies(self):
        """Retourner la liste des pathologies avec modèles entraînés"""
        return sorted(self.models.keys())
    
    def get_last_date(self):
        """Retourner la dernière date des données"""
        return self.df['date'].max()


# Fonction utilitaire pour créer un simulateur singleton
_simulator = None

def get_simulator():
    """Obtenir ou créer l'instance du simulateur"""
    global _simulator
    if _simulator is None:
        _simulator = ForecastSimulator()
        _simulator.train_all_pathologies()
    return _simulator


if __name__ == "__main__":
    # Test du simulateur
    print("🔮 Test du Simulateur de Prévisions")
    print("=" * 60)
    
    sim = ForecastSimulator()
    sim.train_all_pathologies()
    
    # Tester avec la grippe
    print("\n📊 Prévision GRIPPE (scénario normal):")
    forecast_normal = sim.forecast_with_factors('grippe')
    if forecast_normal is not None:
        print(forecast_normal.head(10))
    
    print("\n📊 Prévision GRIPPE (épidémie à 80%):")
    forecast_epidemic = sim.forecast_with_factors('grippe', factors={'grippe_circ': 80})
    if forecast_epidemic is not None:
        print(forecast_epidemic.head(10))
    
    print("\n✅ Test terminé!")
