PYTHON ?= python3

all:
	chmod +x lzw_tool

test:
	$(PYTHON) -m unittest discover -s tests -p "teste_*.py" -t .

clean:
	$(PYTHON) -c "import pathlib, shutil; caches = [p for p in pathlib.Path('.').rglob('__pycache__') if '.venv' not in p.parts]; [shutil.rmtree(p) for p in caches]; shutil.rmtree('saida', ignore_errors=True)"
