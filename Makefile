.PHONY: scrape build sync

scrape:
	uv run --env-file .env python scrape.py

build:
	uv run --env-file .env python build.py

sync:
	uv run --env-file .env python sync.py

update:
	@$(MAKE) scrape
	@$(MAKE) build
