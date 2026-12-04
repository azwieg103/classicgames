.PHONY: test screenshots brand run rpm

export SDL_VIDEODRIVER ?= dummy
export SDL_AUDIODRIVER ?= dummy
export PYTHONPATH := src

test:
	python3 -m unittest discover -s tests -v

screenshots:
	python3 scripts/screenshots.py

brand:
	python3 scripts/render_brand.py

run:
	python3 -m classicgames

rpm:
	bash scripts/build-rpm.sh
