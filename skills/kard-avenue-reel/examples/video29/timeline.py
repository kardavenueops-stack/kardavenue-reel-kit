import json
M=json.load(open('tmap.json'))
def nt(t):
    best=0
    for i,(c,n) in enumerate(M['map']):
        if c<=t+1e-6: best=i
    c,n=M['map'][best]; return round(n+(t-c)-0.01*best,3)
# key, old start, old end, VO, caption
P=[('h2',1.39,5.97,'Coba bayangin… gambar iseng kamu jadi kartu Pokémon paling dicari tahun ini.',"Imagine your doodle becoming one of the most wanted Pokémon cards of the year."),
('l2',6.59,8.42,'Itu yang kejadian sama Kazuki Minami.','That’s what happened to Kazuki Minami.'),
('l3a',9.57,13.01,'Tahun dua ribu dua puluh empat, dia pertama kali ikut kontes ilustrasi Pokémon.','In 2024, they entered a Pokémon illustration contest for the first time.'),
('l3b',13.56,15.81,'Masalahnya… dia nggak tahu mau gambar apa.','The problem? They had no idea what to draw.'),
('l4',16.39,20.37,'Sampai dia lihat anjingnya sendiri lagi nguap, sambil garuk-garuk telinga.','Until they saw their own dog yawning and scratching its ear.'),
('l5',21.02,25.29,'Jadilah Pikachu ini. Santai, polos, kayak anjingnya di rumah.','And this Pikachu was born. Relaxed, innocent, just like the dog at home.'),
('l6',26.05,29.96,'Lawannya? Lebih dari sepuluh ribu karya dari seluruh dunia.','The competition? Over 10,000 entries from around the world.'),
('l7',30.61,33.67,'Dan Pikachu sederhana itu… menang Grand Prize.','And that simple Pikachu… won the Grand Prize.'),
('l8',34.33,37.03,'Katanya, "Hadiah ini juga punya anjing saya."','In their words: “This prize belongs to my dog too.”'),
('l9',37.75,41.78,'Tapi nggak semua orang terima. Ada juga yang protes, "Masa Pikachu doang menang?"','But not everyone agreed. Some complained, “A Pikachu won? Really?”'),
('l10a',42.36,45.30,'Minami nggak balas di kolom komentar.','Minami didn’t reply in the comments.'),
('l10b',45.98,46.85,'Dia balas lewat kartu.','They replied with a card.'),
('l11a',47.18,50.31,'Dua tahun kemudian, muncul Mega Rayquaza ex Special Illustration Rare…','Two years later: Mega Rayquaza ex Special Illustration Rare…'),
('l11b',50.68,52.30,'chase card nomor satu di Delta Reign.','the #1 chase card in Delta Reign.'),
('l12',53.17,56.70,'Dari Pikachu yang ngantuk… ke naga legendaris yang bersinar emas.','From a sleepy Pikachu… to a legendary dragon glowing gold.'),
('l13',57.23,60.20,'Gaya beda, rasa sama: Pokémon yang terasa hidup.','Different style, same feeling: Pokémon that feel alive.'),
('l14a',61.05,64.09,'Rayquaza-nya ada di Storm Emeralda, versi Jepang Delta Reign.','This Rayquaza is in Storm Emeralda, the Japanese version of Delta Reign.'),
('l14b',64.61,66.11,'Box-nya ready di Kard Avenue!','The box is ready at Kard Avenue!'),
('l15',66.80,69.47,'Pikachu pemenang kontesnya? Bisa kamu pre-order juga!','The contest-winning Pikachu? You can pre-order it too!'),
('l16',70.05,72.50,'Follow Kard Avenue dan download aplikasinya sekarang!','Follow Kard Avenue and download the app now!')]
# inner word cues (old times) -> new
CUE={'coba':1.39,'gambar_iseng':2.35,'jadi_kartu':3.49,'paling':4.60,'pertama':11.09,'masalah':13.56,'nggaktahu':14.56,'garuk':19.22,'santai':22.70,'kayak':24.44,
'lebih':26.93,'seluruh':27.92,'menang':32.24,'hadiah':35.26,'ada_protes':39.36,'masa':40.66,'kolom':44.19,'dia_balas':45.98,'special':49.04,'chase':50.68,
'ke_naga':54.74,'pokemon_hidup':59.16,'versi':63.14,'box':64.61,'bisa':68.28}
T={'lines':[[nt(a),nt(b),vo,cap,k] for k,a,b,vo,cap in P],'cue':{k:nt(v) for k,v in CUE.items()},'total':M['total']}
json.dump(T,open('timeline.json','w'),indent=0,ensure_ascii=False)
for l in T['lines']: print(l[4],l[0],l[1])
