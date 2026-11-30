"""E026 word onsets by pocketsphinx forced alignment against the transcript (real timestamps). Numbers are aligned
as their spoken words and folded back into the caption token."""
from pocketsphinx import Decoder
import json, re
# (display token, spoken words)
T = []
def add(text):
    for w in text.split(): T.append((w, [re.sub(r"[^a-z']", '', w.lower())]))
def num(disp, spoken): T.append((disp, spoken.split()))
add("He beat Rome twice, and winning is what ruined him. In"); num("280", "two hundred eighty"); num("BC,", "b c")
add("Pyrrhus of Epirus landed in Italy with around"); num("25,000", "twenty five thousand"); add("men and"); num("20", "twenty")
add("war elephants. Roman horses had never seen an elephant. They bolted, and the Roman line broke at Heraclea. Pyrrhus won. "
    "But his best officers lay in the field, and no ship could bring new ones from home. Rome refused to talk. "
    "A blind old senator had himself carried into the senate to say no peace. A year later at Asculum, Rome lost around")
num("6,000", "six thousand"); add("men. Pyrrhus lost about"); num("3,500.", "three thousand five hundred")
add("Rome simply raised new legions. Pyrrhus could not. When a friend congratulated him, he answered that one more victory "
    "like that would destroy him. We still use his name for it: a Pyrrhic victory. A win you can't afford to repeat. "
    "He beat Rome twice, and sailed home with almost nothing.")
spoken = [s for _, sp in T for s in sp]
d = Decoder(samprate=16000, bestpath=False)
# words the default dictionary may lack
extra = {'pyrrhus': 'P IH R AH S', 'epirus': 'IH P AY R AH S', 'heraclea': 'HH EH R AH K L IY AH', 'asculum': 'AE S K Y AH L AH M',
         'pyrrhic': 'P IH R IH K'}
for w, ph in extra.items():
    try: d.add_word(w, ph, True)
    except Exception as e: print('add_word', w, e)
raw = open('audio/vo16.raw', 'rb').read()
d.set_align_text(' '.join(spoken))
d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
al = [(s.word, s.start_frame / 100, (s.end_frame + 1) / 100) for s in d.seg()]
al = [a for a in al if not a[0].startswith('<') and a[0] not in ('sil', '[NOISE]', '(NULL)')]
print(len(spoken), len(al))
out = []; i = 0
for disp, sp in T:
    seg = al[i:i + len(sp)]; i += len(sp)
    out.append(dict(w=disp, t=round(seg[0][1], 3), e=round(seg[-1][2], 3), asr=' '.join(a[0] for a in seg)))
json.dump(out, open('words_raw.json', 'w'), indent=0)
for o in out: print(f"{o['t']:6.2f} {o['e']:6.2f} {o['w']}  ({o['asr']})")
