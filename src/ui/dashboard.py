"""
Streamlit Web Dashboard

Bu modül, Bulanık Mantık Kripto Al/Sat Sisteminin
interaktif web arayüzünü içerir.

Özellikler:
    - Gerçek zamanlı kripto verisi görüntüleme
    - Teknik göstergeler hesaplama
    - Bulanık mantık karar motoru
    - Üyelik fonksiyonları görselleştirme
    - Risk ve karar göstergeleri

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

# Proje kök dizinini path'e ekle
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Proje modüllerini import et
from src.fuzzy.engine import FuzzyTradingEngine
from src.fuzzy.variables import FuzzyVariables
from src.data.crypto_api import CryptoAPI, MockCryptoAPI
from src.data.indicators import TechnicalIndicators
from src.data.sentiment import SentimentAnalyzer, MockNewsProvider


# ============================================================
# SAYFA YAPILANDIRMASI
# ============================================================

st.set_page_config(
    page_title="🎯 Bulanık Mantık Kripto Al/Sat Sistemi",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# ÖZEL CSS STİLLERİ
# ============================================================

st.markdown("""
<style>
    /* Ana başlık stili */
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0;
        margin-bottom: 2rem;
    }
    
    /* Karar kutusu stilleri */
    .decision-box {
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    
    .decision-buy {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
    }
    
    .decision-sell {
        background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
        color: white;
    }
    
    .decision-hold {
        background: linear-gradient(135deg, #f7971e 0%, #ffd200 100%);
        color: #333;
    }
    
    /* Metrik kutuları */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
    }
    
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    
    /* Risk göstergesi */
    .risk-low { color: #38ef7d; }
    .risk-medium { color: #ffd200; }
    .risk-high { color: #f45c43; }
    .risk-extreme { color: #eb3349; }
    
    /* Sidebar stili */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: white;
    }
    
    /* Buton stilleri */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: transform 0.2s;
    }
    
    .stButton > button:hover {
        transform: scale(1.05);
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# SESSION STATE BAŞLATMA
# ============================================================

def init_session_state():
    """Session state değerlerini başlatır."""
    if 'engine' not in st.session_state:
        st.session_state.engine = FuzzyTradingEngine()
    
    if 'use_mock_data' not in st.session_state:
        st.session_state.use_mock_data = True
    
    if 'selected_coin' not in st.session_state:
        st.session_state.selected_coin = 'bitcoin'
    
    if 'last_result' not in st.session_state:
        st.session_state.last_result = None

init_session_state()


# ============================================================
# YARDIMCI FONKSİYONLAR
# ============================================================

def get_decision_color(decision: str) -> str:
    """Karar için renk döndürür."""
    colors = {
        'GÜÇLÜ AL': '#38ef7d',
        'AL': '#11998e',
        'GÖZLEMLE': '#ffd200',
        'SAT': '#f45c43',
        'GÜÇLÜ SAT': '#eb3349'
    }
    return colors.get(decision, '#667eea')

def get_risk_color(risk: str) -> str:
    """Risk seviyesi için renk döndürür."""
    colors = {
        'DÜŞÜK': '#38ef7d',
        'ORTA': '#ffd200',
        'YÜKSEK': '#f45c43',
        'ÇOK YÜKSEK': '#eb3349'
    }
    return colors.get(risk, '#667eea')

def create_gauge_chart(value: float, title: str, color: str, 
                       min_val: float = 0, max_val: float = 100) -> go.Figure:
    """Gauge (gösterge) grafiği oluşturur."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={'text': title, 'font': {'size': 16, 'color': 'white'}},
        number={'font': {'size': 32, 'color': 'white'}},
        gauge={
            'axis': {'range': [min_val, max_val], 'tickcolor': 'white'},
            'bar': {'color': color},
            'bgcolor': 'rgba(255,255,255,0.1)',
            'borderwidth': 0,
            'steps': [
                {'range': [0, 25], 'color': 'rgba(56, 239, 125, 0.3)'},
                {'range': [25, 50], 'color': 'rgba(255, 210, 0, 0.3)'},
                {'range': [50, 75], 'color': 'rgba(244, 92, 67, 0.3)'},
                {'range': [75, 100], 'color': 'rgba(235, 51, 73, 0.3)'}
            ]
        }
    ))
    
    fig.update_layout(
        height=250,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': 'white'}
    )
    
    return fig

def create_membership_plot(variable, title: str, current_value: float = None) -> go.Figure:
    """Üyelik fonksiyonu grafiği oluşturur."""
    fig = go.Figure()
    
    colors = ['#667eea', '#764ba2', '#38ef7d', '#ffd200', '#f45c43']
    
    for i, term in enumerate(variable.terms):
        mf = variable[term].mf
        fig.add_trace(go.Scatter(
            x=variable.universe,
            y=mf,
            mode='lines',
            name=term.replace('_', ' ').title(),
            line=dict(color=colors[i % len(colors)], width=2),
            fill='tozeroy',
            fillcolor=f'rgba{tuple(list(int(colors[i % len(colors)].lstrip("#")[j:j+2], 16) for j in (0, 2, 4)) + [0.2])}'
        ))
    
    # Mevcut değer çizgisi
    if current_value is not None:
        fig.add_vline(
            x=current_value, 
            line_dash="dash", 
            line_color="white",
            annotation_text=f"Değer: {current_value:.1f}",
            annotation_position="top"
        )
    
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color='white')),
        height=250,
        margin=dict(l=40, r=20, t=40, b=40),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0.1)',
        xaxis=dict(
            title='Değer',
            gridcolor='rgba(255,255,255,0.1)',
            zerolinecolor='rgba(255,255,255,0.2)'
        ),
        yaxis=dict(
            title='Üyelik Derecesi',
            range=[0, 1.1],
            gridcolor='rgba(255,255,255,0.1)',
            zerolinecolor='rgba(255,255,255,0.2)'
        ),
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=-0.3,
            xanchor='center',
            x=0.5,
            font=dict(size=10)
        ),
        font=dict(color='white')
    )
    
    return fig


# ============================================================
# ANA UYGULAMA
# ============================================================

def main():
    """Ana uygulama fonksiyonu."""
    
    # Başlık
    st.markdown('<h1 class="main-header">🎯 Bulanık Mantık Kripto Al/Sat Sistemi</h1>', 
                unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ Ayarlar")
        
        # Coin seçimi
        coins = ['Bitcoin (BTC)', 'Ethereum (ETH)', 'Solana (SOL)', 
                 'Cardano (ADA)', 'Dogecoin (DOGE)']
        selected = st.selectbox("🪙 Kripto Para Seçin:", coins)
        st.session_state.selected_coin = selected.split('(')[1].replace(')', '').lower()
        
        st.markdown("---")
        
        # Manuel giriş modu
        st.markdown("### 📊 Manuel Değer Girişi")
        st.caption("Değerleri manuel olarak ayarlayın veya otomatik hesaplamayı kullanın.")
        
        manual_mode = st.checkbox("Manuel Mod", value=True)
        
        if manual_mode:
            volatility = st.slider(
                "📈 Volatilite (%)", 
                min_value=0, max_value=100, value=35,
                help="Fiyat değişkenliği. Yüksek = daha riskli"
            )
            
            rsi = st.slider(
                "📊 RSI", 
                min_value=0, max_value=100, value=45,
                help="0-30: Aşırı satım, 70-100: Aşırı alım"
            )
            
            sentiment = st.slider(
                "📰 Duygu Skoru", 
                min_value=-1.0, max_value=1.0, value=0.2, step=0.1,
                help="-1: Çok negatif, +1: Çok pozitif"
            )
            
            panic = st.slider(
                "😰 Panik Seviyesi (%)", 
                min_value=0, max_value=100, value=25,
                help="Hacim sıçramasına dayalı panik göstergesi"
            )
        else:
            # Otomatik mod - örnek değerler
            volatility, rsi, sentiment, panic = 35, 45, 0.2, 25
            st.info("Otomatik mod henüz aktif değil. Gerçek API bağlantısı gerektirir.")
        
        st.markdown("---")
        
        # Analiz butonu
        analyze_btn = st.button("🔍 ANALİZ YAP", use_container_width=True)
        
        st.markdown("---")
        
        # Bilgi kutusu
        st.markdown("### ℹ️ Hakkında")
        st.caption("""
        Bu sistem, bulanık mantık kullanarak kripto para 
        al/sat kararları önermektedir. 
        
        **Girdiler:**
        - Volatilite
        - RSI göstergesi
        - Haber duygu analizi
        - Yatırımcı panik seviyesi
        
        **Çıktılar:**
        - Al/Sat/Gözlemle kararı
        - Risk değerlendirmesi
        
        ⚠️ Bu bir yatırım tavsiyesi değildir!
        """)
    
    # Ana içerik
    if analyze_btn or st.session_state.last_result is None:
        # Bulanık mantık motorunu çalıştır
        engine = st.session_state.engine
        result = engine.evaluate(
            volatility=volatility,
            rsi=rsi,
            sentiment=sentiment,
            panic_level=panic
        )
        st.session_state.last_result = result
    
    result = st.session_state.last_result
    
    # Üst kısım: Karar ve Risk
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        decision = result['decision']
        decision_score = result['decision_score']
        decision_emoji = result['decision_emoji']
        decision_color = get_decision_color(decision)
        
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, {decision_color}99 0%, {decision_color}66 100%);
            padding: 2rem;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        ">
            <div style="font-size: 4rem;">{decision_emoji}</div>
            <div style="font-size: 2.5rem; font-weight: 700; color: white;">{decision}</div>
            <div style="font-size: 1.2rem; color: rgba(255,255,255,0.9);">
                Karar Skoru: {decision_score:.1f}/100
            </div>
            <div style="font-size: 0.9rem; color: rgba(255,255,255,0.7); margin-top: 0.5rem;">
                Güven: %{result['confidence']*100:.0f}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        fig = create_gauge_chart(
            result['decision_score'], 
            "Karar Skoru",
            decision_color
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col3:
        risk_color = get_risk_color(result['risk'])
        fig = create_gauge_chart(
            result['risk_score'],
            f"Risk: {result['risk']}",
            risk_color
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Giriş Değerleri Özeti
    st.markdown("### 📊 Mevcut Piyasa Durumu")
    
    metrics_cols = st.columns(4)
    
    with metrics_cols[0]:
        st.metric(
            label="📈 Volatilite",
            value=f"%{volatility}",
            delta="Düşük" if volatility < 30 else ("Yüksek" if volatility > 70 else "Orta")
        )
    
    with metrics_cols[1]:
        rsi_status = "Aşırı Satım" if rsi < 30 else ("Aşırı Alım" if rsi > 70 else "Normal")
        st.metric(
            label="📊 RSI",
            value=f"{rsi}",
            delta=rsi_status
        )
    
    with metrics_cols[2]:
        sent_status = "Pozitif" if sentiment > 0.1 else ("Negatif" if sentiment < -0.1 else "Nötr")
        st.metric(
            label="📰 Duygu",
            value=f"{sentiment:+.2f}",
            delta=sent_status
        )
    
    with metrics_cols[3]:
        panic_status = "Düşük" if panic < 30 else ("Yüksek" if panic > 70 else "Orta")
        st.metric(
            label="😰 Panik",
            value=f"%{panic}",
            delta=panic_status
        )
    
    st.markdown("---")
    
    # Üyelik Fonksiyonları
    st.markdown("### 📐 Üyelik Fonksiyonları")
    st.caption("Giriş değerlerinin bulanık kümelerdeki üyelik dereceleri")
    
    variables = engine.get_variables()
    
    mf_cols = st.columns(2)
    
    with mf_cols[0]:
        fig = create_membership_plot(variables.volatility, "Volatilite", volatility)
        st.plotly_chart(fig, use_container_width=True)
        
        fig = create_membership_plot(variables.rsi, "RSI", rsi)
        st.plotly_chart(fig, use_container_width=True)
    
    with mf_cols[1]:
        fig = create_membership_plot(variables.sentiment, "Duygu Skoru", sentiment)
        st.plotly_chart(fig, use_container_width=True)
        
        fig = create_membership_plot(variables.panic, "Panik Seviyesi", panic)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Çıkış Üyelik Fonksiyonları
    st.markdown("### 🎯 Çıkış Değişkenleri")
    
    out_cols = st.columns(2)
    
    with out_cols[0]:
        fig = create_membership_plot(variables.decision, "Karar", result['decision_score'])
        st.plotly_chart(fig, use_container_width=True)
    
    with out_cols[1]:
        fig = create_membership_plot(variables.risk, "Risk Skoru", result['risk_score'])
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Aktif Kurallar
    st.markdown("### 📋 Aktif Kurallar")
    
    if result.get('active_rules'):
        for rule in result['active_rules']:
            st.info(f"✓ {rule}")
    else:
        st.caption("Aktif kural bilgisi mevcut değil.")
    
    st.markdown("---")
    
    # Üyelik Dereceleri Detayı
    with st.expander("📊 Üyelik Dereceleri Detayı"):
        membership = result.get('membership_degrees', {})
        
        if membership:
            for var_name, degrees in membership.items():
                st.markdown(f"**{var_name.replace('_', ' ').title()}:**")
                cols = st.columns(len(degrees))
                for i, (term, degree) in enumerate(degrees.items()):
                    with cols[i]:
                        st.metric(term.replace('_', ' ').title(), f"{degree:.3f}")
                st.markdown("---")
    
    # Öneri Metni
    st.markdown("### 💡 Sistem Önerisi")
    recommendation = engine.get_recommendation_text(result)
    st.markdown(f"""
    <div style="
        background: rgba(102, 126, 234, 0.1);
        border-left: 4px solid #667eea;
        padding: 1rem 1.5rem;
        border-radius: 0 10px 10px 0;
        margin: 1rem 0;
    ">
        {recommendation.replace(chr(10), '<br>')}
    </div>
    """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: rgba(255,255,255,0.5); font-size: 0.8rem;">
        ⚠️ Bu sistem yalnızca eğitim amaçlıdır. Yatırım tavsiyesi değildir.<br>
        🎓 Bulanık Mantık Dersi Dönem Projesi - 2024-2025 Güz<br>
        Toplam Kural Sayısı: 27
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
