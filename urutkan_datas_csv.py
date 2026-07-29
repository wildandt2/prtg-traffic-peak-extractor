import pandas as pd

# =====================================================================
# DAFTAR TANGGAL SPESIFIK YANG INGIN ANDA REKAP
# =====================================================================
# Anda bisa menambah atau mengurangi tanggal di dalam tanda kutip tiga di bawah ini
tanggal_input_user = """
1/1/2026
2/1/2026
5/1/2026
6/1/2026
7/1/2026
8/1/2026
9/1/2026
12/1/2026
13/1/2026
14/1/2026
15/1/2026
16/1/2026
19/1/2026
20/1/2026
21/1/2026
22/1/2026
23/1/2026
26/1/2026
27/1/2026
28/1/2026
29/1/2026
30/1/2026
2/2/2026
3/2/2026
4/2/2026
5/2/2026
6/2/2026
9/2/2026
10/2/2026
11/2/2026
12/2/2026
13/2/2026
16/2/2026
17/2/2026
18/2/2026
19/2/2026
20/2/2026
23/2/2026
24/2/2026
25/2/2026
26/2/2026
27/2/2026
2/3/2026
3/3/2026
4/3/2026
5/3/2026
6/3/2026
9/3/2026
10/3/2026
11/3/2026
12/3/2026
13/3/2026
14/3/2026
16/3/2026
17/3/2026
18/3/2026
19/3/2026
20/3/2026
23/3/2026
24/3/2026
25/3/2026
26/3/2026
27/3/2026
30/3/2026
31/3/2026
1/4/2026
2/4/2026
3/4/2026
6/4/2026
7/4/2026
8/4/2026
9/4/2026
10/4/2026
13/4/2026
14/4/2026
15/4/2026
16/4/2026
17/4/2026
20/4/2026
21/4/2026
22/4/2026
23/4/2026
24/4/2026
27/4/2026
28/4/2026
29/4/2026
30/4/2026
1/5/2026
4/5/2026
5/5/2026
6/5/2026
7/5/2026
8/5/2026
11/5/2026
12/5/2026
13/5/2026
14/5/2026
15/5/2026
18/5/2026
19/5/2026
20/5/2026
21/5/2026
22/5/2026
25/5/2026
26/5/2026
27/5/2026
28/5/2026
29/5/2026
1/6/2026
2/6/2026
3/6/2026
"""

# Mengubah daftar teks di atas menjadi format tanggal Python (Day First)
list_tanggal_user = [t.strip() for t in tanggal_input_user.strip().split('\n') if t.strip()]
tanggal_pilihan_dt = pd.to_datetime(list_tanggal_user, dayfirst=True)

# ==========================================
# 1. PERSIAPAN DATA & BERSIH-BERSIH
# ==========================================
df = pd.read_csv('historicdata.csv')
df.columns = df.columns.str.strip()

# Membuang baris teks rekap bawaan sistem PRTG ("Averages", "Sums", dll)
df = df[df['Date Time'].astype(str).str.match(r'^\d', na=False)].copy()

# Memotong teks untuk mengambil tanggal murni
df['Tanggal_str'] = df['Date Time'].astype(str).str.split(' ').str[0]
# Mengubah kolom tanggal CSV ke format tanggal Python agar sinkron 100%
df['Tanggal_dt'] = pd.to_datetime(df['Tanggal_str'], errors='coerce')

# =====================================================================
# PROSES PENYARINGAN (FILTER TANGGAL SPESIFIK)
# =====================================================================
# Komputer hanya mengambil data yang tanggalnya terdaftar di pilihan Anda
df = df[df['Tanggal_dt'].isin(tanggal_pilihan_dt)].copy()

# Fungsi mengubah teks menjadi angka murni untuk pencarian internal
def baca_angka_murni(kolom_teks):
    teks = kolom_teks.fillna('0').astype(str)
    teks = teks.str.replace(' kbit/s', '', regex=False)
    teks = teks.str.replace(' Mbit/s', '', regex=False)
    teks = teks.str.replace(',', '', regex=False)
    return pd.to_numeric(teks, errors='coerce').fillna(0)

df['Angka IN'] = baca_angka_murni(df['Traffic In (speed)'])
df['Angka OUT'] = baca_angka_murni(df['Traffic Out (speed)'])

# ==========================================
# 2. FILTER: ABAIKAN DATA KOSONG / NOL
# ==========================================
df_in_valid = df[df['Angka IN'] > 0]
df_out_valid = df[df['Angka OUT'] > 0]

# ==========================================
# 3. LOGIKA CARI ROW TERBESAR -> LALU AMBIL
# ==========================================
row_terbesar_in = df_in_valid.groupby('Tanggal_str')['Angka IN'].idxmax()
row_terbesar_out = df_out_valid.groupby('Tanggal_str')['Angka OUT'].idxmax()

# Mengambil kolom tanggal dan traffic asli bawaan file
hasil_in = df_in_valid.loc[row_terbesar_in, ['Tanggal_str', 'Traffic In (speed)']]
hasil_out = df_out_valid.loc[row_terbesar_out, ['Tanggal_str', 'Traffic Out (speed)']]

hasil_in.columns = ['Tanggal', 'Traffic IN']
hasil_out.columns = ['Tanggal', 'Traffic OUT']

# Gabungkan hasil IN dan OUT berdasarkan tanggalnya
hasil_akhir = pd.merge(hasil_in, hasil_out, on='Tanggal', how='outer')

# Mengurutkan berdasar tanggal kalender agar rapi dari tanggal tertua ke termuda
hasil_akhir['Date_dt'] = pd.to_datetime(hasil_akhir['Tanggal'], errors='coerce')
hasil_akhir = hasil_akhir.sort_values('Date_dt').drop(columns=['Date_dt'])

# ==========================================
# 4. FORMAT OUTPUT (3 DIGIT KOMA, TANPA KBIT/S)
# ==========================================
def format_3_digit_koma(teks_asli):
    teks = str(teks_asli).replace(' kbit/s', '').replace(' Mbit/s', '').strip()
    if ',' in teks:
        bagian = teks.split(',')
        if len(bagian[1]) >= 2:
            return bagian[0] + ',' + bagian[1][:2]
    return teks

hasil_akhir['Traffic IN'] = hasil_akhir['Traffic IN'].apply(format_3_digit_koma)
hasil_akhir['Traffic OUT'] = hasil_akhir['Traffic OUT'].apply(format_3_digit_koma)

# ==========================================
# 5. SIMPAN DAN CETAK KE TERMINAL
# ==========================================
nama_file_baru = 'rekap_tanggal_pilihan.csv'
hasil_akhir.to_csv(nama_file_baru, index=False)

print("\n" + "="*50)
print("REKAP PUNCAK TRAFFIC (TANGGAL SPESIFIK PILIHAN)".center(50))
print("="*50)
print(hasil_akhir.to_string(index=False))
print("="*50 + "\n")
print(f"Selesai! Data rapi juga disimpan ke: '{nama_file_baru}'")