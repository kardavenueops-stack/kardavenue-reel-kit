"""Where things live. Override with env vars; nothing here is tied to one machine."""
import os,glob
HERE=os.path.dirname(os.path.abspath(__file__))
def _kit():
    c=[os.environ.get('KARD_KIT',''),HERE+'/../..',HERE+'/..']+glob.glob(os.path.expanduser('~/.claude/skills/synced/*/kard-avenue-reel'))
    for p in c:
        if p and os.path.exists(p+'/assets/07_kard_logo.png'): return os.path.abspath(p)
    raise SystemExit('Set KARD_KIT to the kard-avenue-reel skill folder')
KIT=_kit()                                                   # logo, end card, fonts, sound pack
ASSETS=os.environ.get('KARD_ASSETS',HERE+'/assets').rstrip('/')+'/'  # card scans (prep_assets.py), photos, VO
PERSON=ASSETS+'person_photo.jpg'     # portrait supplied by the user
PERSON_CUT=ASSETS+'person_cut.png'   # made by cut_person.py
PHOTO2=ASSETS+'photo2.jpg'           # second photo, shown as a print on the desk
VO=os.environ.get('KARD_VO',ASSETS+'vo.wav')
