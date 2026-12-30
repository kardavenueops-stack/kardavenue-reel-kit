import json
W=json.load(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/words.json'))
SRC=__import__('os').environ.get('KARD_VO','vo.wav')
# extra breath at the beats that need it (original seconds, added seconds). VO speed is untouched.
INS=[(21.58,.60),(22.52,.35),(24.10,.40),(26.76,.35),(36.10,.40),(38.05,1.50),(42.46,1.80),(47.84,.30),(51.12,.30),(53.98,.75),(56.46,1.00),(59.08,.25),(62.82,.35),(66.10,.15)]
KEEP=12.9
def M(t): return t+sum(d for p,d in INS if t>=p)
END=M(81.45)+.6
KAD=[(8.3,15.55),(26.9,42.4),(59.1,66.05),(70.7,73.65)]   # Kadabra speaks (original seconds)
def kad(t): return any(a<=t<b for a,b in KAD)
