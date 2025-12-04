"""
Haber Duygu Analizi (Sentiment Analysis)

Bu modül, kripto para ile ilgili haberlerin duygu analizini yapar.
VADER ve TextBlob kütüphanelerini kullanarak haberlerin
pozitif, negatif veya nötr olduğunu belirler.

Kullanım:
    analyzer = SentimentAnalyzer()
    score = analyzer.analyze("Bitcoin reaches new all-time high!")
    print(score)  # 0.8 (pozitif)

Veri Kaynakları:
    - CryptoPanic API (kripto haberleri)
    - Manuel metin girişi
"""

import re
from typing import List, Dict, Union, Optional
from datetime import datetime


class SentimentAnalyzer:
    """
    Kripto haberlerinin duygu analizini yapan sınıf.
    
    VADER (Valence Aware Dictionary and sEntiment Reasoner) ve
    TextBlob kütüphanelerini kullanarak duygu skoru üretir.
    
    Attributes:
        analyzer_type: Kullanılan analiz yöntemi ('vader' veya 'textblob')
        crypto_lexicon: Kripto-spesifik duygu kelimeleri
    """
    
    # Kripto-spesifik pozitif kelimeler
    CRYPTO_POSITIVE = [
        'bullish', 'moon', 'pump', 'rally', 'surge', 'soar', 'breakout',
        'adoption', 'partnership', 'institutional', 'accumulation',
        'halving', 'upgrade', 'launch', 'milestone', 'record', 'ath',
        'all-time high', 'buy signal', 'green', 'profit', 'gains',
        'hodl', 'diamond hands', 'to the moon', 'rocket', 'lambo',
        'yükseliş', 'boğa', 'artış', 'rekor', 'kazanç', 'fırsat'
    ]
    
    # Kripto-spesifik negatif kelimeler
    CRYPTO_NEGATIVE = [
        'bearish', 'crash', 'dump', 'plunge', 'collapse', 'sell-off',
        'ban', 'regulation', 'hack', 'scam', 'fraud', 'rug pull',
        'fud', 'fear', 'panic', 'liquidation', 'margin call', 'rekt',
        'capitulation', 'blood', 'red', 'correction', 'bubble', 'ponzi',
        'sec', 'lawsuit', 'investigation', 'crackdown', 'warning',
        'düşüş', 'ayı', 'çöküş', 'panik', 'kayıp', 'yasak', 'dolandırıcılık'
    ]
    
    def __init__(self, analyzer_type: str = 'vader'):
        """
        Duygu analizcisini başlatır.
        
        Args:
            analyzer_type: 'vader' veya 'textblob'
        """
        self.analyzer_type = analyzer_type
        self._vader = None
        self._textblob = None
        
        # Analizciyi başlat
        if analyzer_type == 'vader':
            self._init_vader()
        elif analyzer_type == 'textblob':
            self._init_textblob()
        else:
            # Her ikisini de başlatmaya çalış
            try:
                self._init_vader()
            except:
                self._init_textblob()
    
    def _init_vader(self):
        """VADER sentiment analizcisini başlatır."""
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            self._vader = SentimentIntensityAnalyzer()
            
            # Kripto terimlerini lexicon'a ekle
            for word in self.CRYPTO_POSITIVE:
                self._vader.lexicon[word] = 2.5
            for word in self.CRYPTO_NEGATIVE:
                self._vader.lexicon[word] = -2.5
                
        except ImportError:
            print("VADER yüklenemedi. pip install vaderSentiment")
            self._vader = None
    
    def _init_textblob(self):
        """TextBlob analizcisini başlatır."""
        try:
            from textblob import TextBlob
            self._textblob = TextBlob
        except ImportError:
            print("TextBlob yüklenemedi. pip install textblob")
            self._textblob = None
    
    def _preprocess_text(self, text: str) -> str:
        """Metni ön işlemden geçirir."""
        # Küçük harfe çevir
        text = text.lower()
        
        # URL'leri kaldır
        text = re.sub(r'http\S+|www\S+', '', text)
        
        # Özel karakterleri temizle (emoji hariç)
        text = re.sub(r'[^\w\s#@$]', ' ', text)
        
        # Fazla boşlukları temizle
        text = ' '.join(text.split())
        
        return text
    
    def analyze(self, text: str) -> float:
        """
        Tek bir metin için duygu skoru hesaplar.
        
        Args:
            text: Analiz edilecek metin
        
        Returns:
            float: Duygu skoru (-1: çok negatif, +1: çok pozitif)
        """
        if not text or not text.strip():
            return 0.0
        
        # Metni ön işle
        processed_text = self._preprocess_text(text)
        
        # VADER ile analiz
        if self._vader:
            scores = self._vader.polarity_scores(processed_text)
            return round(scores['compound'], 3)
        
        # TextBlob ile analiz
        if self._textblob:
            blob = self._textblob(processed_text)
            # TextBlob polarity: -1 ile +1 arası
            return round(blob.sentiment.polarity, 3)
        
        # Basit kelime bazlı analiz (fallback)
        return self._simple_analysis(processed_text)
    
    def _simple_analysis(self, text: str) -> float:
        """Basit kelime bazlı duygu analizi (fallback)."""
        words = text.lower().split()
        
        positive_count = sum(1 for w in words if w in self.CRYPTO_POSITIVE)
        negative_count = sum(1 for w in words if w in self.CRYPTO_NEGATIVE)
        
        total = positive_count + negative_count
        if total == 0:
            return 0.0
        
        score = (positive_count - negative_count) / total
        return round(score, 3)
    
    def analyze_batch(self, texts: List[str]) -> List[float]:
        """
        Birden fazla metin için duygu skoru hesaplar.
        
        Args:
            texts: Metin listesi
        
        Returns:
            list: Duygu skorları listesi
        """
        return [self.analyze(text) for text in texts]
    
    def get_aggregate_sentiment(self, texts: List[str],
                                 weights: List[float] = None) -> Dict:
        """
        Birden fazla metnin toplam duygu analizini yapar.
        
        Args:
            texts: Metin listesi
            weights: Her metin için ağırlık (opsiyonel)
        
        Returns:
            dict: Toplam duygu analizi
                - average: Ortalama skor
                - weighted_average: Ağırlıklı ortalama (weight varsa)
                - positive_ratio: Pozitif metin oranı
                - negative_ratio: Negatif metin oranı
                - neutral_ratio: Nötr metin oranı
                - dominant_sentiment: Baskın duygu
        """
        if not texts:
            return {
                'average': 0.0,
                'weighted_average': 0.0,
                'positive_ratio': 0.0,
                'negative_ratio': 0.0,
                'neutral_ratio': 1.0,
                'dominant_sentiment': 'neutral',
                'sample_count': 0
            }
        
        scores = self.analyze_batch(texts)
        
        # Kategorilere ayır
        positive = [s for s in scores if s > 0.1]
        negative = [s for s in scores if s < -0.1]
        neutral = [s for s in scores if -0.1 <= s <= 0.1]
        
        n = len(scores)
        
        # Ağırlıklı ortalama
        if weights:
            weighted_sum = sum(s * w for s, w in zip(scores, weights))
            weight_total = sum(weights)
            weighted_avg = weighted_sum / weight_total if weight_total > 0 else 0
        else:
            weighted_avg = sum(scores) / n
        
        # Baskın duyguyu belirle
        ratios = {
            'positive': len(positive) / n,
            'negative': len(negative) / n,
            'neutral': len(neutral) / n
        }
        dominant = max(ratios, key=ratios.get)
        
        return {
            'average': round(sum(scores) / n, 3),
            'weighted_average': round(weighted_avg, 3),
            'positive_ratio': round(len(positive) / n, 3),
            'negative_ratio': round(len(negative) / n, 3),
            'neutral_ratio': round(len(neutral) / n, 3),
            'dominant_sentiment': dominant,
            'sample_count': n,
            'scores': scores
        }
    
    def get_sentiment_label(self, score: float) -> str:
        """
        Duygu skorundan etiket döndürür.
        
        Args:
            score: Duygu skoru (-1 ile +1 arası)
        
        Returns:
            str: Duygu etiketi
        """
        if score > 0.5:
            return 'Çok Pozitif 😊'
        elif score > 0.1:
            return 'Pozitif 🙂'
        elif score > -0.1:
            return 'Nötr 😐'
        elif score > -0.5:
            return 'Negatif 😟'
        else:
            return 'Çok Negatif 😨'
    
    def get_sentiment_emoji(self, score: float) -> str:
        """Duygu skoruna göre emoji döndürür."""
        if score > 0.5:
            return '🚀'
        elif score > 0.1:
            return '📈'
        elif score > -0.1:
            return '➡️'
        elif score > -0.5:
            return '📉'
        else:
            return '💥'


