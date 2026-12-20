"""Build the StrongARM TT replay and record its preflight. No SPICE process."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np

BASE = Path("build/phase3")
REFERENCE = BASE / "data3_tt_20261120"
HIST = BASE / "sense3_preconditioned_20261120"
PEX = BASE / "danilo_ss_ff2_spaced_pex_sealed/extracted_rc.spice"
START, STOP = 188., 247.
VDD = 1.8
LOW, HIGH = .2*VDD, .8*VDD
MODEL_BOUND = 1.95
SIGNALS = {"bl":"rc8210","blb":"rc8222","sclk":"rc8585","capture":"rc6338",
           "read_q":"rc6243","prech":"rc8510"}
CYCLES = {15:{"base_ns":190,"expected":1},16:{"base_ns":210,"expected":0},
          17:{"base_ns":230,"expected":0}}
NMODEL = "sky130_fd_pr__nfet_01v8"
PMODEL = "sky130_fd_pr__pfet_01v8"
RESET_NAMES = ("xr_di_bl","xr_di_blb","xr_sab","xr_sa")
SOURCES = {"bl":"vbl","blb":"vblb","sclk":"vsclk","capture":"vcapture",
           "read_q":"vreadq","prech":"vprech_ref"}
VOLTAGES = {k:f"v({k})" for k in (*SIGNALS,"sa","sab","dout","doutb","d","q","vdd")}
VOLTAGES.update({k:f"v(xsa.{k})" for k in ("di_bl","di_blb","ntail")})
CURRENTS = {k:f"i({name})" for k,name in {**SOURCES,"supply":"vvdd"}.items() if k in
            ("bl","blb","sclk","supply")}
CURRENTS.update({k:f"@m.xsa.{k}.m{model}[id]" for k,model in
                 [("xtail",NMODEL),("xin_bl",NMODEL),("xin_blb",NMODEL),*((r,PMODEL) for r in RESET_NAMES)]})


class InputCommonMode(ValueError):
    """The archived stimulus exceeds the predeclared input bounds."""


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path,data):
    path.write_text(json.dumps(data,indent=2)+"\n")


def crossing(t,y,level,rising):
    hit = (y[:-1]<level)&(y[1:]>=level) if rising else (y[:-1]>level)&(y[1:]<=level)
    i = np.flatnonzero(hit)
    return t[i]+(t[i+1]-t[i])*(level-y[i])/(y[i+1]-y[i])


def read_input():
    wave = REFERENCE/"waveform.dat"
    with wave.open() as f:
        head = f.readline().split()
        columns = [head.index(f"v(xdut.{alias})") for alias in SIGNALS.values()]
        raw = np.loadtxt(f,usecols=[0,*columns])
    t=raw[:,0]*1e9
    require(np.all(np.diff(t)>0) and t[0]<START<STOP<t[-1],"unsorted or incomplete archived axis")
    axis=np.r_[START,t[(t>START)&(t<STOP)],STOP]
    volt={k:np.interp(axis,t,raw[:,i]) for i,k in enumerate(SIGNALS,1)}
    return axis,volt


def clip_edge(axis,v,low,high,level,rising):
    events = crossing(axis,v,level,rising)
    hit = events[(events>=low)&(events<=high)]
    require(len(hit)==1,"ambiguous edge in archived waveform")
    return float(hit[0])


def measure_replay(axis,v):
    for signal in ("bl","blb"):
        if np.max(abs(v[signal]))>=MODEL_BOUND:
            raise InputCommonMode(f"Input magnitude exceeds thin-oxide model voltage: {signal}")
    cycles={}
    for number, case in CYCLES.items():
        base=case["base_ns"]
        cap=clip_edge(axis,v["capture"],base+9,base+12,.5*VDD,True)
        up=[clip_edge(axis,v["sclk"],base+1,base+8,level*VDD,True) for level in (.2,.5,.8)]
        fall=[clip_edge(axis,v["sclk"],cap,base+17,level*VDD,False) for level in (.8,.5,.2)]
        require(up[-1]<cap<fall[0],"nominal capture outside evaluation")
        active=(axis>=up[-1])&(axis<=cap)
        require(min(np.interp(cap,axis,v[k]) for k in ("read_q","sclk","prech"))>=HIGH and
                min(v["read_q"][active])>=HIGH, "capture is not an enabled read")
        first=[float(np.interp(up[0],axis,v[k])) for k in ("bl","blb")]
        middle=[float(np.interp(up[1],axis,v[k])) for k in ("bl","blb")]
        b20,b50 = sum(first)/2,sum(middle)/2
        # At the beginning of evaluation both gates are strongly biased for an NMOS
        # input pair with a conducting tail near VSS. The actual VGS is checked after the run.
        if min(first+middle) <= .738:
            raise InputCommonMode(f"C{number}: insufficient early gate bias for a thin-oxide NMOS pair")
        cycles[number]=dict(**case,capture_ns=cap,sclk_up_20_50_80_ns=up,sclk_down_80_50_20_ns=fall,
             capture_margin_until_sclk_fall80_ns=fall[0]-cap,bl_blb_at_rise20_v=first,
             bl_blb_at_rise50_v=middle,cm_at_sclk20_v=b20,cm_at_sclk50_v=b50,
             delta_at_sclk20_v=first[1]-first[0],delta_at_sclk50_v=middle[1]-middle[0])
    return cycles


def validate_circuit(out):
    core=(out/"strongarm.spice").read_text().splitlines()
    cards={line.split()[0].lower():line.split() for line in core if line.startswith("X")}
    devices={name:dict(d=d,g=g,s=s,b=b,model=model,w=width.split("=")[1],l=length.split("=")[1])
             for name,(_,d,g,s,b,model,width,length) in cards.items()}
    require(len(devices)==11 and all(card["model"] in (NMODEL,PMODEL) and
            card["b"]==("VSS" if card["model"]==NMODEL else "VDD") for card in devices.values()),
            "invalid MOS or bulk map")
    reset=[devices[k] for k in RESET_NAMES]
    require({r["d"] for r in reset}=={"DI_BL","DI_BLB","SA","SAB"} and
            all(r["model"]==PMODEL and r["g"]=="SCLK" and r["s"]=="VDD" for r in reset),
            "incomplete internal reset")
    require(devices["xtail"]["g"]=="SCLK" and devices["xtail"]["d"]=="NTAIL" and devices["xtail"]["s"]=="VSS",
            "tail not on nominal control")
    require(devices["xin_bl"]["g"]=="BL" and devices["xin_blb"]["g"]=="BLB" and
            devices["xin_bl"]["d"]==devices["xln_sab"]["s"] and
            devices["xin_blb"]["d"]==devices["xln_sa"]["s"] and
            devices["xln_sab"]["d"]=="SAB" and devices["xln_sa"]["d"]=="SA","wrong latch polarity")
    lib=(out/"cells.spice").read_text()
    for name,pins in {"buf_1":"A VGND VNB VPB VPWR X","dfxtp_2":"CLK D VGND VNB VPB VPWR Q",
                       "mux2_1":"A0 A1 S VGND VNB VPB VPWR X"}.items():
        require(f".subckt sky130_fd_sc_hd__{name} {pins}" in lib,"invalid PDK cell pinout")
    return devices


def build_run(out,axis,values):
    run=out/"run"
    run.mkdir()
    for name in ("strongarm.spice","cells.spice"):
        shutil.copyfile(out/name,run/name)
    np.savetxt(out/"replay.csv",np.column_stack((axis,*values.values())),delimiter=",",
               header="time_ns,"+",".join(values),comments="",fmt="%.16e")
    with (run/"stimuli.spice").open("w") as stim:
        relative=(axis-START)*1e-9
        stim.write("* Voltage replay of historic terminals, 188..247 ns\nVVDD vdd 0 1.8\n")
        for key,name in SOURCES.items():
            stim.write(f"{name} {key} 0 PWL(\n")
            pairs=[f"{t:.16e} {v:.16e}" for t,v in zip(relative,values[key])]
            for i in range(0,len(pairs),4):
                stim.write("+ "+" ".join(pairs[i:i+4])+"\n")
            stim.write("+ )\n")
    v=" ".join(VOLTAGES.values())
    i=" ".join(CURRENTS.values())
    (run/"bench.spice").write_text(f"""* Conventional 11-MOS StrongARM, independent schematic replay
