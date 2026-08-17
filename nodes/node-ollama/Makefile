.PHONY: test run clean clean-cache
NODE_MODEL ?= llama3.2:3b
test:            ## dry-run: validates wiring, no network/credentials needed
	NODE_DRY_RUN=1 bash entrypoint.sh
run:             ## real local run. Flags: CLEAN=1 removes pulled ollama model, CLEAN_OUT=1 wipes node-out
	@if [ "$(CLEAN)" = "1" ]; then $(MAKE) clean-cache; fi
	@if [ "$(CLEAN_OUT)" = "1" ]; then $(MAKE) clean; fi
	bash entrypoint.sh
clean:           ## remove node-out
	rm -rf node-out
clean-cache:     ## remove the pulled ollama model (defaults to $(NODE_MODEL))
	-ollama rm $(NODE_MODEL)