class MockNewsProvider:
    """
    Test için örnek haber verisi sağlayan sınıf.
    Gerçek API olmadan test yapılabilir.
    """
    
    SAMPLE_NEWS = [
        {
            'title': 'Bitcoin ETF approved by SEC, market rallies to new highs',
            'sentiment': 'positive',
            'expected_score': 0.7
        },
        {
            'title': 'Major crypto exchange hacked, millions lost',
            'sentiment': 'negative',
            'expected_score': -0.7
        },
        {
            'title': 'Bitcoin price remains stable around $45,000',
            'sentiment': 'neutral',
            'expected_score': 0.0
        },
        {
            'title': 'Institutional investors accumulating, bullish momentum building',
            'sentiment': 'positive',
            'expected_score': 0.6
        },
        {
            'title': 'Regulatory crackdown fears cause market panic and sell-off',
            'sentiment': 'negative',
            'expected_score': -0.8
        },
        {
            'title': 'New partnership announced between major tech company and blockchain project',
            'sentiment': 'positive',
            'expected_score': 0.5
        },
        {
            'title': 'Market correction continues as investors take profits',
            'sentiment': 'negative',
            'expected_score': -0.3
        },
        {
            'title': 'Trading volume increases as market consolidates',
            'sentiment': 'neutral',
            'expected_score': 0.1
        }
    ]
    
    def get_sample_news(self, count: int = 5) -> List[Dict]:
        """Örnek haber listesi döndürür."""
        import random
        return random.sample(self.SAMPLE_NEWS, min(count, len(self.SAMPLE_NEWS)))
    
    def get_all_news(self) -> List[Dict]:
        """Tüm örnek haberleri döndürür."""
        return self.SAMPLE_NEWS


