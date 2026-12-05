"""Causal observations for the frozen 90 ns SRAM pilot."""
import numpy as np

LOW, MID, HIGH = .36, .9, 1.44


class Trace:
    def __init__(self, path):
        with path.open() as f:
            labels=f.readline().lower().split()
            data=np.loadtxt(f,ndmin=2)
        if (not labels or labels[0]!='time' or len(labels)!=len(set(labels)) or data.shape[1]!=len(labels)
                or len(data)<2 or not np.isfinite(data).all() or not np.all(np.diff(data[:,0])>0)):
            raise ValueError(f'Onda inválida: {path}')
        self.t=data[:,0]*1e9
        self.nodes=dict(zip(labels[1:],data[:,1:].T,strict=True))

    def window(self, vector, start, end):
        if start>=end or start<self.t[0] or end>self.t[-1]:
            raise ValueError('Janela fora da onda.')
        y=self.nodes[vector.lower()]
        inside=(self.t>start)&(self.t<end)
        return np.r_[start,self.t[inside],end], np.r_[np.interp(start,self.t,y),y[inside],np.interp(end,self.t,y)]

    def edges(self, vector, start, end, rising=True, level=MID):
        t,v=self.window(vector,start,end)
        cross=(v[:-1]<level)&(v[1:]>=level) if rising else (v[:-1]>=level)&(v[1:]<level)
        return [float(t[i]+(level-v[i])*(t[i+1]-t[i])/(v[i+1]-v[i])) for i in np.flatnonzero(cross)]

    def bounds(self, vector, start, end, bit):
        _,v=self.window(vector,start,end)
        lo,hi=float(v.min()),float(v.max())
        return {'min_v':lo,'max_v':hi,'passed':lo>=HIGH if bit else hi<=LOW}

    def valid_since(self, vector, start, end, bit):
        if start>=end:
            return None
        t,v=self.window(vector,start,end)
        level=HIGH if bit else LOW
        bad=np.flatnonzero(v<level if bit else v>level)
        if not len(bad):
            return start
        i=bad[-1]
        return None if i+1==len(v) else float(t[i]+(level-v[i])*(t[i+1]-t[i])/(v[i+1]-v[i]))


def analyze(path, cfg):
    public=Trace(path/'waveform.dat')
    internal=Trace(path/'internal.dat')
    if min(public.t[-1],internal.t[-1])<89.999:
        raise ValueError('Horizonte de 90 ns incompleto.')
    write,= (c for c in cfg['cycles'] if c['operation']=='write')
    read,= (c for c in cfg['cycles'] if c['operation']=='read')
    idle=min((c for c in cfg['cycles'] if c['rise_ns']>read['rise_ns']),key=lambda c:c['rise_ns'])
    # The plan identifies cycles from public CLK. All internal crossings and
    # ordering are judged on the measured cycle, not the TT design target.
    public_rises=public.edges('v(CLK)',0,public.t[-1])
    def clock(c):
        return min(public_rises,key=lambda at:abs(at-c['rise_ns']))
    read_start,next_start=clock(read),clock(idle)
    if not clock(write)<read_start<next_start:
        raise ValueError('Identidade dos ciclos públicos divergente.')
    def vec(label):
        return f'v({cfg["labels"][label]})'
    def edge(label,rising=True,start=read_start):
        crossings=internal.edges(vec(label),start,next_start,rising)
        return crossings[0] if len(crossings)==1 else None
    def before(*values):
        return all(x is not None for x in values) and all(a<b for a,b in zip(values,values[1:]))
    controls={label:edge(label) for label in ('read_q','readq_pclk','readq_sclk','pclk','dec7',
              'sclk_phase','sclk_delayed_phase')}
    lanes=[]
    for i in range(8):
        bit=(read['expected']>>i)&1
        win=(write['sample_start_ns'],write['sample_end_ns'])
        hold=(write['sample_start_ns'],read['sample_end_ns'])
        rwin=(read['sample_start_ns'],read['sample_end_ns'])
        q,qb=vec(f'r7_q{i}'),vec(f'r7_qb{i}')
        write_levels=[internal.bounds(v,*win,b) for v,b in ((q,bit),(qb,1-bit))]
        retained=[internal.bounds(v,*hold,b) for v,b in ((q,bit),(qb,1-bit))]
        data=public.bounds(f'v(DATA{i})',*rwin,bit)
        wl=[edge(f'r7_wl_{s}_gate{i}') for s in ('left','right')]
        s,sf=edge(f'sclk_local{i}'),edge(f'sclk_local{i}',False)
        cap=edge(f'output_capture_clk{i}')
        bl,blb=vec(f'bl{i}'),vec(f'blb{i}')
        prech=[k for k in cfg['labels'] if k.startswith(f'prech_gate{i}_')]
        on=[edge(k,False) for k in prech]
        first,last=(min(on),max(on)) if on and None not in on else (None,None)
        diff=None if s is None else float((np.interp(s,internal.t,internal.nodes[bl])
                     -np.interp(s,internal.t,internal.nodes[blb]))*(2*bit-1))
        ds=internal.valid_since(vec(f'output_capture_d{i}'),s,cap,bit) if before(s,cap) else None
        recovery=[internal.valid_since(v,last,next_start,1) for v in (bl,blb)] if last is not None else []
        checks=dict(write=all(x['passed'] for x in write_levels),retention=all(x['passed'] for x in retained),
            readback=data['passed'],wl_sclk_capture=all(before(w,s,cap,sf) for w in wl),
            differential=diff is not None and diff>=.005,output_stable=before(ds,cap),
            precharge_order=before(sf,first),precharge_recovered=len(recovery)==2 and all(before(x,next_start) for x in recovery))
        lanes.append(dict(bit=i,expected=bit,passed=all(checks.values()),checks=checks,
            write_q_qb=write_levels,retention_q_qb=retained,data=data,wl50_ns=wl,sclk50_ns=s,capture50_ns=cap,
            output_d_valid_since_ns=ds,output_d_margin_ns=cap-ds if ds is not None else None,
            signed_bl_diff_at_sclk_v=diff,sclk_fall50_ns=sf,prech_first_fall50_ns=first,
            precharge_margin_ns=first-sf if first is not None and sf is not None else None,
            bl_blb_recovered_since_ns=recovery))
    passed=all(lane['passed'] for lane in lanes)
    return dict(status='PASS_CAUSAL_90NS' if passed else 'FAIL_CAUSAL_90NS',
                scope='One write/read sequence, address 7, 90 ns',public_read_clock_ns=read_start,
                next_public_clock_ns=next_start,control_edge50_ns=controls,lanes=lanes)
