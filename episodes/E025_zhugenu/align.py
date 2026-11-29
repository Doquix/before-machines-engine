"""E025 word onsets by pocketsphinx forced alignment against the transcript (real timestamps, not syllable split)."""
from pocketsphinx import Decoder
import json, re
TEXT = ("Picture the lever action rifle hanging by the farmhouse door, ready for anyone in the house to grab. "
"Ming China built a crossbow on the same idea. A box on top held about ten bolts and one lever worked everything. "
"Push it forward and a notch caught the string. Pull it back and the string stretched while the next bolt dropped into the groove. "
"At the end of the pull, the string slipped free and fired, so the crossbow needed no trigger at all. "
"By most accounts, ten bolts could fly in fifteen to twenty seconds. "
"The bow was weak, with a useful range of about seventy meters, so a Ming manual advised poisoning the tips. "
"The same manual said even a scholar or a palace woman could use it to defend themselves. "
"It was built for whoever was left at home to guard the door.")
words = TEXT.split()
norm = [re.sub(r"[^a-z']", '', w.lower()) for w in words]
d = Decoder(samprate=16000, bestpath=False)
raw = open('vo16.raw','rb').read()
d.set_align_text(' '.join(norm))
d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
al = [ (s.word, s.start_frame/100, (s.end_frame+1)/100) for s in d.seg()]
al = [a for a in al if not a[0].startswith('<') and a[0] not in ('sil','[NOISE]','(NULL)')]
out = []
for w,(n,s,e) in zip(words, al):
    out.append(dict(w=w, t=round(s,3), e=round(e,3), asr=n))
print(len(words), len(al))
json.dump(out, open('words_raw.json','w'), indent=0)
for o in out: print(f"{o['t']:6.2f} {o['e']:6.2f} {o['w']}  ({o['asr']})")
