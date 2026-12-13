.PHONY: all build serve clean
all: build

build:
	uv run python build.py

serve: build
	cd dist && python3 -m http.server 8000

clean:
	rm -rf dist build
