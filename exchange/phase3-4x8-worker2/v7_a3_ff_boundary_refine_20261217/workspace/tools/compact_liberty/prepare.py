"""Dry-run or stage three bounded diagnostic decks from the sealed nominal fixture."""
import argparse
import json
from pathlib import Path
import re
import tempfile

from build import CORNERS, PEX, archive, dump, require, sha

PWL = re.compile(r'(?m)^(V_(\w+) \S+ 0) PWL\(([^)]*)\)$')
PORTS = ('CLK', 'CSb', 'OEb', 'WEb', 'ADDR0', 'ADDR1', *(f'DATA{i}' for i in range(8)))
SHIFT = 70
FREEZE = 108.5
REPLAY = 206.5
STOP = 306.5 + SHIFT
STATIC = (124, 134)
PILOT_STOP = 3
VERSION = 3
V4 = 4
V4_STATIC = (250, 260)
V4_SHIFT = {'complement': 95, 'full': 212}
INPUT_FILES = ('bench.spice', 'binding.spice', 'fabric.spice', 'model_hashes.json')


def pwl_points(text):
    fields = text.replace("\n+", " ").split()
    return [(float(t.removesuffix('n')), float(v)) for t,v in zip(fields[::2],fields[1::2])]


def voltage(points, t):
    if t <= points[0][0]:
        return points[0][1]
    for (a,v), (b,w) in zip(points, points[1:]):
        if t <= b:
            return v+(w-v)*(t-a)/(b-a)
    return points[-1][1]


