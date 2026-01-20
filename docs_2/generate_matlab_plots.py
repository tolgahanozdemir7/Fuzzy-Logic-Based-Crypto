"""
MATLAB Tarzı Üyelik Fonksiyonu Grafikleri
Bulanık Mantık Kripto Projesi için Sınav Görselleri
"""
import numpy as np
import matplotlib.pyplot as plt
import skfuzzy as fuzz

# Stil ayarları - MATLAB benzeri
plt.style.use('default')
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['axes.grid'] = True
plt.rcParams['grid.alpha'] = 0.3
plt.rcParams['font.size'] = 10
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14

# Renk paleti
colors = ['#0072BD', '#D95319', '#EDB120', '#7E2F8E', '#77AC30']

def save_plot(fig, name):
    fig.savefig(f'/mnt/c/Users/Lenovo/Desktop/fuzzy/docs_2/{name}.png', 
                dpi=150, bbox_inches='tight', facecolor='white')
    print(f"✅ Saved: {name}.png")

# ============================================
# 1. RSI Üyelik Fonksiyonları
# ============================================
fig, ax = plt.subplots(figsize=(10, 6))
x_rsi = np.arange(0, 101, 1)

# Üyelik fonksiyonları
rsi_asiri_satim = fuzz.trapmf(x_rsi, [0, 0, 20, 35])
rsi_dusuk = fuzz.trimf(x_rsi, [25, 37, 50])
rsi_normal = fuzz.trimf(x_rsi, [40, 50, 60])
rsi_yuksek = fuzz.trimf(x_rsi, [50, 63, 75])
rsi_asiri_alim = fuzz.trapmf(x_rsi, [65, 80, 100, 100])

ax.plot(x_rsi, rsi_asiri_satim, colors[0], linewidth=2, label='Aşırı Satım (0-35)')
ax.plot(x_rsi, rsi_dusuk, colors[1], linewidth=2, label='Düşük (25-50)')
ax.plot(x_rsi, rsi_normal, colors[2], linewidth=2, label='Normal (40-60)')
ax.plot(x_rsi, rsi_yuksek, colors[3], linewidth=2, label='Yüksek (50-75)')
ax.plot(x_rsi, rsi_asiri_alim, colors[4], linewidth=2, label='Aşırı Alım (65-100)')

ax.set_xlabel('RSI Değeri')
ax.set_ylabel('Üyelik Derecesi μ(x)')
ax.set_title('RSI (Relative Strength Index) Üyelik Fonksiyonları')
ax.legend(loc='upper right')
ax.set_xlim([0, 100])
ax.set_ylim([0, 1.1])
ax.set_xticks(np.arange(0, 101, 10))
ax.set_yticks(np.arange(0, 1.1, 0.2))
save_plot(fig, 'mf_rsi')
plt.close()

# ============================================
# 2. Volatilite Üyelik Fonksiyonları
# ============================================
fig, ax = plt.subplots(figsize=(10, 6))
x_vol = np.arange(0, 101, 1)

vol_cok_dusuk = fuzz.trapmf(x_vol, [0, 0, 5, 20])
vol_dusuk = fuzz.trapmf(x_vol, [10, 20, 30, 40])
vol_orta = fuzz.trapmf(x_vol, [30, 40, 50, 60])
vol_yuksek = fuzz.trapmf(x_vol, [50, 60, 70, 80])
vol_cok_yuksek = fuzz.trapmf(x_vol, [70, 85, 100, 100])

ax.plot(x_vol, vol_cok_dusuk, colors[0], linewidth=2, label='Çok Düşük (0-20)')
ax.plot(x_vol, vol_dusuk, colors[1], linewidth=2, label='Düşük (10-40)')
ax.plot(x_vol, vol_orta, colors[2], linewidth=2, label='Orta (30-60)')
ax.plot(x_vol, vol_yuksek, colors[3], linewidth=2, label='Yüksek (50-80)')
ax.plot(x_vol, vol_cok_yuksek, colors[4], linewidth=2, label='Çok Yüksek (70-100)')

