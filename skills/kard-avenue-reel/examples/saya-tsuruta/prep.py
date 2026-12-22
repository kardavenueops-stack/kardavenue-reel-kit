from PIL import Image, ImageDraw, ImageFilter
import os
src='/tmp/in_aset/Aset/'; dst='/tmp/v30/assets/'
M={'Audino 74 Black Bolt.png':'audino','Avalugg 37 Steam Siege.jpg':'avalugg','Brionne 40 Sun & Moon.jpg':'brionne','Cloyster 24 BREAKpoint.jpg':'cloyster',
'Eiscue 047.jpg':'eiscue','Goodra 60 Ancient Origins.jpg':'goodra','Horsea 29 Burning Shadows.jpg':'horsea','Indeedee SV59 Shining Fates.jpg':'indeedee',
'Koffing 28 Hidden Fates.jpg':'koffing','Lotad 92.jpg':'lotad','Mareanie 96 Unified Minds.jpg':'mareanie','Morelull 16 Sun & Moon.jpg':'morelull',
'Mudbray 77 Burning Shadows.jpg':'mudbray','Paldean Wooper 129.jpg':'wooper','Piplup 232.jpg':'piplup','Ribombee 79 Evolving Skies.jpg':'ribombee',
'Rowlet 18 Cosmic Eclipse.jpg':'rowlet','Skiddo 17 Vivid Voltage.jpg':'skiddo','Slowpoke 82 Great Encounters.jpg':'slowpoke','Smoochum 075.jpg':'smoochum',
'Volbeat 17 Celestial Storm.jpg':'volbeat','saya-tsuruta-gengar-xy8-24-jp-1.webp':'gengar'}
for f,n in M.items():
    im=Image.open(src+f).convert('RGBA'); w,h=im.size
    if w<700: im=im.resize((734,round(h*734/w)),Image.LANCZOS); w,h=im.size
    # rounded-corner mask (cuts white scan corners); keep existing alpha
    S=4; m=Image.new('L',(w*S,h*S),0); r=int(w*.045*S)
    ImageDraw.Draw(m).rounded_rectangle((S*3,S*3,w*S-S*3,h*S-S*3),r,fill=255)
    m=m.resize((w,h),Image.LANCZOS)
    a=Image.fromarray(__import__('numpy').minimum(__import__('numpy').asarray(im.split()[3]),__import__('numpy').asarray(m)))
    im.putalpha(a); im.save(dst+n+'.png'); im.convert('RGB').save(dst+n+'_flat.png')  # flat for photo/evid worlds
    print(n,im.size)
p=Image.open(src+'Saya Tsuruta.jpg').convert('RGB').resize((720,720),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)); p.save(dst+'saya.png')
