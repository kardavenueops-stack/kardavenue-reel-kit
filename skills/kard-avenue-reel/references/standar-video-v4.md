# Standar video Kard Avenue v4 (dari Video 40, Kadabra)

**Baca ini sebelum bikin reel apa pun di project ini, kecuali video "In This Town".** User suka hasil Video 40 dan minta gaya dan kerumitannya jadi standar tetap (30 Des 2026). Kalau ada yang beda dengan `claude/diorama-tinta-style-guide.md` atau playbook, yang di sini yang dipakai.

**Yang sama di tiap video:** gaya diorama 3D bergaris tinta, warna berani, kartu asli berdiri di dalam dunianya, cahaya dan pantulan ray tracing, dan tingkat kerumitan di bawah ini.

**Yang baru di tiap video:** dunia, benda, hook, cerita, dan gerakannya, diambil dari kartu dan topik video itu. Jangan pakai ulang danau lentera, penjara sendok, atau dunia Kadabra lainnya.

**Batas minimal kerumitan, setara Video 40:**

- Sekitar 25 adegan untuk 90 detik, tiap topik kartu punya dunianya sendiri.
- Tiap dunia berlapis: benda dekat kamera, panggung kartu, benda di sekelilingnya, bangunan atau tebing jauh, langit.
- Tiap dunia punya benda yang bergerak sendiri dan partikel, bukan cuma kameranya yang jalan.
- Ray tracing di semua dunia 3D. Pantulan lantai atau air dan berkas cahaya di adegan yang cocok.
- Kamera berganti tinggi, lensa, dan arah di tiap adegan.
- Tiga sampai lima cara pindah adegan yang berbeda, satu atau dua hentakan besar.
- Adegan sedih boleh sepi isinya, tapi cahaya dan teksturnya tetap sedetail yang lain.

Dunia di `mulai.py` cuma untuk tes mesin dan jauh lebih sederhana dari standar ini. Patokan kerumitannya `contoh_kadabra/scenes.py` dan `dunia.py`. Sebelum kirim stills, bandingkan dengan itu: kalau terlihat lebih kosong, tambah isinya dulu.

## 1. Siapkan mesin (sekitar 1 menit)

Mesinnya ada di skill **`kard-avenue-reel`**, dikemas di `engine/v4.tar.xz`. Di repo GitHub bentuknya folder `engine/v4/`, jadi tinggal disalin.

```
tar -xJf ~/.claude/skills/synced/*/kard-avenue-reel/engine/v4.tar.xz && cd v4
gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC r3.c -o r3.so -lm
python3 mulai.py cek uji.jpg 0.6 1.3 1.75 2.05 2.8 3.7
```

Font, logo, dan efek suara diambil otomatis dari skill `kard-avenue-reel`. Kalau tidak ketemu, isi `KARD_KIT` dengan folder skill itu.

Mulai video baru dari salinan `mulai.py`. Kartu ditaruh di `tex/<nama>.png` (1432 x 2000), didaftarkan dengan `foil.ASLI['nama']='nama'`, dan punggung kartu asli di `tex/back.jpg`.

| File | Isi |
|---|---|
| `r3.c`, `kit.py`, `rt.py` | Mesin gambar: ray tracing, pantulan lantai, cahaya volumetrik, garis tinta |
| `alat.py` | Kotak alat: benda, cahaya, jalur kamera, transisi sendok dan lipat, caption, label, logo |
| `batu.py` | Transisi batu: `runtuh`, `susun`, `ledak` |
| `korup.py` | Glitch corrupt dengan potongan waktu lain yang bocor |
| `impact.py` | Hentakan gaya anime: beku, siluet, warna balik, garis ledakan |
| `sr.py` | Menajamkan scan kartu yang kecil. Alamat model ada di dalam file |
| `cover_t.py` | Teks cover 2160 x 3840 |
| `contoh_kadabra/` | Kode Video 40 sebagai rujukan: berita, suara, efek suara, cover. Jalankan dengan `PYTHONPATH=..`. Butuh kartu, foto halaman berita, dan VO sendiri |

## 2. Yang disetujui user di Video 40

| Hal | Cara pakainya |
|---|---|
| Dunia mengikuti art kartunya | Warna, cahaya, dan suasana tiap adegan diambil dari kartu yang tampil, dibangun jauh ke belakang |
| Ray tracing dan pantulan | Lantai basah, logam, air. `rt=dict(gi=.7,ao=.3)`, `mirror=dict(...)`, `vol=V_(...)` |
| Hentakan dramatis | Hanya di momen penting, misalnya palu atau kemunculan. Bendanya benar-benar memukul |
| Makna lewat visual | Tanpa judul 3D besar. Bangga dibuat megah, menuntut dibuat suram |
| Berita | Website aslinya, terang dulu, lalu gelap dengan satu cahaya yang mengalir pelan ikut VO. Tidak melompat. Hanya judul dan satu kalimat pendek, sisanya dipudarkan |
| Adegan sedih | Benar-benar gelap dan sepi, gerak lambat |
| Transisi batu | User suka sekali. Dua atau tiga per video, bentuknya beda, dan nyambung dengan cerita |
| Glitch corrupt | Saat waktu rusak. Ditambahkan ke transisi lain, tidak menggantikan |
| Waktu napas | Hening 1 sampai 1,5 detik setelah kalimat berat. Durasi boleh lebih panjang supaya adegan tidak terburu-buru |
| Dua suara | Karakter dibuat jelas beda dari narator (`suara_kad.py` versi B) dan sekitar 1,5 dB lebih keras. Caption narator putih, karakter kuning |
| Caption | Satu baris saja |
| Punggung kartu | Selalu punggung kartu Pokémon asli |
| Cover | Kartu besar dan utuh. Benda cerita di depan, tapi tidak menutupi gambar atau teks. Jarak tulisan kuning ke kartu sama dengan ke judul. Kartu dan judul utuh di potongan 3:4 |

## 3. Urutan kerja

1. Naskah, VO, waktu tiap kata. Cek bunyi "Kard Avenue" di VO dengan transkrip.
2. Kartu asli, dicocokkan, ditajamkan kalau di bawah 700 px.
3. Stills satu frame per adegan, kirim untuk approval.
4. Contoh gerak 20 sampai 40 detik di bagian yang paling berisiko.
5. Preview penuh 540p di halaman review.
6. Perbaiki hanya frame yang berubah.
7. Final 1080p, cover, caption, efek suara tanpa musik, sekitar -14 LUFS.

Waktu render untuk 90 detik di 2 core: 540p sekitar 45 menit, 1080p sekitar 3 jam.

## 4. Cek wajib sebelum kirim

- **Kedip:** bandingkan frame berurutan. Kalau frame ganjil dan genap beda warna, ada dua tekstur dengan nama sama tapi warna beda. Nama tekstur harus unik per warna.
- **Langit atau matahari ngebut** di adegan tenang: perlambat waktunya.
- **Teks:** caption, label, dan logo digambar paling akhir, tidak ketutup dan tidak ikut bergetar.
- **1080p lawan preview:** ukuran efek ikut `K=W//540`. Bandingkan beberapa frame dulu sebelum render panjang.
- **Pinggir dunia:** di 9:16 pandangan ke samping cuma sekitar 0,32 kali jarak. Isi dunia ke belakang dan ke atas.
- **Render latar belakang berhenti setelah 2 jam.** Frame yang sudah jadi aman, lanjutkan dalam potongan 10 menit.
- **Puncak suara** di bawah -1 dB. Bunyi gesekan kasar tidak dipakai.
- **Foto orang:** hanya yang diberikan user.
