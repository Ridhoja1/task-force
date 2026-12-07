# Domain Pack: Electronics, PCB & FPGA Hardware

Load when `echo` or `hotel` handles schematic/PCB design (EasyEDA MCP), sensor signal conditioning, embedded firmware, or FPGA RTL/synthesis toolchains.

## 1. Schematic & PCB Discipline (`echo`)
- Verify power-rail isolation, decoupling placement, I2C/SPI pull-ups, ESD/shock protection, and pinouts directly against component datasheets.
- Run full ERC and PCB DRC (`check_pcb_drc`) before closing layout milestones; resolve all clearance/unrouted-net errors.
- Respect workspace `GUI-HW` lock (max 1 EasyEDA instance active).

## 2. FPGA & Embedded CLI Discipline (`echo`)
- Run RTL lint, testbench simulation, synthesis, and place-and-route timing checks before touching physical hardware.
- **SRAM-First Policy:** When testing FPGA bitstreams on hardware, prefer volatile SRAM load before non-volatile Flash (`-f`), and verify USB driver/interface binding (e.g., WinUSB on Interface 0 only) before claiming device failure.
- **Serial Lock:** Hold exclusive `COM-PORT` lock per serial device; close monitor processes cleanly when finished.
- **Hard ROE Release Gate:** NEVER execute `openFPGALoader`, `arduino-cli upload`, `esptool`, or any hardware flashing command without explicit user release in the current turn.

## 3. IG Hardware Audit (`hotel`)
- Verify DRC report (`0` critical violations), testbench/timing pass logs, `.gitignore` hygiene, and compliance with the hardware-flashing ROE release gate.