def demo_sentiment_analysis():
    """Duygu analizi demo fonksiyonu."""
    print("=" * 60)
    print("DUYGU ANALİZİ DEMO")
    print("=" * 60)
    
    analyzer = SentimentAnalyzer()
    news_provider = MockNewsProvider()
    
    print("\nÖrnek Haberler ve Duygu Skorları:")
    print("-" * 60)
    
    all_news = news_provider.get_all_news()
    texts = []
    
    for news in all_news:
        title = news['title']
        score = analyzer.analyze(title)
        label = analyzer.get_sentiment_label(score)
        emoji = analyzer.get_sentiment_emoji(score)
        
        print(f"\n📰 {title}")
        print(f"   Skor: {score:+.3f} | {label} {emoji}")
        print(f"   Beklenen: {news['expected_score']:+.1f} ({news['sentiment']})")
        
        texts.append(title)
    
    print("\n" + "=" * 60)
    print("TOPLU ANALİZ")
    print("=" * 60)
    
    aggregate = analyzer.get_aggregate_sentiment(texts)
    
    print(f"\nOrtalama Skor: {aggregate['average']:+.3f}")
    print(f"Pozitif Haber Oranı: %{aggregate['positive_ratio']*100:.0f}")
    print(f"Negatif Haber Oranı: %{aggregate['negative_ratio']*100:.0f}")
    print(f"Nötr Haber Oranı: %{aggregate['neutral_ratio']*100:.0f}")
    print(f"Baskın Duygu: {aggregate['dominant_sentiment'].upper()}")


if __name__ == "__main__":
    demo_sentiment_analysis()
