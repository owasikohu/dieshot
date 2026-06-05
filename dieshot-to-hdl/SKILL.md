---
name: dieshot-to-hdl
description: >
  Reverse-engineer ANY integrated circuit from a die-shot photo + datasheet into a
  functional-compatible netlist / behavioral HDL, and verify it with an HDL simulator.
  Works for any chip class: CPUs/MCUs, ALUs & datapaths, address decoders/PLAs/control
  logic, memories/ROMs, state machines, bus/peripheral controllers, sound chips, video
  chips, glue logic. Use when the user wants to: reverse-engineer a chip or one of its
  blocks from die images, build behavioral Verilog of an old NMOS/PMOS/CMOS chip, read
  gigapixel die photos, floorplan a die, extract structure/devices, or validate generated
  HDL against documented behavior. Triggers: "die shot", "dieshot", "ダイショット",
  "reverse engineer this chip", "netlist from die", "HDL from datasheet+die",
  siliconpr0n / visual6502 images. Produces FUNCTIONAL compatibility; bit/cycle-exact
  needs real-chip validation.
---

# Die-shot → functional-compatible HDL (any chip)

A proven 5-phase pipeline: a die photo + datasheet → verified, synthesizable behavioral HDL.
**die = STRUCTURE; datasheet + domain knowledge = FUNCTION; simulator + independent ground
truth = VERIFICATION.** The discipline that makes it trustworthy is keeping observation,
inference, and validation separate so you can't fool yourself.

## Core principle (read first)
- **die gives structure reliably**: block boundaries, repetition counts, bit-widths, cell
  type (ROM/PLA/regfile/datapath/FSM/random logic), bus directions, pad→pin mapping.
- **die usually does NOT give** exact net connectivity, transistor enh/dep type, or ROM/PLA
  bit contents from a single metal-on optical image (metal occludes; implant programming is
  invisible). Take these from the datasheet + domain reasoning, tagged inferred.
- **function** comes from the datasheet/public spec + domain knowledge — legitimate inference.
- **NO circular validation**: never let an existing reimplementation BOTH fill your gaps AND
  grade you — the "match" would only prove you copied it. Validate against an INDEPENDENT
  ground truth (datasheet-documented behavior, real-chip I/O capture, or — only as a labeled
  weak cross-check — a different-lineage model).

## Environment (no sudo)
- Python venv: `pyvips[binary]` (gigapixel I/O), `opencv-python-headless`, `scikit-image`,
  `scipy`, `numpy`, `pillow`, `networkx`, `shapely`, `matplotlib`. DB = stdlib `sqlite3`.
- HDL sim: **Icarus Verilog** (`iverilog -g2012` / `vvp`). Verilator/yosys/GTKWave optional
  (micromamba + conda-forge, no sudo).
- Bundled helpers in `scripts/`: `make_overview.py` (any chip), `compare_vectors.py` (any
  chip), plus domain examples `gen_opl_tables.py` & `fft_verify.py` (sound chips).

## The pipeline

### Phase 0 — Fix the compatibility spec BEFORE looking at the die
From the datasheet/public spec, write down the external contract and turn it into golden
expectations. The contract depends on chip class:
- CPU/MCU: instruction set, register/flag behavior, addressing modes, bus/timing, reset/IRQ.
- ALU/datapath: operation truth tables, widths, carry/overflow.
- decoder/PLA/control: input→output mapping, sequencing.
- memory/ROM: address map, contents (from datasheet/dump if any), timing.
- FSM/controller: states, transitions, outputs.
- sound/video: register map, signal chain, output semantics (one specialization).
Decide the bar explicitly (register read-back / output-vector / cycle match) and flag anything
the spec can't determine as "needs real-chip". This spec is your scoring rubric and is
independent of any existing implementation.

### Phase 1 — Floorplan the die
- `python scripts/make_overview.py <image> work/ov` → overview + grid scout tiles.
- Read the images yourself and classify blocks by **structural signature**:
  ROM-array (dense regular grid + decoder strip), PLA (two programmable planes), register/latch
  array (rows of identical multi-transistor cells), datapath (bit-sliced columns + horizontal
  buses), counter/shift chain (short 1-D chain), random/standard-cell logic, pad ring.
  Map to the datasheet block diagram / known floorplan.
- Parallel subagents can classify many tiles fast — **give them NEUTRAL file names and prompts**
  (a path like `cpu/`, `alu/`, `timer/` biases them into naming the block; that pollutes the
  observation). Cross-check the strongest claims by reading them yourself.

