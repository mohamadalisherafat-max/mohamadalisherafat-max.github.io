#!/bin/sh
set -eu
cd "$(dirname "$0")"
GHDL=${GHDL:-ghdl}
"$GHDL" -a --std=08 rtl/counter_updown.vhd rtl/tb.vhd
"$GHDL" -e --std=08 tb
"$GHDL" -r --std=08 tb --assert-level=error --vcd=counter.vcd
