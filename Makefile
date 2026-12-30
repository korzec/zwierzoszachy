.PHONY: pdf models shogi9 shogi9-models
pdf:
	bash tools/build-pdfs.sh
models:
	bash tools/build-models.sh

shogi9:
	python3 src/shogi9.py
shogi9-models:
	python3 src/shogi9.py --models