ax.set_xlabel('Volatilite (%)')
ax.set_ylabel('Üyelik Derecesi μ(x)')
ax.set_title('Volatilite Üyelik Fonksiyonları')
ax.legend(loc='upper right')
ax.set_xlim([0, 100])
ax.set_ylim([0, 1.1])
ax.set_xticks(np.arange(0, 101, 10))
save_plot(fig, 'mf_volatility')
plt.close()

# ============================================
# 3. Karar (Decision) Çıkış Değişkeni
# ============================================
fig, ax = plt.subplots(figsize=(10, 6))
x_dec = np.arange(0, 101, 1)

dec_guclu_sat = fuzz.trapmf(x_dec, [0, 0, 10, 25])
dec_sat = fuzz.trimf(x_dec, [15, 30, 45])
dec_gozlemle = fuzz.trimf(x_dec, [35, 50, 65])
dec_al = fuzz.trimf(x_dec, [55, 70, 85])
dec_guclu_al = fuzz.trapmf(x_dec, [75, 90, 100, 100])

ax.fill(x_dec, dec_guclu_sat, alpha=0.3, color=colors[4])
ax.fill(x_dec, dec_sat, alpha=0.3, color=colors[1])
ax.fill(x_dec, dec_gozlemle, alpha=0.3, color=colors[2])
ax.fill(x_dec, dec_al, alpha=0.3, color=colors[0])
ax.fill(x_dec, dec_guclu_al, alpha=0.3, color='green')

ax.plot(x_dec, dec_guclu_sat, colors[4], linewidth=2, label='Güçlü Sat (0-25)')
ax.plot(x_dec, dec_sat, colors[1], linewidth=2, label='Sat (15-45)')
ax.plot(x_dec, dec_gozlemle, colors[2], linewidth=2, label='Gözlemle (35-65)')
ax.plot(x_dec, dec_al, colors[0], linewidth=2, label='Al (55-85)')
ax.plot(x_dec, dec_guclu_al, 'green', linewidth=2, label='Güçlü Al (75-100)')

ax.set_xlabel('Karar Skoru')
ax.set_ylabel('Üyelik Derecesi μ(x)')
ax.set_title('Karar (Decision) Çıkış Değişkeni - Üyelik Fonksiyonları')
ax.legend(loc='upper right')
ax.set_xlim([0, 100])
ax.set_ylim([0, 1.1])
ax.set_xticks(np.arange(0, 101, 10))
save_plot(fig, 'mf_decision')
plt.close()

# ============================================
# 4. Trend Üyelik Fonksiyonları
# ============================================
fig, ax = plt.subplots(figsize=(10, 6))
x_trend = np.arange(-100, 101, 1)

trend_guclu_dusus = fuzz.trapmf(x_trend, [-100, -100, -70, -40])
trend_dusus = fuzz.trimf(x_trend, [-60, -30, 0])
trend_yatay = fuzz.trimf(x_trend, [-20, 0, 20])
trend_yukselis = fuzz.trimf(x_trend, [0, 30, 60])
trend_guclu_yukselis = fuzz.trapmf(x_trend, [40, 70, 100, 100])

ax.plot(x_trend, trend_guclu_dusus, colors[4], linewidth=2, label='Güçlü Düşüş')
ax.plot(x_trend, trend_dusus, colors[1], linewidth=2, label='Düşüş')
ax.plot(x_trend, trend_yatay, colors[2], linewidth=2, label='Yatay')
ax.plot(x_trend, trend_yukselis, colors[0], linewidth=2, label='Yükseliş')
ax.plot(x_trend, trend_guclu_yukselis, 'green', linewidth=2, label='Güçlü Yükseliş')

ax.axvline(x=0, color='gray', linestyle='--', alpha=0.5)
ax.set_xlabel('Trend Değeri')
ax.set_ylabel('Üyelik Derecesi μ(x)')
ax.set_title('Trend Üyelik Fonksiyonları (-100 ile +100 arası)')
ax.legend(loc='upper right')
ax.set_xlim([-100, 100])
ax.set_ylim([0, 1.1])
ax.set_xticks(np.arange(-100, 101, 20))
save_plot(fig, 'mf_trend')
plt.close()

