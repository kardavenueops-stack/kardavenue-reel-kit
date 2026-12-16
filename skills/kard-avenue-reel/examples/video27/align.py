import json
F='../vo/vo_raw.wav'
P=[(0.00,1.35,'Kartu Pikachu di binder kamu…','H1a'),(1.47,2.74,'ada yang masuk lima besar ini?','H1b'),
(3.06,4.58,'Dari Tokyo sampai Jakarta,','H2a'),(4.77,7.70,'ini lima kartu Pikachu yang banyak dapet perhatian tahun ini!','H2b'),
(8.50,9.08,'Nomor lima:','N5a'),(9.34,12.08,'Pikachu ex SAR dari MEGA Dream ex.','N5b'),(12.47,13.83,'Baru rilis akhir tahun lalu,','N5c'),
(13.91,18.04,'tapi langsung jadi Pikachu paling banyak diperdagangkan di Jepang, enam bulan pertama tahun ini.','N5d'),
(18.75,19.21,'Nomor empat:','N4a'),(19.45,20.56,'Detective Pikachu.','N4b'),(21.00,24.49,'Kartu ini bonus pre-order game Detective Pikachu Returns di Nintendo Switch.','N4c'),
(24.83,25.37,'Nomor tiga:','N3a'),(25.67,28.50,'Pikachu Art Rare dari set seratus lima puluh satu.','N3b'),(28.89,29.63,'Coba lihat baik-baik…','N3c'),
(29.87,31.99,'ada Gengar dan Psyduck ngumpet di belakang!','N3d'),(32.30,34.94,'Di Kard Avenue, ini Pikachu yang paling sering kalian buka.','N3e'),
(35.64,36.18,'Nomor dua:','N2a'),(36.56,39.02,'Pikachu promo pertama era Scarlet dan Violet.','N2b'),(39.34,41.73,'Bonus pre-order game Pokémon Scarlet dan Violet,','N2c'),(41.94,42.69,'juga di Switch.','N2d'),
(43.10,44.14,'Dan nomor satu…','N1a'),(44.34,45.78,"Pikachu McDonald's Jepang!",'N1b'),(45.93,48.69,'Lebih dari tiga ratus ribu kartu sudah di-grade PSA.','N1c'),(49.04,51.29,'Nggak ada kartu Pikachu lain yang di-grade sebanyak ini.','N1d'),
(51.86,54.49,'Uniknya, tiga dari lima kartu ini nggak keluar dari booster pack.','T1'),(54.81,56.29,'Dua bonus beli game Switch di Jepang,','T2'),(56.39,57.33,'satu lagi…','T3'),(57.47,58.69,"dari Happy Meal McDonald's!",'T4'),
(59.26,61.00,'Kartu Pikachu mana yang ada di binder kamu?','P1'),(61.30,63.51,'Cari kartu Pikachu incaranmu di Kard Avenue!','P2'),
(63.79,67.58,'Follow Kard Avenue buat cerita kartu lainnya, dan download aplikasinya sekarang!','E1')]
GAP={'H1a':.24,'H1b':.42,'H2a':.20,'H2b':.36,'N5a':.18,'N5b':.24,'N5c':.16,'N5d':.32,'N4a':.18,'N4b':.24,'N4c':.32,'N3a':.18,'N3b':.26,'N3c':.26,'N3d':.26,'N3e':.32,
'N2a':.18,'N2b':.22,'N2c':.18,'N2d':.34,'N1a':.85,'N1b':.22,'N1c':.26,'N1d':.36,'T1':.26,'T2':.16,'T3':.22,'T4':.36,'P1':.26,'P2':.40}
json.dump({'P':[list(p)+[F] for p in P],'GAP':GAP},open('align2.json','w'),ensure_ascii=False)
