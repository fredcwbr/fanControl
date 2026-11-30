.PHONY: all 4pin sziklai rev1.2 clean

all: 4pin sziklai rev1.2

rev1.2:
	$(MAKE) -C rev1.2_isa

4pin:
	python3 build_4pin_schematic.py
	lepton-netlist -g PCB -o fancontrol_4pin.net fancontrol_4pin.sch
	lepton-cli export -o fancontrol_4pin.png fancontrol_4pin.sch
	cp -f fancontrol_4pin.png ../docs/fancontrol_4pin_schematic.png

sziklai:
	lepton-netlist -g PCB -o fancontrol_sziklai.net fancontrol_sziklai.sch
	lepton-cli export -o sziklaiN.png sziklaiN.sch
	lepton-cli export -o fancontrol_sziklai.png fancontrol_sziklai.sch
	cp -f fancontrol_sziklai.png ../docs/fancontrol_sziklai_schematic.png
	cp -f sziklaiN.png ../docs/sziklaiN_subcircuit.png

clean:
	rm -f *.bak *.net *.png