.lib "/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice" tt
.temp 27
.options method=gear reltol=1e-4 vabstol=1e-8 iabstol=1e-12
.options klu
.include "cells.spice"
.include "strongarm.spice"
.include "stimuli.spice"
XSA bl blb sclk vdd 0 sa sab strongarm_tt_v0
XBUF_SA sa 0 0 vdd vdd dout sky130_fd_sc_hd__buf_1
XBUF_SAB sab 0 0 vdd vdd doutb sky130_fd_sc_hd__buf_1
XMUX q dout read_q 0 0 vdd vdd d sky130_fd_sc_hd__mux2_1
XFF capture d 0 0 vdd vdd q sky130_fd_sc_hd__dfxtp_2
.save {v} {i}
.control
set num_threads=1
set noaskquit
set wr_singlescale
set wr_vecnames
tran 10p 59n 0 25p
wrdata waveform.dat {v}
wrdata currents.dat {i}
quit
.endc
.end
""")
    return {p.name:sha(p) for p in sorted(run.glob("*.spice"))}


def preflight(out):
    receipt=read(REFERENCE/"simulation.json")
    spec=read(REFERENCE/"preflight.json")
    historical_gate=read(HIST/"control_gate.json")
    require(receipt["status"]=="PASS" and sha(REFERENCE/"waveform.dat")==receipt["waveform_sha256"] and
            sha(REFERENCE/"preflight.json")==receipt["preflight_sha256"] and sha(PEX)==spec["pex_sha256"],
            "TT source identity mismatch")
    require(historical_gate["verdict"]=="VALIDATED" and
            historical_gate["result_sha256"]==sha(HIST/"control/result.json"),"archived control not validated")
    require((out/"models_check.txt").read_text().startswith("319 hashes") and
            len(read(REFERENCE/"model_hashes.json"))==319,"model verification absent")
    pairs=read(REFERENCE/"probes.json")
    require(pairs["_84_.Q"]==SIGNALS["read_q"] and pairs["_62_.Y"]==SIGNALS["capture"],"capture or select pin drift")
    require(spec["conditions"]["corner"]=="tt" and spec["conditions"]["temp_c"]==27 and
            spec["conditions"]["vdd_v"]==VDD,"unexpected history PVT")
    devices=validate_circuit(out)
    axis,volt=read_input()
    cycles=measure_replay(axis,volt)
    hashes=build_run(out,axis,volt)
    return dict(preflight="READY", candidates=1, allowed_spice_runs=1,
                source={"pex_sha256":spec["pex_sha256"],"waveform_sha256":receipt["waveform_sha256"],
                        "model_hashes_sha256":sha(REFERENCE/"model_hashes.json"),
                        "library":(out/"library.sha256").read_text().strip(),"nodes":SIGNALS,
                        "control_gate_sha256":sha(HIST/"control_gate.json")},
                topology=devices, replay_samples=len(axis), reference_ns=[START,STOP],
                exact_native_samples=True, replay_extrema_v={k:[float(min(v)),float(max(v))] for k,v in volt.items()},
                cycles=cycles, deck_hashes=hashes, replay_sha256=sha(out/"replay.csv"),
                conditions={"corner":"tt","temp_c":27,"vdd":VDD,"method":"gear","solver":"KLU",
                            "horizon_ns":59,"max_step_ps":25,"timeout_s":120},
                criteria={"expected_latch_and_d_continuous_to_capture":True,"levels_v":[LOW,HIGH],
                          "recovery_four_nodes_high_before_next_cycle":True,"current_marker_a":1e-6,
                          "model_abs_upper_v":MODEL_BOUND,"capture_reference_ns_from_PEX":True},
                limits=["Ideal replay of BL/BLB and clock at named historical terminals.",
                        "PRECH is an observation only. No active bitline array or extracted comparator routing.",
                        "Peak currents and integrated charge are specific to this schematic and fixture."])


def main():
    out=Path(sys.argv[1])
    with (out/"preflight.json").open("x") as gate:
        try:
            result=preflight(out)
        except InputCommonMode as exc:
            result=dict(preflight="INPUT_COMMON_MODE_NOT_SUPPORTED", reason=str(exc))
        except (ValueError,KeyError,OSError) as exc:
            result=dict(preflight="NOT_READY", reason=str(exc))
        json.dump(result,gate,indent=2)
        gate.write("\n")
    print(result["preflight"],result.get("reason",""))


if __name__=="__main__":
    main()
