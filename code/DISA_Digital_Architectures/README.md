# Digital Integrated System Architectures
**Sapienza University of Rome · Group 13**  
Nikita Bhati, Bahadir Alp Cinar, Christian Compagno, Mario Salurso and Mohammad Ali Sherafat

## From CMOS gates to FPGA timing

We studied how transistor sizing affects logic levels and switching delay, then verified an 8-bit up/down counter and examined timing after routing on a Xilinx Artix-7 FPGA. The lab combined NGspice, VHDL, ModelSim and Vivado 2023.1.

### Transistor-level experiments

The 11 netlists in `spice/` cover static CMOS and pseudo-NMOS inverters, voltage transfer curves, noise margins, NAND and NOR delay, pass-transistor logic, level restoration and transmission gates. Our lab report recorded NAND delays of 4 and 5 ps and NOR delays of 6.30 and 6.48 ps under the selected 16 nm simulation conditions. The ranges avoid assigning the wrong transition direction because the original measurement names followed the input edge.

To rerun these experiments, supply the original model cards described in `spice/libraries/README.md`. Run NGspice from the spice directory. The portfolio version uses local include paths and names the NAND and NOR delays by the **output** edge. The original measurements have not been independently repeated.

### Counter verification

The rising clock edge advances the counter when incr is high. A high dir selects increment and a low dir selects decrement. Reset is asynchronous and active high.

The original lab used ModelSim and Vivado. This edition reconstructs the RTL from the report appendix using IEEE numeric_std and adds a self-checking VHDL-2008 testbench. Both the appendix code and the revised design passed the same GHDL simulation. Tests exercise every count in both directions, disabled counting, wraparound at 0 and 255, reset priority and reset between clock edges.

Run from the project directory with GHDL installed.

```sh
sh run.sh
```

Open the resulting counter.vcd in a waveform viewer to inspect clk, reset, incr, dir and output.

### FPGA implementation

The original Artix-7 XC7A15T-3 CPG236 project used eight LUTs, eight registers, no block RAM and no DSP blocks according to synthesis. The timing reports distinguish estimated delays from the routed design.

| Stage | Clock constraint | Worst setup slack | Worst hold slack |
|---|---:|---:|---:|
| Synthesis | 100 MHz | +2.695 ns | −0.851 ns |
| Routed | 104.058 MHz | 0.000 ns | +0.247 ns |

The routed design met the reported checks at a 9.610 ns period with no remaining setup margin. Both archived routed summaries specify this period despite different filenames. This is a timing result for the original design. The revised RTL has only been simulated. The lab produced a bitstream but did not test a physical board.

The supplied XDC uses the original 100 MHz target. Verify pins, bank voltages and reset constraints before reuse. The file excludes reset paths from timing analysis. A hardware implementation should address reset release and verify recovery and removal timing.
