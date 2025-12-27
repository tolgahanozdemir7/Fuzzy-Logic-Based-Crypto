"""
🎯 Bulanık Mantık Kripto Al/Sat Sistemi - Complete Professional Dashboard v4.0

EN KAPSAMLI VE DETAYLI SÜRÜM
- Tüm 7 giriş değişkeni görselleştirme
- Tüm 4 çıkış değişkeni detaylı gösterim
- Üyelik dereceleri grafiği
- XAI açıklamaları
- Gerçek zamanlı piyasa verileri
- Detaylı teknik analiz
- Kural aktivasyonu görselleştirme
- Tam otomatik analiz

Çalıştırma:
    streamlit run src/ui/dashboard.py
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

# Proje kök dizini
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Modül importları
try:
    from src.fuzzy.engine import AdvancedFuzzyTradingEngine
    from src.fuzzy.variables import AdvancedFuzzyVariables
    from src.fuzzy.explainer import FuzzyExplainer
    from src.data.crypto_api import CryptoAPI
    from src.data.indicators import TechnicalIndicators
except ImportError as e:
    st.error(f"❌ Modül yüklenemedi: {e}")
    st.info("Lütfen proje kök dizininden çalıştırın: streamlit run src/ui/dashboard.py")
    st.stop()


# ============================================================
# SAYFA AYARLARI
# ============================================================

st.set_page_config(
    page_title="🎯 Bulanık Mantık Kripto Analiz Sistemi",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "Bulanık Mantık Kripto Al/Sat Sistemi v4.0 - Production Ready"
    }
)


# ============================================================
# KAPSAMLI CSS TASARIM
# ============================================================

st.markdown("""
<style>
    /* === FONTLAR === */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&display=swap');
    
    * { font-family: 'Inter', sans-serif; }
    code, .mono { font-family: 'JetBrains Mono', monospace; }
    
    /* === ANA TEMA === */
    .stApp {
        background: linear-gradient(180deg, #05050a 0%, #0a0a15 50%, #0f0f1a 100%);
    }
    
    /* === HEADER BANNER === */
    .header-banner {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #1a1a2e 100%);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 20px;
        padding: 28px 36px;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
    }
    
    .header-banner::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #6366f1, #8b5cf6, #a855f7, #ec4899);
    }
    
    .header-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    .header-left h1 {
        font-size: 26px;
        font-weight: 800;
        color: #fff;
        margin: 0 0 6px 0;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .header-left p {
        font-size: 13px;
        color: rgba(255,255,255,0.5);
        margin: 0;
    }
    
    .live-indicator {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(16, 185, 129, 0.15);
        color: #10b981;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 600;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }
    
    .live-dot {
        width: 6px;
        height: 6px;
        background: #10b981;
        border-radius: 50%;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.4; }
    }
    
    .price-display {
        text-align: right;
    }
    
    .price-coin {
        font-size: 14px;
        color: rgba(255,255,255,0.6);
        font-weight: 600;
        margin-bottom: 4px;
    }
    
    .price-value {
        font-size: 36px;
        font-weight: 800;
        color: #fff;
        font-family: 'JetBrains Mono', monospace;
    }
    
    .price-change {
        font-size: 14px;
        font-weight: 600;
        margin-top: 4px;
    }
    
    .price-change.positive { color: #10b981; }
    .price-change.negative { color: #ef4444; }
    
    /* === KARAR ANA PANELİ === */
    .main-decision {
        background: linear-gradient(145deg, #1e1e2f 0%, #252538 100%);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 24px;
        padding: 36px;
        text-align: center;
        position: relative;
        overflow: hidden;
    }
    
    .main-decision.buy {
        border-color: rgba(16, 185, 129, 0.3);
        box-shadow: 0 0 60px rgba(16, 185, 129, 0.1);
    }
    
    .main-decision.buy::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #10b981, #34d399);
    }
    
    .main-decision.sell {
        border-color: rgba(239, 68, 68, 0.3);
        box-shadow: 0 0 60px rgba(239, 68, 68, 0.1);
    }
    
    .main-decision.sell::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #ef4444, #f87171);
    }
    
    .main-decision.hold::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #f59e0b, #fbbf24);
    }
    
    .decision-emoji {
        font-size: 72px;
        margin-bottom: 12px;
        filter: drop-shadow(0 4px 12px rgba(0,0,0,0.4));
    }
    
    .decision-text {
        font-size: 36px;
        font-weight: 900;
        color: #fff;
        margin-bottom: 8px;
        letter-spacing: -0.5px;
    }
    
    .decision-score-main {
        font-size: 18px;
        color: rgba(255,255,255,0.7);
        font-weight: 500;
    }
    
    .decision-confidence {
        margin-top: 16px;
        padding-top: 16px;
        border-top: 1px solid rgba(255,255,255,0.1);
        font-size: 15px;
        color: rgba(255,255,255,0.6);
    }
    
    /* === ÇIKIŞ KARTLARI === */
    .output-card {
        background: linear-gradient(145deg, #1a1a28 0%, #1e1e30 100%);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 18px;
        padding: 22px;
        height: 100%;
    }
    
    .output-card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 14px;
    }
    
    .output-card-title {
        font-size: 13px;
        font-weight: 600;
        color: rgba(255,255,255,0.6);
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .output-card-icon {
        font-size: 20px;
    }
    
    .output-card-value {
        font-size: 28px;
        font-weight: 800;
        color: #fff;
        margin-bottom: 4px;
    }
    
    .output-card-score {
        font-size: 13px;
        color: rgba(255,255,255,0.5);
        font-family: 'JetBrains Mono', monospace;
    }
    
    .output-progress {
        margin-top: 14px;
        background: rgba(255,255,255,0.08);
        border-radius: 6px;
        height: 6px;
        overflow: hidden;
    }
    
    .output-progress-fill {
        height: 100%;
        border-radius: 6px;
        transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .fill-green { background: linear-gradient(90deg, #10b981, #34d399); }
    .fill-yellow { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
    .fill-red { background: linear-gradient(90deg, #ef4444, #f87171); }
    .fill-purple { background: linear-gradient(90deg, #8b5cf6, #a78bfa); }
    .fill-blue { background: linear-gradient(90deg, #3b82f6, #60a5fa); }
    
    /* === GİRİŞ DEĞİŞKENLERİ === */
    .input-grid {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        gap: 12px;
        margin: 20px 0;
    }
    
    .input-item {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.05);
        border-radius: 14px;
        padding: 16px 12px;
        text-align: center;
        transition: all 0.2s ease;
    }
    
    .input-item:hover {
        background: rgba(255,255,255,0.05);
        border-color: rgba(99, 102, 241, 0.3);
    }
    
    .input-icon {
        font-size: 22px;
        margin-bottom: 8px;
    }
    
    .input-value {
        font-size: 20px;
        font-weight: 700;
        color: #fff;
        font-family: 'JetBrains Mono', monospace;
    }
    
    .input-label {
        font-size: 10px;
        color: rgba(255,255,255,0.45);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 6px;
    }
    
    /* === SEKSİYON BAŞLIKLARI === */
    .section-header {
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 32px 0 18px 0;
        padding-bottom: 12px;
        border-bottom: 1px solid rgba(255,255,255,0.08);
    }
    
    .section-header h3 {
        font-size: 17px;
        font-weight: 700;
        color: #fff;
        margin: 0;
    }
    
    .section-badge {
        background: rgba(99, 102, 241, 0.15);
        color: #818cf8;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 600;
    }
    
    /* === DETAY SATIRI === */
    .detail-row {
        display: flex;
        justify-content: space-between;
        padding: 12px 0;
        border-bottom: 1px solid rgba(255,255,255,0.04);
    }
    
    .detail-row:last-child {
        border-bottom: none;
    }
    
    .detail-label {
        color: rgba(255,255,255,0.5);
        font-size: 13px;
    }
    
    .detail-value {
        color: #fff;
        font-size: 13px;
        font-weight: 600;
        font-family: 'JetBrains Mono', monospace;
    }
    
    /* === KURAL KARTLARI === */
    .rule-card {
        background: rgba(99, 102, 241, 0.08);
        border-left: 3px solid #6366f1;
        border-radius: 0 10px 10px 0;
        padding: 14px 18px;
        margin: 10px 0;
        font-size: 13px;
        color: rgba(255,255,255,0.85);
        line-height: 1.5;
    }
    
    /* === ÖNERİ KUTUSU === */
    .recommendation-box {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 100%);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 16px;
        padding: 22px;
        margin: 20px 0;
    }
    
    .recommendation-title {
        font-size: 15px;
        font-weight: 700;
        color: #fff;
        margin-bottom: 10px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .recommendation-text {
        font-size: 14px;
        color: rgba(255,255,255,0.75);
        line-height: 1.6;
    }
    
    /* === PİYASA VERİLERİ === */
    .market-stats {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 14px;
        margin: 20px 0;
    }
    
    .market-stat {
        background: rgba(255,255,255,0.02);
        border: 1px solid rgba(255,255,255,0.04);
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }
    
    .market-stat-value {
        font-size: 18px;
        font-weight: 700;
        color: #fff;
        font-family: 'JetBrains Mono', monospace;
    }
    
    .market-stat-label {
        font-size: 11px;
        color: rgba(255,255,255,0.4);
        text-transform: uppercase;
        margin-top: 4px;
    }
    
    /* === SIDEBAR === */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a0a12 0%, #12121c 100%);
    }
    
    [data-testid="stSidebar"] h2 {
        color: #fff !important;
        font-size: 18px !important;
        font-weight: 700 !important;
    }
    
    /* === BUTONLAR === */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 14px 28px;
        font-weight: 700;
        font-size: 14px;
        letter-spacing: 0.3px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(99, 102, 241, 0.4);
    }
    
    /* === TABS === */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: transparent;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(255,255,255,0.03);
        border-radius: 10px;
        color: rgba(255,255,255,0.6);
        padding: 10px 20px;
        border: 1px solid rgba(255,255,255,0.05);
    }
    
    .stTabs [aria-selected="true"] {
        background: rgba(99, 102, 241, 0.15);
        color: #fff;
        border-color: rgba(99, 102, 241, 0.3);
    }
    
    /* === FOOTER === */
    .app-footer {
        text-align: center;
        padding: 28px;
        margin-top: 40px;
        border-top: 1px solid rgba(255,255,255,0.06);
    }
    
    .app-footer p {
        color: rgba(255,255,255,0.35);
        font-size: 12px;
        margin: 4px 0;
    }
    
    /* === EXPANDER === */
    .streamlit-expanderHeader {
        background: rgba(255,255,255,0.03) !important;
        border-radius: 10px !important;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# SESSION STATE
# ============================================================

def init_session():
    """Session state başlatma."""
    defaults = {
        'engine': None,
        'explainer': None,
        'api': None,
        'indicators': None,
        'coin_id': 'bitcoin',
        'result': None,
        'data': None,
        'last_update': None,
        'risk_tolerance': 50,
        'exposure': 25,
        'analysis_count': 0
    }
    
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
    
    # Lazy init
    if st.session_state.engine is None:
        st.session_state.engine = AdvancedFuzzyTradingEngine()
    if st.session_state.explainer is None:
        st.session_state.explainer = FuzzyExplainer()
    if st.session_state.api is None:
        st.session_state.api = CryptoAPI()
    if st.session_state.indicators is None:
        st.session_state.indicators = TechnicalIndicators()

init_session()


# ============================================================
# VERİ FONKSİYONLARI
# ============================================================

def fetch_complete_data(coin_id: str) -> dict:
    """Tüm verileri eksiksiz çeker - SON 1 YIL VERİSİ."""
    try:
        api = CryptoAPI()
        indicators = TechnicalIndicators()
        
        # 1. Fiyat geçmişi (1 yıl = 365 gün - CoinGecko free tier max)
        history = api.get_price_history(coin_id, days=365)
        
        # 2. Anlık fiyat bilgileri
        price_info = api.get_current_price(coin_id)
        
        prices = history['price']
        volumes = history.get('volume', pd.Series([0] * len(prices)))
        
        # 3. Teknik göstergeler
        rsi = indicators.calculate_rsi(prices, period=14)
        volatility = indicators.calculate_volatility(prices, period=20)
        trend = indicators.calculate_trend(prices)
        
        # 4. Fear & Greed Index (Korku/Açgözlülük Endeksi) - GERÇEK VERİ
        try:
            fng = api.get_fear_greed_index()
            fear_greed_value = fng.get('value', 50)
            fear_greed_label = fng.get('value_classification', 'Neutral')
            
            # 0-100 arası değeri -1 ile +1 arasına normalize et
            # 0 = Extreme Fear = -1
            # 50 = Neutral = 0
            # 100 = Extreme Greed = +1
            sentiment_score = (fear_greed_value - 50) / 50
            
            # Pozitif/negatif oranları hesapla
            if fear_greed_value >= 50:
                sentiment_positive = fear_greed_value
                sentiment_negative = 100 - fear_greed_value
            else:
                sentiment_positive = fear_greed_value
                sentiment_negative = 100 - fear_greed_value
        except Exception:
            fear_greed_value = 50
            fear_greed_label = 'Neutral'
            sentiment_score = 0.0
            sentiment_positive = 50
            sentiment_negative = 50
        
        # 5. KAPSAMLI PANİK SEVİYESİ HESAPLAMA
        # Hacim, fiyat düşüşü, volatilite, RSI ve korku endeksine dayalı
        comprehensive_panic = indicators.calculate_comprehensive_panic(
            prices=prices,
            volumes=volumes if volumes.sum() > 0 else None,
            rsi=rsi,
            volatility=volatility,
            fear_greed_index=fear_greed_value
        )
        
        panic_level = comprehensive_panic['panic_level']
        panic_breakdown = comprehensive_panic['breakdown']
        
        # Eski hacim analizi (opsiyonel, detay için)
        if volumes.sum() > 0:
            vol_analysis = indicators.calculate_volume_spike(volumes, lookback_period=20)
            volume_ratio = vol_analysis['ratio']
        else:
            volume_ratio = 1.0
        
        # Bollinger ve MACD
        bollinger = indicators.calculate_bollinger_bands(prices)
        macd = indicators.calculate_macd(prices)
        sma_20 = indicators.calculate_sma(prices, 20)
        ema_20 = indicators.calculate_ema(prices, 20)
        
        # 6. Fiyat değişimleri
        current_price = prices.iloc[-1]
        price_1h_ago = prices.iloc[-2] if len(prices) > 1 else current_price
        price_24h_ago = prices.iloc[-24] if len(prices) > 24 else prices.iloc[0]
        price_7d_ago = prices.iloc[-168] if len(prices) > 168 else prices.iloc[0]
        
        change_1h = ((current_price / price_1h_ago) - 1) * 100
        change_24h = price_info.get('change_24h', ((current_price / price_24h_ago) - 1) * 100)
        change_7d = ((current_price / price_7d_ago) - 1) * 100
        
        return {
            'success': True,
            'coin': coin_id,
            'timestamp': datetime.now(),
            
            # Fiyat verileri
            'price': price_info['price'],
            'change_1h': round(change_1h, 2),
            'change_24h': round(change_24h, 2),
            'change_7d': round(change_7d, 2),
            'volume_24h': price_info.get('volume_24h', 0),
            'market_cap': price_info.get('market_cap', 0),
            
            # Tarihsel veri
            'history': history,
            'prices': prices,
            'volumes': volumes,
            
            # Teknik göstergeler
            'rsi': round(rsi, 2),
            'volatility': round(volatility, 2),
            'trend': round(trend, 2),
            'panic_level': round(panic_level, 2),
            'panic_breakdown': panic_breakdown,  # Panik bileşenleri
            'volume_panic': comprehensive_panic['volume_panic'],
            'price_panic': comprehensive_panic['price_panic'],
            'volatility_panic': comprehensive_panic['volatility_panic'],
            'rsi_panic': comprehensive_panic['rsi_panic'],
            'fear_panic': comprehensive_panic['fear_panic'],
            'volume_ratio': round(volume_ratio, 2),
            
            # Ek göstergeler
            'sma_20': round(sma_20, 2),
            'ema_20': round(ema_20, 2),
            'bollinger_upper': round(bollinger['upper'], 2),
            'bollinger_lower': round(bollinger['lower'], 2),
            'bollinger_position': round(bollinger['position'], 1),
            'macd': round(macd['macd'], 4),
            'macd_signal': round(macd['signal'], 4),
            'macd_trend': macd['trend'],
            
            # Fear & Greed Index (Korku Endeksi)
            'fear_greed_value': fear_greed_value,
            'fear_greed_label': fear_greed_label,
            'sentiment': round(sentiment_score, 3),
            'sentiment_positive': round(sentiment_positive, 1),
            'sentiment_negative': round(sentiment_negative, 1),
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


# ============================================================
# UI RENDER FONKSİYONLARI
# ============================================================

def render_header_banner(data: dict):
    """Header banner render."""
    coin = data['coin'].upper()
    price = data['price']
    change = data['change_24h']
    
    change_class = 'positive' if change >= 0 else 'negative'
    change_sign = '+' if change >= 0 else ''
    
    st.markdown(f'''
    <div class="header-banner">
        <div class="header-row">
            <div class="header-left">
                <h1>
                    🎯 Bulanık Mantık Kripto Analiz Sistemi
                    <span class="live-indicator"><span class="live-dot"></span>CANLI</span>
                </h1>
                <p>Yapay Zeka Destekli Karar Motoru • 59 IF-THEN Kural • 7 Giriş • 4 Çıkış • XAI Destekli</p>
            </div>
            <div class="price-display">
                <div class="price-coin">{coin}</div>
                <div class="price-value">${price:,.2f}</div>
                <div class="price-change {change_class}">{change_sign}{change:.2f}% (24s)</div>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)


def render_market_stats(data: dict):
    """Piyasa istatistikleri render."""
    vol_24h = data['volume_24h']
    mcap = data['market_cap']
    change_1h = data['change_1h']
    change_7d = data['change_7d']
    
    vol_str = f"${vol_24h/1e9:.2f}B" if vol_24h > 1e9 else f"${vol_24h/1e6:.1f}M"
    mcap_str = f"${mcap/1e12:.2f}T" if mcap > 1e12 else f"${mcap/1e9:.1f}B"
    
    c1h_class = 'positive' if change_1h >= 0 else 'negative'
    c7d_class = 'positive' if change_7d >= 0 else 'negative'
    
    # Fear & Greed Index
    fng_value = data.get('fear_greed_value', 50)
    fng_label = data.get('fear_greed_label', 'Neutral')
    
    # FNG rengi
    if fng_value <= 25:
        fng_color = '#ef4444'  # Extreme Fear
    elif fng_value <= 45:
        fng_color = '#f97316'  # Fear
    elif fng_value <= 55:
        fng_color = '#fbbf24'  # Neutral
    elif fng_value <= 75:
        fng_color = '#84cc16'  # Greed
    else:
        fng_color = '#10b981'  # Extreme Greed
    
    st.markdown(f'''
    <div class="market-stats" style="grid-template-columns: repeat(5, 1fr);">
        <div class="market-stat">
            <div class="market-stat-value">{vol_str}</div>
            <div class="market-stat-label">24s Hacim</div>
        </div>
        <div class="market-stat">
            <div class="market-stat-value">{mcap_str}</div>
            <div class="market-stat-label">Piyasa Değeri</div>
        </div>
        <div class="market-stat">
            <div class="market-stat-value" style="color: {'#10b981' if change_1h >= 0 else '#ef4444'}">{'+' if change_1h >= 0 else ''}{change_1h:.2f}%</div>
            <div class="market-stat-label">1 Saat</div>
        </div>
        <div class="market-stat">
            <div class="market-stat-value" style="color: {'#10b981' if change_7d >= 0 else '#ef4444'}">{'+' if change_7d >= 0 else ''}{change_7d:.2f}%</div>
            <div class="market-stat-label">7 Gün</div>
        </div>
        <div class="market-stat">
            <div class="market-stat-value" style="color: {fng_color}">{fng_value}</div>
            <div class="market-stat-label">Korku Endeksi</div>
        </div>
    </div>
    ''', unsafe_allow_html=True)


def render_main_decision(result: dict):
    """Ana karar paneli render."""
    decision = result['decision']
    
    if 'AL' in decision:
        panel_class = 'buy'
        icon = '🚀' if 'GÜÇLÜ' in decision else '📈'
    elif 'SAT' in decision:
        panel_class = 'sell'
        icon = '🔻' if 'GÜÇLÜ' in decision else '📉'
    else:
        panel_class = 'hold'
        icon = '⏸️'
    
    st.markdown(f'''
    <div class="main-decision {panel_class}">
        <div class="decision-emoji">{icon}</div>
        <div class="decision-text">{decision}</div>
        <div class="decision-score-main">Karar Skoru: {result['decision_score']:.1f} / 100</div>
        <div class="decision-confidence">
            {result['confidence_emoji']} Güven Seviyesi: <strong>{result['confidence']}</strong> ({result['confidence_score']:.0f}%)
        </div>
    </div>
    ''', unsafe_allow_html=True)


def render_output_cards(result: dict):
    """4 çıkış kartı render."""
    
    # Risk
    risk_score = result['risk_score']
    risk_fill = 'fill-green' if risk_score < 30 else 'fill-yellow' if risk_score < 60 else 'fill-red'
    
    # Pozisyon
    pos_score = result['position_size_score']
    pos_fill = 'fill-purple'
    
    # Güven
    conf_score = result['confidence_score']
    conf_fill = 'fill-green' if conf_score > 70 else 'fill-yellow' if conf_score > 40 else 'fill-red'
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f'''
        <div class="output-card">
            <div class="output-card-header">
                <span class="output-card-title">Risk Seviyesi</span>
                <span class="output-card-icon">⚠️</span>
            </div>
            <div class="output-card-value">{result['risk']}</div>
            <div class="output-card-score">Skor: {risk_score:.1f}/100</div>
            <div class="output-progress">
                <div class="output-progress-fill {risk_fill}" style="width: {risk_score}%"></div>
            </div>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'''
        <div class="output-card">
            <div class="output-card-header">
                <span class="output-card-title">Pozisyon Boyutu</span>
                <span class="output-card-icon">📐</span>
            </div>
            <div class="output-card-value">{result['position_size']}</div>
            <div class="output-card-score">Önerilen: %{result['position_percentage']} sermaye</div>
            <div class="output-progress">
                <div class="output-progress-fill {pos_fill}" style="width: {pos_score}%"></div>
            </div>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'''
        <div class="output-card">
            <div class="output-card-header">
                <span class="output-card-title">Sinyal Güveni</span>
                <span class="output-card-icon">💡</span>
            </div>
            <div class="output-card-value">{result['confidence']}</div>
            <div class="output-card-score">Güvenilirlik: {conf_score:.0f}%</div>
            <div class="output-progress">
                <div class="output-progress-fill {conf_fill}" style="width: {conf_score}%"></div>
            </div>
        </div>
        ''', unsafe_allow_html=True)


def render_input_variables(data: dict, risk_tol: int, exposure: int):
    """7 giriş değişkeni render."""
    
    # Renk belirleme fonksiyonları
    def rsi_color(v): return '#10b981' if v < 30 else '#ef4444' if v > 70 else '#fbbf24'
    def vol_color(v): return '#10b981' if v < 30 else '#ef4444' if v > 60 else '#fbbf24'
    def trend_icon(v): return '🔼' if v > 20 else '🔽' if v < -20 else '➡️'
    
    # Fear & Greed Index için ikon ve renk
    def fng_icon(v): 
        if v <= 25: return '😱'  # Extreme Fear
        elif v <= 45: return '�'  # Fear
        elif v <= 55: return '😐'  # Neutral
        elif v <= 75: return '�😊'  # Greed
        else: return '🤑'  # Extreme Greed
    
    def fng_color(v):
        if v <= 25: return '#ef4444'  # Extreme Fear - Kırmızı
        elif v <= 45: return '#f97316'  # Fear - Turuncu
        elif v <= 55: return '#fbbf24'  # Neutral - Sarı
        elif v <= 75: return '#84cc16'  # Greed - Açık yeşil
        else: return '#10b981'  # Extreme Greed - Yeşil
    
    st.markdown(f'''
    <div class="input-grid">
        <div class="input-item">
            <div class="input-icon">📊</div>
            <div class="input-value" style="color: {rsi_color(data['rsi'])}">{data['rsi']}</div>
            <div class="input-label">RSI</div>
        </div>
        <div class="input-item">
            <div class="input-icon">📈</div>
            <div class="input-value" style="color: {vol_color(data['volatility'])}">{data['volatility']}%</div>
            <div class="input-label">Volatilite</div>
        </div>
        <div class="input-item">
            <div class="input-icon">{trend_icon(data['trend'])}</div>
            <div class="input-value">{data['trend']:+.0f}</div>
            <div class="input-label">Trend</div>
        </div>
        <div class="input-item">
            <div class="input-icon">{fng_icon(data.get('fear_greed_value', 50))}</div>
            <div class="input-value" style="color: {fng_color(data.get('fear_greed_value', 50))}">{data.get('fear_greed_value', 50)}</div>
            <div class="input-label">Korku End.</div>
        </div>
        <div class="input-item">
            <div class="input-icon">😰</div>
            <div class="input-value">{data['panic_level']}%</div>
            <div class="input-label">Panik</div>
        </div>
        <div class="input-item">
            <div class="input-icon">👤</div>
            <div class="input-value">{risk_tol}</div>
            <div class="input-label">Risk Tol.</div>
        </div>
        <div class="input-item">
            <div class="input-icon">💼</div>
            <div class="input-value">{exposure}%</div>
            <div class="input-label">Exposure</div>
        </div>
    </div>
    ''', unsafe_allow_html=True)


def render_recommendation(result: dict, data: dict):
    """Öneri kutusu render."""
    decision = result['decision']
    
    if 'GÜÇLÜ AL' in decision:
        text = f"🚀 Piyasa koşulları çok uygun! RSI ({data['rsi']}) aşırı satım bölgesinde ve trend olumlu. Agresif pozisyon açmayı düşünebilirsiniz. Önerilen pozisyon boyutu: %{result['position_percentage']} sermaye."
    elif 'AL' in decision:
        text = f"📈 Olumlu sinyaller mevcut. RSI: {data['rsi']}, Trend: {data['trend']:+.0f}. Dikkatli bir şekilde pozisyon açabilirsiniz. Risk yönetimini ihmal etmeyin."
    elif 'GÜÇLÜ SAT' in decision:
        text = f"🔻 Acil çıkış önerilir! Yüksek panik ({data['panic_level']}%) ve olumsuz trend tespit edildi. Pozisyonlarınızı kapatmayı veya stop-loss kullanmayı düşünün."
    elif 'SAT' in decision:
        text = f"📉 Olumsuz sinyaller ağırlıkta. RSI: {data['rsi']}, Volatilite: {data['volatility']}%. Mevcut pozisyonları azaltmayı düşünün."
    else:
        text = f"⏸️ Piyasa belirsiz. RSI ({data['rsi']}) nötr bölgede, trend kararsız ({data['trend']:+.0f}). Yeni pozisyon açmadan önce daha net sinyaller bekleyin."
    
    st.markdown(f'''
    <div class="recommendation-box">
        <div class="recommendation-title">💡 Akıllı Öneri</div>
        <div class="recommendation-text">{text}</div>
    </div>
    ''', unsafe_allow_html=True)


def render_price_chart(data: dict):
    """Fiyat grafiği render."""
    prices = data['prices']
    
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                        vertical_spacing=0.05,
                        row_heights=[0.7, 0.3])
    
    # Fiyat çizgisi
    fig.add_trace(go.Scatter(
        y=prices.values,
        mode='lines',
        name='Fiyat',
        line=dict(color='#6366f1', width=2),
        fill='tozeroy',
        fillcolor='rgba(99, 102, 241, 0.1)'
    ), row=1, col=1)
    
    # Bollinger bantları
    if 'bollinger_upper' in data:
        fig.add_hline(y=data['bollinger_upper'], line_dash='dash', 
                      line_color='rgba(239, 68, 68, 0.5)', row=1, col=1)
        fig.add_hline(y=data['bollinger_lower'], line_dash='dash',
                      line_color='rgba(16, 185, 129, 0.5)', row=1, col=1)
    
    # Hacim
    volumes = data.get('volumes', pd.Series([0] * len(prices)))
    colors = ['#10b981' if prices.iloc[i] >= prices.iloc[i-1] else '#ef4444' 
              for i in range(1, len(prices))]
    colors = ['#6366f1'] + colors
    
    fig.add_trace(go.Bar(
        y=volumes.values,
        name='Hacim',
        marker_color=colors,
        opacity=0.6
    ), row=2, col=1)
    
    fig.update_layout(
        height=450,
        margin=dict(l=20, r=20, t=30, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        showlegend=False,
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', tickformat='$,.0f'),
        xaxis2=dict(showgrid=False),
        yaxis2=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)'),
        font=dict(color='rgba(255,255,255,0.6)')
    )
    
    return fig


def render_technical_details(data: dict):
    """Teknik detaylar render."""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('''
        <div class="output-card">
            <div class="output-card-header">
                <span class="output-card-title">Hareketli Ortalamalar</span>
            </div>
        ''', unsafe_allow_html=True)
        
        st.markdown(f'''
            <div class="detail-row">
                <span class="detail-label">SMA (20)</span>
                <span class="detail-value">${data['sma_20']:,.2f}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">EMA (20)</span>
                <span class="detail-value">${data['ema_20']:,.2f}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Fiyat vs SMA</span>
                <span class="detail-value" style="color: {'#10b981' if data['price'] > data['sma_20'] else '#ef4444'}">
                    {'Üstte ↑' if data['price'] > data['sma_20'] else 'Altta ↓'}
                </span>
            </div>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        st.markdown('''
        <div class="output-card">
            <div class="output-card-header">
                <span class="output-card-title">Bollinger & MACD</span>
            </div>
        ''', unsafe_allow_html=True)
        
        st.markdown(f'''
            <div class="detail-row">
                <span class="detail-label">BB Üst</span>
                <span class="detail-value">${data['bollinger_upper']:,.2f}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">BB Alt</span>
                <span class="detail-value">${data['bollinger_lower']:,.2f}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">MACD Trend</span>
                <span class="detail-value" style="color: {'#10b981' if data['macd_trend'] == 'bullish' else '#ef4444' if data['macd_trend'] == 'bearish' else '#fbbf24'}">
                    {data['macd_trend'].upper()}
                </span>
            </div>
        </div>
        ''', unsafe_allow_html=True)


# ============================================================
# ANA UYGULAMA
# ============================================================

def main():
    """Ana uygulama."""
    
    # === SIDEBAR ===
    with st.sidebar:
        st.markdown("## ⚙️ Kontrol Paneli")
        
        # Coin seçimi
        coins = {
            'Bitcoin (BTC)': 'bitcoin',
            'Ethereum (ETH)': 'ethereum',
            'Solana (SOL)': 'solana',
            'Cardano (ADA)': 'cardano',
            'Ripple (XRP)': 'ripple',
            'Polkadot (DOT)': 'polkadot',
            'Avalanche (AVAX)': 'avalanche-2'
        }
        
        selected = st.selectbox("🪙 Kripto Para", list(coins.keys()))
        coin_id = coins[selected]
        st.session_state.coin_id = coin_id
        
        st.markdown("---")
        
        # Kullanıcı profili
        st.markdown("### 👤 Kullanıcı Girdileri")
        st.caption("Bu değerleri kendi durumunuza göre ayarlayın")
        
        # Slider değişikliğini takip et
        prev_risk = st.session_state.risk_tolerance
        prev_exposure = st.session_state.exposure
        prev_sentiment = st.session_state.get('manual_sentiment', 0.0)
        
        # Risk Toleransı
        risk_tol = st.slider("🎯 Risk Toleransı", 0, 100, st.session_state.risk_tolerance,
                             help="0: Çok konservatif → 100: Çok agresif",
                             key="risk_slider")
        
        # Portföy Durumu
        exposure = st.slider("📊 Portföy Durumu (%)", 0, 100, st.session_state.exposure,
                            help="Sermayenizin kaçı kripto pozisyonunda?",
                            key="exposure_slider")
        
        # Manuel Duygu Girişi
        sentiment = st.slider("😊 Piyasa Duygunuz", -1.0, 1.0, prev_sentiment,
                             step=0.1,
                             help="-1: Çok kötümser → 0: Nötr → +1: Çok iyimser",
                             key="sentiment_slider")
        st.session_state.manual_sentiment = sentiment
        
        st.markdown("---")
        
        # === TEKNİK ANALİZ AĞIRLIĞI ===
        st.markdown("### ⚖️ Analiz Dengesi")
        prev_weight = st.session_state.get('technical_weight', 50)
        
        technical_weight = st.slider(
            "Teknik Analiz Ağırlığı",
            0, 100, prev_weight,
            help="0%: Sadece kullanıcı tercihi → 100%: Sadece teknik analiz",
            key="weight_slider"
        )
        st.session_state.technical_weight = technical_weight
        
        # Ağırlık göstergesi
        if technical_weight >= 70:
            st.caption("📈 Teknik ağırlıklı - Market verileri öncelikli")
        elif technical_weight <= 30:
            st.caption("👤 Kullanıcı ağırlıklı - Kişisel tercihler öncelikli")
        else:
            st.caption("⚖️ Dengeli - Her iki faktör eşit")
        
        # Değişiklik kontrolü
        profile_changed = (risk_tol != prev_risk) or (exposure != prev_exposure) or (sentiment != prev_sentiment) or (technical_weight != prev_weight)
        
        st.session_state.risk_tolerance = risk_tol
        st.session_state.exposure = exposure
        
        # Profil göstergeleri
        col1, col2 = st.columns(2)
        with col1:
            if risk_tol < 35:
                st.caption("🛡️ Konservatif")
            elif risk_tol > 65:
                st.caption("🎯 Agresif")
            else:
                st.caption("⚖️ Dengeli")
        with col2:
            if exposure > 70:
                st.caption("⚠️ Yüksek Poz.")
            elif exposure < 20:
                st.caption("💰 Düşük Poz.")
            else:
                st.caption("📈 Normal Poz.")
        
        st.markdown("---")
        
        # Ana buton
        analyze = st.button("🔍 ANALİZ YAP", use_container_width=True, type="primary")
        
        st.markdown("---")
        
        # Sistem bilgisi
        with st.expander("ℹ️ Sistem Detayları"):
            st.markdown("""
            **7 Giriş Değişkeni:**
            - RSI (14 periyot)
            - Volatilite (20 gün)
            - Trend (EMA crossover)
            - **Korku Endeksi** (Fear & Greed)
            - Panik Seviyesi (Hacim)
            - Risk Toleransı
            - Portföy Exposure
            
            **4 Çıkış Değişkeni:**
            - Karar (Al/Sat/Bekle)
            - Risk Seviyesi
            - Pozisyon Boyutu
            - Güven Seviyesi
            
            **Motor:**
            - 59 IF-THEN Kural
            - Centroid Defuzzification
            - XAI Açıklamalar
            """)
        
        # Debug bilgisi
        if st.session_state.data:
            with st.expander("🔧 Debug Bilgisi"):
                d = st.session_state.data
                st.code(f"""
RSI: {d.get('rsi', 'N/A')}
Volatilite: {d.get('volatility', 'N/A')}%
Trend: {d.get('trend', 'N/A')}
Korku End.: {d.get('fear_greed_value', 'N/A')}
Panik: {d.get('panic_level', 'N/A')}%
Volume Ratio: {d.get('volume_ratio', 'N/A')}
Risk Tol.: {risk_tol}
Exposure: {exposure}%
Timestamp: {d.get('timestamp', 'N/A')}
                """)
        
        # Son güncelleme
        if st.session_state.last_update:
            st.success(f"✅ Son: {st.session_state.last_update.strftime('%H:%M:%S')}")
    
    # === ANA ANALİZ ===
    # Profil değişti ve veri varsa, sadece motoru yeniden çalıştır
    if profile_changed and st.session_state.data:
        data = st.session_state.data
        try:
            result = st.session_state.engine.evaluate(
                volatility=data['volatility'],
                rsi=data['rsi'],
                sentiment=st.session_state.get('manual_sentiment', 0.0),
                panic_level=data['panic_level'],
                trend=data['trend'],
                user_risk_tolerance=risk_tol,
                portfolio_exposure=exposure,
                technical_weight=technical_weight
            )
            st.session_state.result = result
            st.session_state.last_update = datetime.now()
            # Slider değişikliğinde sayfayı yenile
            st.rerun()
        except Exception as e:
            st.error(f"❌ Motor hatası: {e}")
    
    # Yeni analiz butonu tıklandı
    if analyze:
        with st.spinner("🔄 Veriler çekiliyor ve analiz yapılıyor..."):
            try:
                data = fetch_complete_data(coin_id)
                
                if not data.get('success', False):
                    st.error(f"❌ Veri hatası: {data.get('error', 'API bağlantı sorunu')}")
                    st.stop()
                
                # Bulanık mantık çalıştır
                result = st.session_state.engine.evaluate(
                    volatility=data['volatility'],
                    rsi=data['rsi'],
                    sentiment=st.session_state.get('manual_sentiment', 0.0),
                    panic_level=data['panic_level'],
                    trend=data['trend'],
                    user_risk_tolerance=risk_tol,
                    portfolio_exposure=exposure,
                    technical_weight=technical_weight
                )
                
                st.session_state.result = result
                st.session_state.data = data
                st.session_state.last_update = datetime.now()
                st.session_state.analysis_count += 1
                
                # Sayfayı yeniden yükle (sonuçları göstermek için)
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Analiz hatası: {e}")
                st.stop()
    
    # İlk yükleme - otomatik analiz
    elif st.session_state.result is None:
        with st.spinner("🔄 İlk analiz yapılıyor..."):
            try:
                data = fetch_complete_data(coin_id)
                
                if not data.get('success', False):
                    st.warning("⚠️ Veri çekilemedi. Lütfen 'ANALİZ YAP' butonuna tıklayın.")
                    return
                
                result = st.session_state.engine.evaluate(
                    volatility=data['volatility'],
                    rsi=data['rsi'],
                    sentiment=st.session_state.get('manual_sentiment', 0.0),
                    panic_level=data['panic_level'],
                    trend=data['trend'],
                    user_risk_tolerance=risk_tol,
                    portfolio_exposure=exposure,
                    technical_weight=technical_weight
                )
                
                st.session_state.result = result
                st.session_state.data = data
                st.session_state.last_update = datetime.now()
                st.session_state.analysis_count += 1
            except Exception as e:
                st.warning(f"⚠️ İlk yükleme hatası: {e}")
                return
    
    result = st.session_state.result
    data = st.session_state.data
    
    if not result or not data:
        st.info("👆 Analiz başlatmak için sol panelden 'ANALİZ YAP' butonuna tıklayın")
        return
    
    # === RENDER ===
    
    # Header
    render_header_banner(data)
    
    # Piyasa istatistikleri
    render_market_stats(data)
    
    # Ana karar ve çıkışlar
    col1, col2 = st.columns([1, 2])
    
    with col1:
        render_main_decision(result)
    
    with col2:
        st.markdown('<div class="section-header"><h3>📤 Sistem Çıkışları</h3><span class="section-badge">4 Değişken</span></div>', unsafe_allow_html=True)
        render_output_cards(result)
    
    # 7 Giriş değişkeni
    st.markdown('<div class="section-header"><h3>📥 Giriş Değişkenleri</h3><span class="section-badge">7 Değişken</span></div>', unsafe_allow_html=True)
    render_input_variables(data, risk_tol, exposure)
    
    # Öneri
    render_recommendation(result, data)
    
    # Sekmeler
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Grafik", "📊 Teknik Analiz", "🔥 Aktif Kurallar", "📝 Detaylı Rapor"])
    
    with tab1:
        fig = render_price_chart(data)
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        render_technical_details(data)
        
        # Duygu analizi
        st.markdown('<div class="section-header"><h3>📰 Duygu Analizi</h3></div>', unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Genel Duygu", f"{data['sentiment']:+.2f}")
        with col2:
            st.metric("Pozitif", f"%{data['sentiment_positive']:.1f}")
        with col3:
            st.metric("Negatif", f"%{data['sentiment_negative']:.1f}")
    
    with tab3:
        rules = result.get('active_rules', [])
        if rules:
            for rule in rules:
                st.markdown(f'<div class="rule-card">{rule}</div>', unsafe_allow_html=True)
        else:
            st.info("Aktif kural detayları motor çıktısından alınır.")
            
        # Üyelik dereceleri
        st.markdown('<div class="section-header"><h3>📊 Üyelik Dereceleri</h3></div>', unsafe_allow_html=True)
        membership = result.get('membership_degrees', {})
        if membership:
            for var, degrees in membership.items():
                with st.expander(f"📌 {var.upper()}"):
                    for term, value in degrees.items():
                        st.progress(value, text=f"{term}: {value:.3f}")
    
    with tab4:
        st.markdown("### 📝 Detaylı Analiz Raporu")
        
        st.markdown(f"""
        **Analiz Zamanı:** {st.session_state.last_update.strftime('%Y-%m-%d %H:%M:%S')}
        
        **Seçilen Coin:** {data['coin'].upper()}
        
        **Anlık Fiyat:** ${data['price']:,.2f}
        
        ---
        
        #### 📥 Giriş Değerleri
        | Değişken | Değer | Yorumlama |
        |----------|-------|-----------|
        | RSI | {data['rsi']} | {'Aşırı Satım' if data['rsi'] < 30 else 'Aşırı Alım' if data['rsi'] > 70 else 'Nötr'} |
        | Volatilite | {data['volatility']}% | {'Düşük' if data['volatility'] < 30 else 'Yüksek' if data['volatility'] > 60 else 'Orta'} |
        | Trend | {data['trend']:+.0f} | {'Güçlü Yükseliş' if data['trend'] > 50 else 'Yükseliş' if data['trend'] > 20 else 'Güçlü Düşüş' if data['trend'] < -50 else 'Düşüş' if data['trend'] < -20 else 'Yatay'} |
        | Duygu | {data['sentiment']:+.2f} | {'Pozitif' if data['sentiment'] > 0.2 else 'Negatif' if data['sentiment'] < -0.2 else 'Nötr'} |
        | Panik | {data['panic_level']}% | {'Düşük' if data['panic_level'] < 30 else 'Yüksek' if data['panic_level'] > 60 else 'Orta'} |
        | Risk Toleransı | {risk_tol} | {'Konservatif' if risk_tol < 35 else 'Agresif' if risk_tol > 65 else 'Dengeli'} |
        | Exposure | {exposure}% | {'Düşük' if exposure < 25 else 'Yüksek' if exposure > 70 else 'Orta'} |
        
        ---
        
        #### 📤 Çıkış Değerleri
        | Çıkış | Değer | Skor |
        |-------|-------|------|
        | Karar | {result['decision']} | {result['decision_score']:.1f}/100 |
        | Risk | {result['risk']} | {result['risk_score']:.1f}/100 |
        | Pozisyon | {result['position_size']} | %{result['position_percentage']} |
        | Güven | {result['confidence']} | {result['confidence_score']:.0f}% |
        """)
    
    # Footer
    st.markdown('''
    <div class="app-footer">
        <p>⚠️ Bu sistem yatırım tavsiyesi vermez. Kararlarınızı kendi araştırmanıza dayandırın.</p>
        <p>Bulanık Mantık Kripto Al/Sat Sistemi v4.0 • 59 Kural • 7 Giriş • 4 Çıkış • Production Ready</p>
    </div>
    ''', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
