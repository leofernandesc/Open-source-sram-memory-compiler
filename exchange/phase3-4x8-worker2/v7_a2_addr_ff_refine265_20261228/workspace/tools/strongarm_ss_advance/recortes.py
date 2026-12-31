"""Generate native follow-up excerpts linked to the preserved SS receipt."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'strongarm_nominal_ss'))
from evidence import extract, labels, savecsv
from advance import FOLLOW, OUT, WORK, load

names=labels(OUT/'SS')
extra=load(FOLLOW/'instrumentation.json')
names.update({key:f'v(xdut.{extra[key]["node"]})' for key in
              (*[f'latch_d{b}' for b in range(8)],'latch_clk0','latch_clk4','write_mux_select')})
schedule=load(FOLLOW/'schedule.json')['cycles']
windows=[(528,541)] + [(c['enable_ns']-.15,c['probe_off_ns']+.06) for c in schedule[29:32]]
with (FOLLOW/'waveform.dat').open('rb') as f:
    views,digest,_=extract(f,names,windows)
assert digest==load(FOLLOW/'receipt.json')['files']['waveform.dat']
for segment,view in zip(('c26_write','c29_ten','c30_ten','c31_ten'),views):
    savecsv(WORK/f'followup_{segment}.csv',view)
