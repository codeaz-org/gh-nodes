.PHONY: test run clean clean-cache
test:            ## dry-run: validates wiring, no network/credentials needed
	NODE_DRY_RUN=1 bash entrypoint.sh
run:             ## real local run. Flags: CLEAN=1 wipes external cache, CLEAN_OUT=1 wipes node-out
	@if [ "$(CLEAN)" = "1" ]; then $(MAKE) clean-cache; fi
	@if [ "$(CLEAN_OUT)" = "1" ]; then $(MAKE) clean; fi
	bash entrypoint.sh
clean:           ## remove node-out
	rm -rf node-out
clean-cache:     ## no external cache
	@echo "node-civitai: no external cache (models live in node-out/)"
