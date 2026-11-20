.PHONY: scrape build sync

scrape:
	uv run python scrape.py

build:
	uv run python build.py

sync:
	uv run python sync.py

build-sync:
	@$(MAKE) build
	@$(MAKE) sync
