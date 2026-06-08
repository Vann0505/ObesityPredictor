import streamlit as st
import pandas as pd
import numpy as np
import joblib

st.set_page_config(page_title='Prediksi Tingkat Obesitas', page_icon='⚖️', layout='centered')

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;600;700&family=Inter:wght@300;400;500&display=swap');

/* ══ ANIMATED BACKGROUND ══ */
.stApp {
    background: #07111f;
    font-family: 'Inter', sans-serif;
}
.stApp::before {
    content:''; position:fixed; top:-40%; left:-20%;
    width:80vw; height:80vw;
    background:radial-gradient(ellipse at center,rgba(0,180,150,0.12) 0%,transparent 65%);
    border-radius:50%; animation:blobMove1 12s ease-in-out infinite alternate;
    pointer-events:none; z-index:0;
}
.stApp::after {
    content:''; position:fixed; bottom:-30%; right:-15%;
    width:70vw; height:70vw;
    background:radial-gradient(ellipse at center,rgba(0,100,200,0.10) 0%,transparent 65%);
    border-radius:50%; animation:blobMove2 15s ease-in-out infinite alternate;
    pointer-events:none; z-index:0;
}
.bg-tri { position:fixed; inset:0; pointer-events:none; z-index:0; overflow:hidden; }
.bg-tri span { position:absolute; width:0; height:0; opacity:0; animation:floatUp linear infinite; }
.bg-tri span:nth-child(1){left:8%;  border-left:18px solid transparent;border-right:18px solid transparent;border-bottom:32px solid rgba(0,210,180,.06);animation-duration:18s;}
.bg-tri span:nth-child(2){left:22%; border-left:12px solid transparent;border-right:12px solid transparent;border-bottom:21px solid rgba(0,160,200,.05);animation-duration:22s;animation-delay:3s;}
.bg-tri span:nth-child(3){left:55%; border-left:22px solid transparent;border-right:22px solid transparent;border-bottom:38px solid rgba(0,210,180,.07);animation-duration:16s;animation-delay:6s;}
.bg-tri span:nth-child(4){left:73%; border-left:10px solid transparent;border-right:10px solid transparent;border-bottom:18px solid rgba(0,160,200,.06);animation-duration:25s;animation-delay:1s;}
.bg-tri span:nth-child(5){left:88%; border-left:15px solid transparent;border-right:15px solid transparent;border-bottom:26px solid rgba(0,210,180,.05);animation-duration:20s;animation-delay:9s;}
.bg-tri span:nth-child(6){left:38%; border-left:8px solid transparent; border-right:8px solid transparent; border-bottom:14px solid rgba(0,180,150,.07);animation-duration:28s;animation-delay:4s;}
.bg-dots { position:fixed; inset:0; pointer-events:none; z-index:0; }
.bg-dots span { position:absolute; border-radius:50%; animation:pulseDot ease-in-out infinite alternate; }
.bg-dots span:nth-child(1){width:6px;height:6px;top:15%;left:12%;background:#00d2b4;opacity:.4;animation-duration:3s;}
.bg-dots span:nth-child(2){width:4px;height:4px;top:32%;left:78%;background:#00d2b4;opacity:.3;animation-duration:4s;animation-delay:1s;}
.bg-dots span:nth-child(3){width:8px;height:8px;top:65%;left:25%;background:#0096c7;opacity:.25;animation-duration:5s;animation-delay:.5s;}
.bg-dots span:nth-child(4){width:5px;height:5px;top:80%;left:88%;background:#00d2b4;opacity:.35;animation-duration:3.5s;animation-delay:2s;}
@keyframes blobMove1{0%{transform:translate(0,0) scale(1)}100%{transform:translate(8vw,6vh) scale(1.15)}}
@keyframes blobMove2{0%{transform:translate(0,0) scale(1)}100%{transform:translate(-6vw,-8vh) scale(1.1)}}
@keyframes floatUp{0%{transform:translateY(110vh) rotate(0deg);opacity:0}5%{opacity:1}95%{opacity:1}100%{transform:translateY(-15vh) rotate(180deg);opacity:0}}
@keyframes pulseDot{0%{transform:scale(1);opacity:.2}100%{transform:scale(1.8);opacity:.6}}
@keyframes gradShift{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}

/* ══ LAYOUT ══ */
#MainMenu, footer, header { visibility:hidden; }
.block-container { max-width:760px !important; padding:2rem 1.5rem !important; position:relative; z-index:1; }

/* ══ SECTION CARD ══
   The card is: a teal header banner + dark body container.
   We use a wrapping div that contains ONLY the header — Streamlit widgets
   are siblings in the DOM, so we give the BODY area its own background div
   that sits flush below the header.
*/
.sec-wrap {
    background: linear-gradient(160deg,rgba(10,28,50,0.97),rgba(6,18,35,0.99));
    border: 1px solid rgba(0,210,180,0.22);
    border-radius: 18px;
    overflow: hidden;
    box-shadow: 0 8px 40px rgba(0,0,0,.55);
    margin-bottom: 0 !important;
}
.sec-hdr {
    background: linear-gradient(100deg,#00d2b4 0%,#00a896 60%,#007a80 100%);
    background-size: 200% 200%;
    animation: gradShift 6s ease infinite;
    padding: .9rem 1.5rem;
    font-family: 'Rajdhani', sans-serif;
    font-weight: 700;
    font-size: 1.05rem;
    letter-spacing: .13em;
    text-transform: uppercase;
    color: #fff;
    display: flex;
    align-items: center;
    gap: .6rem;
    /* no bottom radius — body sits flush below */
    border-radius: 0;
}
/* body area flush under header */
.sec-body {
    background: linear-gradient(160deg,rgba(10,28,50,0.97),rgba(6,18,35,0.99));
    padding: 1.2rem 1.5rem 1rem;
    border-radius: 0 0 18px 18px;
    /* used as opening wrapper; closing </div> after widgets closes it */
}

/* ══ WIDGET STYLES ══ */
label, .stSlider label, .stSelectbox label {
    color:#90b8cc !important; font-size:.78rem !important;
    font-weight:500 !important; letter-spacing:.08em !important;
    text-transform:uppercase !important;
}
.stSelectbox > div > div {
    background:rgba(0,210,180,.06) !important;
    border:1px solid rgba(0,210,180,.28) !important;
    border-radius:10px !important; color:#dff4ee !important;
}
.stSlider > div > div > div > div { background:linear-gradient(90deg,#00d2b4,#00a896) !important; }
.stSlider > div > div > div > div > div { background:#00d2b4 !important; border:2px solid #fff !important; }

/* ══ BUTTON ══ */
.stButton > button {
    background:linear-gradient(90deg,#00d2b4,#007a80) !important;
    background-size:200% !important; animation:gradShift 4s ease infinite !important;
    color:#051020 !important; font-family:'Rajdhani',sans-serif !important;
    font-weight:700 !important; font-size:1.15rem !important;
    letter-spacing:.18em !important; text-transform:uppercase !important;
    border:none !important; border-radius:12px !important;
    padding:.85rem 0 !important; width:100% !important;
    box-shadow:0 4px 24px rgba(0,210,180,.4) !important;
    transition:transform .2s,box-shadow .2s !important;
}
.stButton > button:hover { transform:translateY(-3px) !important; box-shadow:0 10px 35px rgba(0,210,180,.6) !important; }
</style>

<div class="bg-tri"><span></span><span></span><span></span><span></span><span></span><span></span></div>
<div class="bg-dots"><span></span><span></span><span></span><span></span></div>
<svg style="position:fixed;inset:0;pointer-events:none;z-index:0;opacity:.07;"
     viewBox="0 0 1200 800" preserveAspectRatio="xMidYMid slice">
  <line x1="120" y1="150" x2="560" y2="400" stroke="#00d2b4" stroke-width="1"/>
  <line x1="560" y1="400" x2="900" y2="200" stroke="#00d2b4" stroke-width="1"/>
  <line x1="900" y1="200" x2="1100" y2="600" stroke="#0096c7" stroke-width="1"/>
  <line x1="200" y1="700" x2="560" y2="400" stroke="#0096c7" stroke-width="1"/>
  <circle cx="120" cy="150" r="4" fill="#00d2b4" opacity=".5"/>
  <circle cx="560" cy="400" r="4" fill="#00d2b4" opacity=".5"/>
  <circle cx="900" cy="200" r="4" fill="#00d2b4" opacity=".5"/>
  <circle cx="200" cy="700" r="3" fill="#0096c7" opacity=".5"/>
</svg>
""", unsafe_allow_html=True)

# ── Load model ────────────────────────────────────────────────────────────────
@st.cache_resource
def load_models():
    return (joblib.load('obesity_model.pkl'),
            joblib.load('scaler_obesity.pkl'),
            joblib.load('label_encoder_obesity.pkl'))
model, scaler, le = load_models()

# ── Rekomendasi engine ────────────────────────────────────────────────────────
def get_recommendations(pred_label, faf, fcvc, ch2o, favc_enc, caec_enc,
                        calc_enc, smoke_enc, tue, bmi):
    color_map = {
        'Insufficient_Weight': '#3b9eff',
        'Normal_Weight':       '#00d2b4',
        'Overweight_Level_I':  '#f5c842',
        'Overweight_Level_II': '#f59542',
        'Obesity_Type_I':      '#f55442',
        'Obesity_Type_II':     '#d62b2b',
        'Obesity_Type_III':    '#a00000',
    }
    accent = color_map.get(pred_label, '#00d2b4')

    tips = []
    # — Analisis tiap faktor —
    if faf == 0:
        tips.append(('🏃', 'Mulai Berolahraga',
                     'Kamu <b>belum berolahraga sama sekali</b>. Mulai dengan 30 menit jalan kaki 3× seminggu untuk membakar kalori ekstra.'))
    elif faf == 1:
        tips.append(('🏃', 'Tingkatkan Aktivitas Fisik',
                     'Frekuensi olahraga kamu masih rendah. Coba tingkatkan menjadi <b>4–5× per minggu</b> dengan kombinasi kardio dan latihan kekuatan.'))

    if fcvc <= 1:
        tips.append(('🥦', 'Perbanyak Konsumsi Sayuran',
                     'Asupan sayuranmu sangat minim. Tambahkan <b>setidaknya 2–3 porsi sayuran</b> per hari untuk serat dan nutrisi yang cukup.'))
    elif fcvc == 2:
        tips.append(('🥦', 'Tambah Variasi Sayuran',
                     'Konsumsi sayuranmu cukup, tapi coba perbanyak <b>variasi warna sayuran</b> agar nutrisi lebih lengkap.'))

    if ch2o <= 1:
        tips.append(('💧', 'Minum Air Lebih Banyak',
                     'Konsumsi air harianmu sangat kurang. Targetkan minimal <b>8 gelas (2 liter)</b> per hari untuk membantu metabolisme.'))

    if favc_enc == 1:
        tips.append(('🍔', 'Kurangi Makanan Berkalori Tinggi',
                     'Kamu sering mengonsumsi makanan tinggi kalori. Coba <b>batasi 1–2× per minggu</b> dan ganti dengan makanan bernutrisi.'))

    if caec_enc >= 2:
        tips.append(('🍪', 'Kontrol Camilan',
                     'Kamu sering makan di antara waktu makan utama. Ganti camilan dengan <b>buah segar atau kacang-kacangan</b> jika lapar.'))

    if calc_enc >= 2:
        tips.append(('🍺', 'Kurangi Konsumsi Alkohol',
                     'Konsumsi alkohol yang sering berkontribusi pada penumpukan kalori kosong. Coba <b>batasi atau hentikan</b> kebiasaan ini.'))

    if smoke_enc == 1:
        tips.append(('🚬', 'Berhenti Merokok',
                     'Merokok mengganggu metabolisme dan kesehatan kardiovaskular. Pertimbangkan program <b>berhenti merokok</b> bersama dokter.'))

    if tue >= 2:
        tips.append(('📱', 'Kurangi Waktu Layar',
                     'Terlalu lama menggunakan gadget meningkatkan perilaku sedentari. Coba terapkan aturan <b>"layar bebas" selama 1 jam</b> setelah makan.'))

    # — Pesan umum berdasarkan kategori —
    if pred_label == 'Normal_Weight':
        tips = [('✅', 'Pertahankan Pola Hidup Sehat',
                 'Berat badanmu ideal! Terus <b>jaga pola makan seimbang</b> dan rutinitas olahraga yang sudah kamu lakukan.')]  + tips[:2]
    elif pred_label == 'Insufficient_Weight':
        tips = [('📈', 'Tingkatkan Asupan Kalori Sehat',
                 'Berat badanmu di bawah ideal. Tambah asupan dari <b>protein (telur, ayam, kacang)</b> dan karbohidrat kompleks agar berat naik secara sehat.')] + tips[:2]

    return tips[:5], accent  # maks 5 rekomendasi

# ══ HEADER ════════════════════════════════════════════════════════════════════
st.markdown("""
<div style="text-align:center;padding:1.4rem 0 .8rem;">
  <div style="font-family:'Rajdhani',sans-serif;font-size:2.5rem;font-weight:700;
              background:linear-gradient(90deg,#00d2b4,#7fffea,#00a896);background-size:200%;
              animation:gradShift 5s ease infinite;
              -webkit-background-clip:text;-webkit-text-fill-color:transparent;letter-spacing:.08em;">
    ⚖️ OBESITY PREDICTOR
  </div>
  <div style="color:#507888;font-size:.82rem;letter-spacing:.18em;text-transform:uppercase;margin-top:.3rem;">
    Prediksi Tingkat Obesitas · Berbasis Machine Learning
  </div>
</div>
<div style="text-align:center;color:rgba(0,210,180,.35);letter-spacing:.5rem;margin-bottom:.8rem;">· · ·</div>
""", unsafe_allow_html=True)

# ══ CARD 1 ════════════════════════════════════════════════════════════════════
st.markdown("""
<div style="background:linear-gradient(160deg,rgba(10,28,50,.97),rgba(6,18,35,.99));
            border:1px solid rgba(0,210,180,.22);border-radius:18px;overflow:hidden;
            box-shadow:0 8px 40px rgba(0,0,0,.55);">
  <div class="sec-hdr"> &nbsp;Informasi Pribadi</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    gender = st.selectbox('Jenis Kelamin', ['Female', 'Male'])
    gender_encoded = 1 if gender == 'Male' else 0
    age    = st.slider('Usia (tahun)', 10, 80, 25)
    height = st.slider('Tinggi Badan (m)', 1.40, 2.10, 1.70, step=0.01, format="%.2f m")
with col2:
    weight = st.slider('Berat Badan (kg)', 30.0, 200.0, 70.0, step=0.5, format="%.1f kg")
    family = st.selectbox('Riwayat Obesitas di Keluarga', ['no', 'yes'])
    family_encoded = 1 if family == 'yes' else 0
    bmi_live = weight / (height ** 2)
    st.markdown(f"""
    <div style="background:rgba(0,210,180,.07);border:1px solid rgba(0,210,180,.22);
                border-radius:12px;padding:.9rem;margin-top:.5rem;text-align:center;">
      <div style="color:#507888;font-size:.7rem;letter-spacing:.12em;text-transform:uppercase;">BMI Saat Ini</div>
      <div style="color:#00d2b4;font-family:'Rajdhani',sans-serif;font-size:2.2rem;font-weight:700;line-height:1.2;">{bmi_live:.1f}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("</div></div><div style='height:.6rem'></div>", unsafe_allow_html=True)

# ══ CARD 2 ════════════════════════════════════════════════════════════════════
st.markdown("""
<div style="background:linear-gradient(160deg,rgba(10,28,50,.97),rgba(6,18,35,.99));
            border:1px solid rgba(0,210,180,.22);border-radius:18px;overflow:hidden;
            box-shadow:0 8px 40px rgba(0,0,0,.55);">
  <div class="sec-hdr"> &nbsp;Kebiasaan Makan</div>
""", unsafe_allow_html=True)

col3, col4 = st.columns(2)
freq_map = {'no': 0, 'Sometimes': 1, 'Frequently': 2, 'Always': 3}
with col3:
    favc = st.selectbox('Sering Makan Berkalori Tinggi? (FAVC)', ['no', 'yes'])
    favc_encoded = 1 if favc == 'yes' else 0
    fcvc = st.slider('Frekuensi Konsumsi Sayuran (1–3)', 1, 3, 2)
    ncp  = st.slider('Jumlah Makan Utama per Hari', 1, 4, 3)
with col4:
    caec_label   = st.selectbox('Makan di Antara Waktu Makan? (CAEC)',
                                ['no','Sometimes','Frequently','Always'])
    caec_encoded = freq_map[caec_label]
    calc_label   = st.selectbox('Frekuensi Konsumsi Alkohol (CALC)',
                                ['no','Sometimes','Frequently','Always'])
    calc_encoded = freq_map[calc_label]

st.markdown("</div></div><div style='height:.6rem'></div>", unsafe_allow_html=True)

# ══ CARD 3 ════════════════════════════════════════════════════════════════════
st.markdown("""
<div style="background:linear-gradient(160deg,rgba(10,28,50,.97),rgba(6,18,35,.99));
            border:1px solid rgba(0,210,180,.22);border-radius:18px;overflow:hidden;
            box-shadow:0 8px 40px rgba(0,0,0,.55);">
  <div class="sec-hdr"> &nbsp;Gaya Hidup &amp; Aktivitas</div>
""", unsafe_allow_html=True)

col5, col6 = st.columns(2)
transport_map = {'Walking':0,'Bike':1,'Motorbike':2,'Public Transportation':3,'Automobile':4}
with col5:
    smoke         = st.selectbox('Apakah Merokok?', ['no','yes'])
    smoke_encoded = 1 if smoke == 'yes' else 0
    ch2o          = st.slider('Konsumsi Air Harian (1–3 liter)', 1, 3, 2)
    scc           = st.selectbox('Memantau Kalori? (SCC)', ['no','yes'])
    scc_encoded   = 1 if scc == 'yes' else 0
with col6:
    faf = st.slider('Aktivitas Fisik per Minggu (0–3)', 0, 3, 1)
    tue = st.slider('Waktu Penggunaan Teknologi/hari (0–2)', 0, 2, 1)
    mtrans_label   = st.selectbox('Transportasi Utama',
                                  ['Walking','Bike','Motorbike',
                                   'Public Transportation','Automobile'])
    mtrans_encoded = transport_map[mtrans_label]

st.markdown("</div></div>", unsafe_allow_html=True)

# ══ TOMBOL ════════════════════════════════════════════════════════════════════
st.markdown("<div style='margin:1.2rem 0 .2rem'>", unsafe_allow_html=True)
predict_btn = st.button('🔍  PREDIKSI SEKARANG', use_container_width=True)
st.markdown("</div>", unsafe_allow_html=True)

# ══ HASIL ═════════════════════════════════════════════════════════════════════
if predict_btn:
    bmi = weight / (height ** 2)

    input_data = pd.DataFrame([{
        'Age': age,
        'Height': height,
        'Weight': weight,
        'BMI': bmi,
        'FCVC': fcvc,
        'NCP': ncp,
        'CH2O': ch2o,
        'FAF': faf,
        'TUE': tue,
        'Gender': gender_encoded,
        'family_history': family_encoded,
        'FAVC': favc_encoded,
        'CAEC': caec_encoded,
        'SMOKE': smoke_encoded,
        'SCC': scc_encoded,
        'CALC': calc_encoded,
        'MTRANS': mtrans_encoded,
    }])

    cont_feats  = ['Age','Height','Weight','BMI','FCVC','NCP','CH2O','FAF','TUE']
    scaled      = scaler.transform(input_data[cont_feats])
    input_final = pd.concat([
        pd.DataFrame(scaled, columns=cont_feats),
        input_data.drop(columns=cont_feats).reset_index(drop=True)
    ], axis=1)

    pred_enc   = model.predict(input_final)[0]
    pred_proba = model.predict_proba(input_final)[0]
    pred_label = le.inverse_transform([pred_enc])[0]

    confidence = pred_proba[pred_enc] * 100

    color_map2 = {
        'Insufficient_Weight': ('#3b9eff','🔵','Berat Badan Kurang'),
        'Normal_Weight':       ('#00d2b4','🟢','Berat Badan Normal'),
        'Overweight_Level_I':  ('#f5c842','🟡','Kelebihan Berat Badan Tk. I'),
        'Overweight_Level_II': ('#f59542','🟠','Kelebihan Berat Badan Tk. II'),
        'Obesity_Type_I':      ('#f55442','🔴','Obesitas Tipe I'),
        'Obesity_Type_II':     ('#d62b2b','🔴','Obesitas Tipe II'),
        'Obesity_Type_III':    ('#a00000','🔴','Obesitas Tipe III (Morbid)'),
    }
    hex_c, emoji, label_id = color_map2.get(pred_label, ('#aaa','⚪',pred_label))

    # ── Hasil prediksi card ──────────────────────────────────────────────────
    bmi_val = weight / (height ** 2)
    st.markdown(f"""
    <div style="background:linear-gradient(160deg,rgba(10,28,50,.97),rgba(6,18,35,.99));
                border:1px solid {hex_c}44;border-radius:18px;overflow:hidden;
                box-shadow:0 8px 40px rgba(0,0,0,.55);margin-top:1rem;">
      <div style="background:linear-gradient(100deg,{hex_c},{hex_c}99);
                  padding:.85rem 1.5rem;font-family:'Rajdhani',sans-serif;font-weight:700;
                  font-size:1.05rem;letter-spacing:.13em;text-transform:uppercase;color:#fff;">
        📊 &nbsp;Hasil Prediksi
      </div>
      <div style="padding:1.5rem;text-align:center;">
        <div style="font-size:3rem;margin-bottom:.3rem;">{emoji}</div>
        <div style="font-family:'Rajdhani',sans-serif;font-size:1.9rem;font-weight:700;
                    color:{hex_c};letter-spacing:.05em;">{label_id}</div>
        <div style="color:#507888;font-size:.82rem;margin:.4rem 0 1.1rem;">
          Confidence &nbsp;<span style="color:{hex_c};font-weight:700;font-size:1.1rem;">{confidence:.1f}%</span>
        </div>
        <div style="background:rgba(255,255,255,.07);border-radius:999px;height:8px;overflow:hidden;">
          <div style="width:{confidence:.0f}%;background:linear-gradient(90deg,{hex_c},{hex_c}66);height:100%;border-radius:999px;"></div>
        </div>
      </div>
      <!-- Probabilitas -->
      <div style="padding:0 1.5rem 1.5rem;">
        <div style="color:#507888;font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;
                    margin-bottom:.8rem;border-top:1px solid rgba(0,210,180,.1);padding-top:1rem;">
          Distribusi Probabilitas Semua Kelas
        </div>
    """, unsafe_allow_html=True)

    for cat, prob in sorted(zip(le.classes_, pred_proba), key=lambda x: -x[1]):
        pct  = prob * 100
        c    = color_map2.get(cat, ('#aaa','',''))[0]
        lbl  = color_map2.get(cat, ('#aaa','',cat))[2]
        st.markdown(f"""
        <div style="margin-bottom:.5rem;">
          <div style="display:flex;justify-content:space-between;color:#90b8cc;font-size:.75rem;margin-bottom:3px;">
            <span>{lbl}</span><span style="color:{c};font-weight:600;">{pct:.1f}%</span>
          </div>
          <div style="background:rgba(255,255,255,.06);border-radius:999px;height:6px;overflow:hidden;">
            <div style="width:{pct:.1f}%;background:{c};height:100%;border-radius:999px;"></div>
          </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("</div></div>", unsafe_allow_html=True)

    # ── Rekomendasi Card ─────────────────────────────────────────────────────
    tips, accent = get_recommendations(
        pred_label, faf, fcvc, ch2o, favc_encoded,
        caec_encoded, calc_encoded, smoke_encoded, tue, bmi_val
    )

    st.markdown(f"""
    <div style="background:linear-gradient(160deg,rgba(10,28,50,.97),rgba(6,18,35,.99));
                border:1px solid {accent}44;border-radius:18px;overflow:hidden;
                box-shadow:0 8px 40px rgba(0,0,0,.55);margin-top:1rem;">
      <div style="background:linear-gradient(100deg,{accent},{accent}88);
                  padding:.85rem 1.5rem;font-family:'Rajdhani',sans-serif;font-weight:700;
                  font-size:1.05rem;letter-spacing:.13em;text-transform:uppercase;color:#fff;">
        💡 &nbsp;Rekomendasi Berdasarkan Data Kamu
      </div>
    """, unsafe_allow_html=True)

    for icon, title, desc in tips:
        st.markdown(f"""
        <div style="display:flex;gap:1rem;align-items:flex-start;
                    background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.06);
                    border-left:3px solid {accent};border-radius:10px;
                    padding:.9rem 1rem;margin-bottom:.7rem;">
          <div style="font-size:1.5rem;line-height:1;min-width:32px;text-align:center;">{icon}</div>
          <div>
            <div style="color:#dff4ee;font-family:'Rajdhani',sans-serif;font-weight:700;
                        font-size:.95rem;letter-spacing:.05em;margin-bottom:.25rem;">{title}</div>
            <div style="color:#7fa8b8;font-size:.82rem;line-height:1.55;">{desc}</div>
          </div>
        </div>""", unsafe_allow_html=True)

    # ── BMI info ─────────────────────────────────────────────────────────────
    bmi_cat = ('Underweight' if bmi_val < 18.5 else 'Normal' if bmi_val < 25
               else 'Overweight' if bmi_val < 30 else 'Obese')
    st.markdown(f"""
      </div>
    </div>

    <div style="background:linear-gradient(160deg,rgba(10,28,50,.97),rgba(6,18,35,.99));
                border:1px solid rgba(0,150,199,.3);border-radius:18px;overflow:hidden;
                box-shadow:0 8px 40px rgba(0,0,0,.55);margin-top:1rem;">
      <div style="background:linear-gradient(100deg,#0096c7,#005f73);
                  padding:.85rem 1.5rem;font-family:'Rajdhani',sans-serif;font-weight:700;
                  font-size:1.05rem;letter-spacing:.13em;text-transform:uppercase;color:#fff;">
        ℹ️ &nbsp;Informasi BMI
      </div>
      <div style="padding:1.3rem 1.5rem;display:flex;align-items:center;gap:1.5rem;">
        <div style="text-align:center;min-width:90px;">
          <div style="font-family:'Rajdhani',sans-serif;font-size:3rem;font-weight:700;
                      color:#00d2b4;line-height:1;">{bmi_val:.1f}</div>
          <div style="color:#507888;font-size:.7rem;letter-spacing:.1em;text-transform:uppercase;">BMI Score</div>
        </div>
        <div>
          <div style="color:#dff4ee;font-weight:600;margin-bottom:.4rem;">
            Kategori WHO: <span style="color:#00d2b4;">{bmi_cat}</span>
          </div>
          <div style="color:#507888;font-size:.8rem;line-height:1.6;">
            &lt; 18.5 · Underweight &nbsp;|&nbsp; 18.5–24.9 · Normal<br>
            25–29.9 · Overweight &nbsp;|&nbsp; ≥ 30 · Obese
          </div>
        </div>
      </div>
      <div style="color:#3a5060;font-size:.73rem;padding:.7rem 1.5rem 1rem;
                  border-top:1px solid rgba(0,210,180,.08);">
        ⚠️ Hasil ini bukan diagnosis medis. Konsultasikan dengan dokter untuk penanganan lebih lanjut.
      </div>
    </div>
    """, unsafe_allow_html=True)