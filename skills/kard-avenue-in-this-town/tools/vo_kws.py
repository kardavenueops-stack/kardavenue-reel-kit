"""vo_kws.py - keyword landmarks in a Bahasa VO with pocketsphinx (offline; HuggingFace/whisper downloads are blocked).

python3 vo_kws.py VO.wav KW.json
KW.json: {"arita": ["1e-12", "AA R IY T AH"], "charizard": ["1e-15"], ...}  (phones optional: needed for words
not in the CMU dictionary - names, Pokémon). Prints "start end word" per hit. English acoustic model on Indonesian
speech: trust distinctive names (artists, Pokémon, set names), ignore hits on common words, and confirm every line
boundary against silencedetect gaps + syllable counts (playbook §19). Lower thresholds (1e-20) = more hits.
"""
import sys, os, json, wave, subprocess, tempfile
from pocketsphinx import Decoder, get_model_path
VO, KW = sys.argv[1], json.load(open(sys.argv[2]))
M = os.path.join(get_model_path(), 'en-us')
tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, 'v.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', VO, '-ac', '1', '-ar', '16000', wav], check=True)
open(os.path.join(tmp, 'kw.txt'), 'w').write(''.join(f'{k} /{v[0]}/\n' for k, v in KW.items()))
with open(os.path.join(tmp, 'd.dict'), 'w') as f:
    f.write(open(os.path.join(M, 'cmudict-en-us.dict')).read())
    for k, v in KW.items():
        if len(v) > 1: f.write(f'{k} {v[1]}\n')
dec = Decoder(hmm=os.path.join(M, 'en-us'), kws=os.path.join(tmp, 'kw.txt'), dict=os.path.join(tmp, 'd.dict'), loglevel='FATAL')
w = wave.open(wav, 'rb'); dec.start_utt(); dec.process_raw(w.readframes(w.getnframes()), full_utt=True); dec.end_utt()
for s in dec.seg(): print(round(s.start_frame / 100, 2), round(s.end_frame / 100, 2), s.word.strip())
