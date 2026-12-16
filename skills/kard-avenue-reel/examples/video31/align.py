import json
F='vo/VO_1.wav'
P=[(0.00,1.38,'Tiap pagi di bulan Desember,','L1a'),(1.55,3.12,'kamu buka satu pintu kecil…','L1b'),(3.59,5.55,'dan di baliknya ada kartu Pokémon.','L1c'),
(6.22,7.38,'Itu pernah beneran ada.','L2a'),(7.93,11.48,'Tapi Natal ini, untuk pertama kalinya sejak dua ribu dua puluh dua…','L2b'),(12.09,12.89,'pintunya nggak ada.','L2c'),
(13.67,15.54,'Semuanya berawal di Oktober dua ribu delapan.','L3a'),(16.03,17.73,'Pokémon merilis kalender Natal:','L3b'),(18.31,20.92,'dua puluh empat pintu, satu kartu tiap hari.','L3c'),
(21.57,23.14,'Semuanya berstempel salju emas.','L4a'),(23.52,25.37,'Kecuali pintu terakhir, malam Natal…','L4b'),(25.91,27.51,'Pikachu, dengan stempel perak.','L4c'),
(28.15,30.52,'Cuma dijual di beberapa negara, lalu menghilang.','L5'),
(31.34,34.67,'Bertahun-tahun kemudian, kolektor masih menemukannya di binder masa kecil,','L6a'),(35.22,37.58,'dan bertanya: kepingan salju ini apa?','L6b'),
(38.41,42.62,'Tahun dua ribu dua puluh dua, kalendernya kembali, terinspirasi versi dua ribu delapan.','L7a'),(43.07,46.12,'Delibird, si Pokémon pengantar kado, ikut jadi koinnya.','L7b'),
(46.94,48.94,'Tiap tahun, dua puluh lima hari kejutan.','L8a'),(49.34,51.29,'Dan Pikachu selalu ada di dalamnya.','L8b'),
(52.13,55.42,'Tapi sampai akhir November ini, Pokémon nggak mengumumkan kalender baru.','L9'),
(56.14,61.21,'Kotak tahun lalu yang masih tersegel, harganya di Amerika naik lebih dari dua kali lipat sejak Agustus.','L10'),
(61.90,63.12,'Kamu punya kartu kepingan salju?','L11a'),(63.56,65.05,'Pamerin di komen, kita mau lihat!','L11b'),
(65.69,68.77,'Dan kartu-kartu Delibird si pengantar kado, ada di Kard Avenue!','L12'),(69.25,72.15,'Follow Kard Avenue dan download aplikasinya. Selamat Natal!','L13')]
P=[p+(F,) for p in P]
GAP={'L1a':.22,'L1b':.45,'L1c':.35,'L2a':.30,'L2b':.50,'L2c':.45,'L3a':.25,'L3b':.22,'L3c':.32,'L4a':.30,'L4b':.42,'L4c':.35,'L5':.32,'L6a':.25,'L6b':.35,
'L7a':.25,'L7b':.32,'L8a':.22,'L8b':.35,'L9':.32,'L10':.35,'L11a':.22,'L11b':.30,'L12':.35}
json.dump({'P':P,'GAP':GAP},open('align2.json','w'),ensure_ascii=False)