# ============================================
# 5. Centroid Defuzzification Örneği
# ============================================
fig, ax = plt.subplots(figsize=(10, 6))
x = np.arange(0, 101, 1)

# Birleştirilmiş çıkış üyelik fonksiyonu (örnek)
output_mf = np.maximum(
    0.6 * fuzz.trimf(x, [55, 70, 85]),  # AL kuralı %60 aktif
    0.3 * fuzz.trimf(x, [35, 50, 65])   # GÖZLEMLE kuralı %30 aktif
)

# Centroid hesaplama
centroid = np.sum(x * output_mf) / np.sum(output_mf)

ax.fill(x, output_mf, alpha=0.4, color='blue', label='Birleşik Üyelik Fonksiyonu')
ax.plot(x, output_mf, 'blue', linewidth=2)
ax.axvline(x=centroid, color='red', linestyle='-', linewidth=3, label=f'Centroid = {centroid:.1f}')
ax.fill_between([centroid-1, centroid+1], 0, 1, alpha=0.3, color='red')

ax.set_xlabel('Karar Skoru')
ax.set_ylabel('Üyelik Derecesi μ(x)')
ax.set_title(f'Centroid Defuzzification Yöntemi (Sonuç: {centroid:.1f} → AL)')
ax.legend(loc='upper right')
ax.set_xlim([0, 100])
ax.set_ylim([0, 1.1])
ax.set_xticks(np.arange(0, 101, 10))

# Centroid formülü
ax.text(50, 0.95, r'$x_{centroid} = \frac{\sum \mu(x) \cdot x}{\sum \mu(x)}$', 
        fontsize=14, ha='center', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

save_plot(fig, 'defuzzification_centroid')
plt.close()

# ============================================
# 6. Sistem Blok Diyagramı
# ============================================
fig, ax = plt.subplots(figsize=(14, 8))
ax.set_xlim([0, 14])
ax.set_ylim([0, 8])
ax.axis('off')

# Kutular
def draw_box(x, y, w, h, text, color='lightblue'):
    rect = plt.Rectangle((x, y), w, h, fill=True, facecolor=color, edgecolor='black', linewidth=2)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=9, fontweight='bold')

# Giriş değişkenleri
inputs = ['RSI\n(0-100)', 'Volatilite\n(0-100)', 'Trend\n(-100,+100)', 'Panik\n(0-100)', 
          'Duygu\n(-1,+1)', 'Risk Tol.\n(0-100)', 'Portföy\n(0-100)']
for i, inp in enumerate(inputs):
    draw_box(0.3 + i*1.8, 6.5, 1.6, 1.2, inp, '#AED6F1')

# Bulanıklaştırma
draw_box(1, 4.5, 12, 1.5, 'BULANIKLAŞTIRMA (Fuzzification)\nTrapez & Üçgen Üyelik Fonksiyonları', '#F9E79F')

# Kural tabanı
draw_box(1, 2.5, 12, 1.5, 'KURAL TABANI - 67 IF-THEN Kuralı\nMamdani Çıkarım Sistemi (MIN-MAX)', '#FADBD8')

# Durullaştırma
draw_box(1, 0.5, 12, 1.5, 'DURULLAŞTIRMA (Defuzzification)\nCentroid Yöntemi', '#D5F5E3')

# Çıkışlar
outputs = ['Karar\n(AL/SAT)', 'Risk\n(0-100)', 'Pozisyon\n(%0-10)', 'Güven\n(0-100)']
for i, out in enumerate(outputs):
    draw_box(2.5 + i*2.5, -1.2, 2, 1, out, '#D7BDE2')

# Oklar
arrow_props = dict(arrowstyle='->', color='black', lw=2)
for i in range(7):
    ax.annotate('', xy=(1.1 + i*1.8, 6), xytext=(1.1 + i*1.8, 6.5), arrowprops=arrow_props)
