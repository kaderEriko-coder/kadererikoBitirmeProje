import sqlite3
from datetime import date

import streamlit as st

st.set_page_config(page_title="kadererikoBitirmeProje")

GELIR_KATEGORILERI = [
    "Özel ders",
    "Aile",
    "Burs / KYK",
    "Yarı zamanlı iş",
    "Diğer",
]
GIDER_KATEGORILERI = [
    "Alışveriş",
    "Yemek",
    "Ulaşım",
    "Barınma",
    "Faturalar",
    "Eğitim",
    "Kültür ve eğlence",
    "Sağlık",
    "Seyahat",
    "Kredi kartı borcu",
    "Diğer",
]

db = sqlite3.connect("kasa.db")
db.execute(
    "CREATE TABLE IF NOT EXISTS hareket "
    "(id INTEGER PRIMARY KEY, tarih TEXT, aciklama TEXT, tutar REAL)"
)


def tl(x):
    metin = f"{x:,.2f}"
    metin = metin.replace(",", "X").replace(".", ",")
    return metin.replace("X", ".") + " TL"


st.title("Kasa Defterim")

tur = st.radio("Tür", ["Gelir", "Gider"], horizontal=True)

with st.form("ekle", clear_on_submit=True):
    if tur == "Gelir":
        kategoriler = GELIR_KATEGORILERI
    else:
        kategoriler = GIDER_KATEGORILERI
    kategori = st.selectbox("Kategori", kategoriler)
    ayrinti = st.text_input("Not (isteğe bağlı)")
    tutar = st.number_input("Tutar (TL)", min_value=0.0, step=100.0)
    if st.form_submit_button("Ekle"):
        if tutar > 0:
            aciklama = kategori
            if ayrinti:
                aciklama = f"{kategori} - {ayrinti}"
            isaretli = tutar if tur == "Gelir" else -tutar
            with db:
                db.execute(
                    "INSERT INTO hareket (tarih, aciklama, tutar) "
                    "VALUES (?, ?, ?)",
                    (date.today().isoformat(), aciklama, isaretli),
                )
        else:
            st.warning("Tutar 0'dan büyük olmalı.")

satirlar = db.execute(
    "SELECT id, tarih, aciklama, tutar FROM hareket ORDER BY id DESC"
).fetchall()

gelir = 0
gider = 0
for satir in satirlar:
    if satir[3] > 0:
        gelir += satir[3]
    else:
        gider -= satir[3]
bakiye = gelir - gider

k1, k2, k3 = st.columns(3)
k1.metric("🟢 Gelir", tl(gelir))
k2.metric("🔴 Gider", tl(gider))
k3.metric("💰 Bakiye", tl(bakiye))

butce = st.number_input(
    "Yatırıma ayrılan bütçe (TL)", min_value=0.0, step=500.0
)
if butce > max(bakiye, 0):
    st.error("Bu tutar bakiyenden fazla.")
elif butce > 0:
    st.info(f"Yatırımdan sonra kalan: {tl(bakiye - butce)}")

st.subheader("Hareketler")
for kayit_id, tarih, acik, t in satirlar:
    sol, orta, sag = st.columns([6, 3, 1])
    sol.write(f"{tarih} · {acik or 'açıklama yok'}")
    renk = "green" if t > 0 else "red"
    isaret = "+" if t > 0 else "-"
    orta.markdown(f":{renk}[{isaret}{tl(abs(t))}]")
    if sag.button("🗑️", key=f"sil{kayit_id}"):
        with db:
            db.execute("DELETE FROM hareket WHERE id = ?", (kayit_id,))
        st.rerun()

with st.expander("✏️ Kaydı düzenle"):
    if satirlar:
        kayitlar = {s[0]: s for s in satirlar}
        secilen = st.selectbox(
            "Hangi kayıt?",
            list(kayitlar),
            format_func=lambda i: f"{kayitlar[i][2]} · {tl(kayitlar[i][3])}",
        )
        _, _, eski_aciklama, eski_tutar = kayitlar[secilen]
        yeni_tur = st.radio(
            "Yeni tür",
            ["Gelir", "Gider"],
            index=0 if eski_tutar > 0 else 1,
            horizontal=True,
            key=f"tur{secilen}",
        )
        yeni_aciklama = st.text_input(
            "Yeni açıklama",
            value=eski_aciklama,
            key=f"aciklama{secilen}",
        )
        yeni_tutar = st.number_input(
            "Yeni tutar (TL)",
            min_value=0.0,
            value=abs(eski_tutar),
            step=100.0,
            key=f"tutar{secilen}",
        )
        if st.button("Değişikliği kaydet"):
            isaretli = yeni_tutar
            if yeni_tur == "Gider":
                isaretli = -yeni_tutar
            with db:
                db.execute(
                    "UPDATE hareket SET aciklama = ?, tutar = ? "
                    "WHERE id = ?",
                    (yeni_aciklama, isaretli, secilen),
                )
            st.rerun()
    else:
        st.write("Henüz kayıt yok.")

with st.expander("⚠️ Her şeyi sıfırla"):
    onay = st.checkbox("Evet, tüm kayıtlar silinsin")
    if st.button("Sıfırla", disabled=not onay):
        with db:
            db.execute("DELETE FROM hareket")
        st.rerun()

# KODUN SONU