### Phase 2 — Reconstruct sub-blocks one at a time (observe → interpret → write → verify)
1. **Observe (die):** tile at full res, read structure directly — width (count rows/stages/bits),
   cell type, rails, I/O direction. Record `observed` + confidence in `sqlite3`.
   Precision order: **Claude direct read > parallel subagents > naive CV.** CV (color
   segmentation; "poly bar flanked by diffusion both sides = transistor") is candidate-generation
   only — naive thresholding on raw metal is mostly false positives.
2. **Interpret (docs+domain):** map structure→function from the datasheet + domain knowledge
   (NMOS dynamic logic needs 2-phase φ1/φ2; depletion device = pull-up load; how counters/
   LFSRs/ALUs/decoders/microcode/PG/EG work). Record `inferred`/`datasheet`.
3. **Write behavioral Verilog.** Tag every fact `[OBS]` (die) / `[DS]` (datasheet/math) /
   `[APPROX]` (functional placeholder). Generate any math-defined data (e.g. sine/exp tables)
   from formulas — never copy contents from an existing core.
4. **Verify with iverilog** against Phase-0 expectations:
   `iverilog -g2012 -o /tmp/t.vvp dut.v tb.v && vvp /tmp/t.vvp`. Fix-loop until documented
   properties pass. Verification idiom by class: CPU → run known instruction sequences, check
   registers/flags/bus; ALU → operation truth tables; decoder/PLA → input→output table; ROM →
   read-back vs known contents; FSM → state-transition sequences; sound → FFT/WAV.

### Phase 3 — Integrate
- Wire blocks per the floorplan/top-level; resolve clocking (2-phase → clock enables), reset,
  bus arbitration. For repeated units, instantiate N or build a **time-multiplexed** datapath
  (one compute path + per-slot state arrays) matching the die.
- Full-system sim; drive Phase-0 vectors; compare. **Integration exposes bugs unit tests miss**
  (widths that only overflow under full-range signals, accumulators that only saturate when
  combined, clock-domain races). Expect a fix-loop here.

### Phase 4 — Independent verification
- Score against ground truth that is NOT an existing reimplementation:
  - golden vectors from the datasheet/spec (`scripts/compare_vectors.py`: diff DUT output vs
    expected, report match %, list mismatches).
  - domain checks: CPU instruction-result tables; ALU arithmetic; decoder maps; for audio, FFT
    peaks at frequencies PREDICTED BY YOUR OWN formula + a WAV (`scripts/fft_verify.py`).
  - real-chip I/O capture if available — the only route to bit/cycle-exact.
- Report % matched, discrepancies, and an honest provenance tally (observed vs inferred vs
  datasheet vs copied) — state what the die actually contributed.

## Disciplines (what makes results trustworthy)
1. **No circular validation** — same external model must not fill gaps AND grade you.
2. **Neutral agent inputs** — bias leaks via file/dir names & prompts; keep neutral during
   observation; bring in the datasheet only at interpret time.
3. **provenance separation** — `observed | observed-direct | inferred | datasheet`, so you can
   later measure "how much came from the die alone."
4. **Tag [APPROX]** — any guessed unit/scaling/curve/timing; these are exactly what reads/sounds
   "close but off" and what a real-chip loop must calibrate.
5. **Generate, don't copy** — math-defined data from formulas; original RTL.

## Known limits (set expectations)
- Single metal-on optical image: net connectivity, enh/dep type, ROM/PLA bits are generally
  unreadable. True transistor-level extraction needs DELAYERED + implant-stained, aligned
  per-layer images (visual6502-style); only then can you score vs a real transistor netlist.
- This pipeline reliably yields **functional/behavioral compatibility** (right structure, right
  documented behavior). **Bit/cycle-exact requires calibrating the [APPROX] numbers against
  real-chip measurements** — datasheet+die alone can't pin them.
- Analog blocks (DACs, PLLs, amps, references) need analog modeling, not pure digital HDL.

## Quick commands
```
python scripts/make_overview.py die.jpg work/ov            # Phase1: overview + scout tiles
iverilog -g2012 -o /tmp/t.vvp block.v tb_block.v && vvp /tmp/t.vvp   # Phase2/3: verify
python scripts/compare_vectors.py dut_out.txt golden.txt   # Phase4: golden-vector diff (any chip)
# sound-chip specialization:
python scripts/gen_opl_tables.py work/                      #   math-defined sine/exp tables
python scripts/fft_verify.py samples.txt 49716 --expect-bins ...   # spectral check + WAV
```
Worked examples (if present): `work/ym2151/` (timer block), `work/vrc7/` (FM core);
methodology notes: `METHODOLOGY.md`, `FUNCTIONAL_HDL_GUIDE.md`.
