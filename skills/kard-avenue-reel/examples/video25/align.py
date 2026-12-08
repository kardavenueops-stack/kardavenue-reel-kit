import json
# phrase map (raw VO seconds) checked against silencedetect gaps + keyword landmarks
P=[(0.00,2.23,'Satu koma tujuh juta kartu Pokémon.','L1a'),(2.67,4.27,'Semuanya palsu.','L1b'),
(5.22,8.06,'Bea cukai Belanda menemukannya dalam','L2a'),(8.51,9.34,'satu kontainer di Rotterdam.','L2b'),
(9.85,12.10,'Kalau ditumpuk, lebih tinggi dari lima ratus meter!','L3'),
(13.07,14.35,'Sekilas, kelihatan asli.','L4'),
(15.09,15.98,'Gimana cara ngeceknya?','L5a'),(16.47,18.12,'Ini lima caranya, save video ini!','L5b'),
(19.14,20.36,'Satu, bagian belakang.','T1a'),(20.83,25.42,'Bandingkan dengan kartu asli. Yang asli pinggirannya tegas. Yang palsu pudar,','T1b'),(25.76,26.53,'tintanya meluber.','T1c'),
(27.31,27.52,'Dua,','T2a'),(27.88,28.21,'ejaan.','T2b'),(28.88,30.03,'Kartu ini namanya Caterpie,','T2c'),(30.36,31.37,'tapi gambarnya Charizard.','T2d'),(32.04,34.64,'Jolteon ini berevolusi dari "Reevee".','T2e'),(35.33,37.10,'Dan Pokémon tanpa aksen di huruf e?','T2f'),(37.45,38.01,'Waspada!','T2g'),
(38.79,39.92,'Tiga, detail kecil.','T3a'),(40.36,41.63,'Cocokkan dengan scan resmi.','T3b'),(42.23,44.49,'Jirachi palsu ini nulis "PocketMonster",','T3c'),(44.83,46.28,'dan tahun hak ciptanya salah.','T3d'),
(46.88,47.08,'Empat,','T4a'),(47.55,48.17,'pola foil.','T4b'),(48.62,51.18,'Ultra Ball emas yang asli punya kilau emas bertekstur.','T4c'),(51.68,52.12,'Yang palsu?','T4d'),(52.58,53.70,'Polanya beda total.','T4e'),
(54.63,54.88,'Lima,','T5a'),(55.19,55.76,'lapisan tengah.','T5b'),(56.31,61.14,'Di sisi kartu asli ada garis gelap tipis, yang bikin kartunya hampir nggak tembus cahaya.','T5c'),
(61.72,62.11,'Tapi ingat,','L11a'),(62.48,63.80,'kartu palsu sekarang makin rapi.','L11b'),(64.25,65.63,'Satu tes saja belum cukup.','L11c'),
(66.23,67.00,'Cara paling aman?','L12a'),(67.36,68.69,'Beli dari tempat yang jelas.','L12b'),(69.12,71.74,'Di Kard Avenue, setiap kartu dijamin authentic.','L12c'),(72.14,74.08,'Seratus persen asli, guaranteed!','L12d'),
(74.76,77.72,'Follow Kard Avenue, dan download aplikasinya sekarang!','L13')]
# pause after each phrase (tightened): line ends .30, inside .20, hook beats longer
GAP={'L1a':.45,'L1b':.40,'L2b':.30,'L3':.30,'L4':.35,'L5b':.32,'T1c':.32,'T2b':.22,'T2g':.32,'T3d':.32,'T4d':.30,'T4e':.32,'T5c':.32,'L11c':.32,'L12b':.22,'L12c':.25,'L12d':.32,'T2a':.12,'T4a':.12,'T5a':.12}
json.dump({'P':P,'GAP':GAP},open('align.json','w'),ensure_ascii=False)
