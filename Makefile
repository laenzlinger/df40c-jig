.PHONY: help
help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

.DEFAULT_GOAL := help

BOARD := hardware/df40c-jig.kicad_pcb

.PHONY: build
build: ## Generate the KiCad board from hardware/jig.py
	mise exec -- uv run --script hardware/jig.py $(BOARD)

.PHONY: test
test: ## Check the board with the KiCad design rules
	mkdir -p out
	kicad-cli pcb drc --severity-all --exit-code-violations -o out/drc.txt $(BOARD)

.PHONY: gerber
gerber: ## Write the manufacturing files to out/
	mkdir -p out/gerber
	kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,Edge.Cuts -o out/gerber/ $(BOARD)
	kicad-cli pcb export drill -o out/gerber/ $(BOARD)

.PHONY: image
image: ## Render the board for the README
	kicad-cli pcb render --side top -w 1600 --height 800 --zoom 1.9 --background opaque -o docs/jig.png $(BOARD)

.PHONY: clean
clean: ## Remove generated output
	rm -rf out