def modify(original, reads=None, *, pilot=False, v4_kind=None):
    require(v4_kind in (None, *V4_SHIFT) and not (pilot and v4_kind), 'diagnostic kind')
    shift = V4_SHIFT[v4_kind] if v4_kind else SHIFT
    restore = REPLAY + shift - 4.5
    host_on, host_payload = (266, 261) if v4_kind else (140, 135)
    host_off = restore - 1
    static_window = V4_STATIC if v4_kind else STATIC
    head, control = original.split('.control\n', 1)
    vectors = [f'v({p})' for p in (*PORTS,'VDD','VSS','HOST_EN','HOST_WEAK_EN')]
    vectors += ['i(VDD_SRC)', *(f'i(V_DUT{i})' for i in range(8)),
                *(f'i(V_SENSE_HOST{i})' for i in range(8)),
                *(f'i(V_SENSE_WEAK{i})' for i in range(8))]
    events, static = {}, {}
    times = {pin:145+9*j for j,pin in enumerate(PORTS)}
    if v4_kind:
        times = {'CLK':271}
        if v4_kind=='full':
            times.update({pin:296+9*j for j,pin in enumerate(PORTS[1:])})

    def change(m):
        lead, name, text = m.groups()
        points = pwl_points(text)
        level = voltage(points,FREEZE)
        front = [(t,v) for t,v in points if t < FREEZE] + [(FREEZE,level)]
        is_data = name.startswith('HOST') and name[4:].isdigit()
        pin = 'DATA'+name[4:] if is_data else name
        current = level

        def set_at(t, value):
            nonlocal current
            front.extend([(t,current),(round(t+.05,5),value)])
            current = value

        if name == 'HOST_EN':
            set_at(host_on,1.8)
            set_at(host_off,0)
        if is_data:
            set_at(host_payload,0)
        if name in PORTS[:6]:
            static[name] = level
            vectors.append(f'i(V_{name})')
        if pin in times:
            t = times[pin]
            require(current in (0,1.8), pin)
            start = current
            set_at(t,1.8-start)
            dwell = 12 if v4_kind and pin=='CLK' else 4.5
            set_at(t+dwell,start)
            events[pin] = dict(first_ns=t, second_ns=t+dwell, baseline_v=start,
                               current=f'i(v_dut{pin[4:]})' if is_data else f'i(v_{pin.lower()})',
                               sign=-1)
            if dwell==12:
                events[pin].update(post_baseline_ns=(10,11), extended_charge_ns=11)
        replay_level = voltage(points,REPLAY)
        if current != replay_level:
            set_at(restore,replay_level)
        front.append((REPLAY+shift,replay_level))
        pts = front + [(round(t+shift,5),v) for t,v in points if REPLAY < t <= 306.5]
        require(all(a[0]<b[0] for a,b in zip(pts,pts[1:])), name)
        fields = [f'{t:g}n {v:g}' for t,v in pts]
        lines = [' '.join(fields[j:j+8]) for j in range(0,len(fields),8)]
        return lead+' PWL('+'\n+ '.join(lines)+')'

    head = PWL.sub(change, head)
    require(set(events)==set(times), 'missing public sources')
    head = re.sub(r'(?m)^\.save .*\n', '', head)
    # Retain only selected native vectors. The monitor requires both exports.
    head += '.save '+' '.join(vectors)+'\n'
    modes, tran = control.split('tran ',1)
    require(tran.splitlines()[0] == '10p 886.5n 0 25p', 'nominal tran settings')
    horizon = PILOT_STOP if pilot else 306.5 + shift
    deck = head+'.control\n'+modes+f'tran 10p {horizon:g}n 0 25p\n'
    deck += 'wrdata waveform.dat '+' '.join(vectors)+'\n'
    deck += 'wrdata currents.dat v(vdd) i(vdd_src)\nquit\n.endc\n.end\n'
    plan = dict(version=V4 if v4_kind else VERSION, kind=v4_kind or ('pilot' if pilot else 'full'), horizon_ns=horizon,
                vectors=[v.lower() for v in vectors])
    if not pilot:
        plan.update(static_ns=static_window, static_levels=static, pulse_windows=events,
                    history_shift_ns=shift, readback=reads or [])
    return deck, plan


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archives', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--dry-run', action='store_true')
    p.add_argument('--pilot', action='store_true', help='stage only TT with a 3 ns stop')
    a = p.parse_args()
    if not a.dry_run:
        require(not a.out.exists(), f'Output already exists: {a.out}')
    cases = {}
    z, digest = archive(a.archives, '*nominal_acesso_io_potencia.zip')
    with z:
        for corner in ('TT',) if a.pilot else CORNERS:
            receipt = json.loads(z.read(f'{corner}/receipt.json'))
            require(receipt['physical_pex_sha256']==PEX, corner)
            data = {}
            for name in (*INPUT_FILES, 'schedule.json'):
                raw = z.read(f'{corner}/{name}')
                require(sha(raw)==receipt['files'][name], name)
                data[name] = raw
            schedule = json.loads(data.pop('schedule.json'))
            reads = [dict(cycle=c['cycle'], word=c['expected'], address=c['row'],
                          start_ns=c['fall_ns']+SHIFT+3, end_ns=c['fall_ns']+SHIFT+5)
                     for c in schedule['cycles'][11:15]]
            require([r['word'] for r in reads]==[255,0,255,0], corner)
            deck, plan = modify(data['bench.spice'].decode(), reads, pilot=a.pilot)
            require(f'sky130.lib.spice" {corner.lower()}' in deck, corner)
            require(deck.count('\ntran ')==1 and 'stop when' not in deck, corner)
            data['bench.spice'] = deck.encode()
            plan.update(input_archive_sha256=digest, physical_pex_sha256=PEX,
                        nominal_deck_sha256=receipt['files']['bench.spice'],
                        files={n:sha(b) for n,b in data.items()}, state='PREPARED_OFFLINE')
            cases[corner] = data, plan
            print(corner, plan['kind'], plan['horizon_ns'], 'ns', plan['files']['bench.spice'])
    if not a.dry_run:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=a.out.parent) as work:
            staged = Path(work)/'prepared'
            staged.mkdir()
            for corner, (data, plan) in cases.items():
                dest = staged/corner
                dest.mkdir()
                for name, raw in data.items():
                    (dest/name).write_bytes(raw)
                dump(dest/'plan.json', plan)
            staged.rename(a.out)


if __name__ == '__main__':
    main()
