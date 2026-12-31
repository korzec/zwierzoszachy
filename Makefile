.PHONY: pdf models shogi9 shogi9-models shogi9-box
pdf:
	bash tools/build-pdfs.sh
models:
	bash tools/build-models.sh

shogi9:
	python3 src/shogi9.py
shogi9-models:
	python3 src/shogi9.py --models

shogi9-box:
	python3 src/paper_box9.py print/Lap-Lwa-9x9/pudelko-3xA4.pdf --preview docs/previews/9x9-pudelko-papierowe.png
	python3 models/Pudelko-9x9/build.py
	python3 models/Pudelko-9x9/preview.py
	python3 src/paper_box9_compact.py print/Lap-Lwa-9x9/pudelko-2xA4.pdf --preview docs/previews/9x9-pudelko-2xA4.png