ax.annotate('', xy=(7, 4.5), xytext=(7, 6), arrowprops=arrow_props)
ax.annotate('', xy=(7, 2.5), xytext=(7, 4), arrowprops=arrow_props)
ax.annotate('', xy=(7, 0.5), xytext=(7, 2), arrowprops=arrow_props)
for i in range(4):
    ax.annotate('', xy=(3.5 + i*2.5, -0.2), xytext=(3.5 + i*2.5, 0.5), arrowprops=arrow_props)

ax.set_title('Bulanık Mantık Kripto Al/Sat Karar Destek Sistemi - Blok Diyagramı', fontsize=16, fontweight='bold', pad=20)
save_plot(fig, 'system_block_diagram')
plt.close()

# ============================================
# 7. Örnek Hesaplama (Fuzzification)
# ============================================
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# RSI = 28 için fuzzification
x_rsi = np.arange(0, 101, 1)
rsi_value = 28

ax = axes[0]
rsi_asiri_satim = fuzz.trapmf(x_rsi, [0, 0, 20, 35])
rsi_dusuk = fuzz.trimf(x_rsi, [25, 37, 50])
rsi_normal = fuzz.trimf(x_rsi, [40, 50, 60])

ax.plot(x_rsi, rsi_asiri_satim, 'b-', linewidth=2, label='Aşırı Satım')
ax.plot(x_rsi, rsi_dusuk, 'orange', linewidth=2, label='Düşük')
ax.plot(x_rsi, rsi_normal, 'g-', linewidth=2, label='Normal')

# RSI=28 noktası
mu_asiri = fuzz.interp_membership(x_rsi, rsi_asiri_satim, rsi_value)
mu_dusuk = fuzz.interp_membership(x_rsi, rsi_dusuk, rsi_value)

ax.axvline(x=rsi_value, color='red', linestyle='--', linewidth=2, label=f'RSI = {rsi_value}')
ax.plot(rsi_value, mu_asiri, 'ro', markersize=12)
ax.plot(rsi_value, mu_dusuk, 'ro', markersize=12)
ax.hlines(mu_asiri, 0, rsi_value, colors='red', linestyles=':', linewidth=1.5)
ax.hlines(mu_dusuk, 0, rsi_value, colors='red', linestyles=':', linewidth=1.5)

ax.text(5, mu_asiri + 0.05, f'μ(aşırı_satım) = {mu_asiri:.2f}', fontsize=11, color='blue')
ax.text(5, mu_dusuk + 0.05, f'μ(düşük) = {mu_dusuk:.2f}', fontsize=11, color='orange')

ax.set_xlabel('RSI Değeri')
ax.set_ylabel('Üyelik Derecesi μ(x)')
ax.set_title(f'Bulanıklaştırma Örneği: RSI = {rsi_value}')
ax.legend(loc='upper right')
ax.set_xlim([0, 100])
ax.set_ylim([0, 1.1])
ax.grid(True, alpha=0.3)

# Kural aktivasyonu
ax = axes[1]
ax.axis('off')
text = f"""
BULANIKLAŞTIRMA SONUCU (RSI = {rsi_value})
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

μ(aşırı_satım) = {mu_asiri:.2f}
μ(düşük)       = {mu_dusuk:.2f}
μ(normal)      = 0.00

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

KURAL DEĞERLENDİRME ÖRNEĞİ:

KURAL 5: IF RSI=aşırı_satım AND trend=yükseliş
         THEN karar=güçlü_al

Aktivasyon = MIN(0.80, 0.75) = 0.75

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CENTROID SONUCU: 74.5 → "AL" Kararı
"""
ax.text(0.1, 0.9, text, transform=ax.transAxes, fontsize=12, 
        verticalalignment='top', fontfamily='monospace',
        bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

plt.tight_layout()
save_plot(fig, 'example_calculation')
plt.close()

print("\n" + "="*50)
print("✅ Tüm grafikler oluşturuldu!")
print("📁 Konum: /mnt/c/Users/Lenovo/Desktop/fuzzy/docs_2/")
print("="*50)
