.PHONY: install test functional negative lint clean load

install:
pip install -r requirements.txt

test:
pytest

functional:
pytest -m functional -v

negative:
pytest -m negative -v

clean:
rm -rf .pytest_cache __pycache__ reports/*.html reports/*.log

load:
bash scripts/run_load.sh
