.PHONY: all symbols schematic layout previews clean

all: symbols schematic layout previews

symbols:
	python3 generate_symbols.py

schematic: symbols
	python3 build_rev1.2_schematic.py
	lepton-cli export -o stripboard_rev1.2_isa.png stripboard_rev1.2_isa.sch

layout:
	python3 layout_isa_rev1.2.py

previews: layout

clean:
	rm -f *.png *.net *.bak *.new.pcb
