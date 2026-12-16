.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara289 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara289 demo

grafico:
	./bin/ara289 grafico assets/grafico.svg

serve:
	./bin/ara289 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara289 grafico /tmp/ara289-grafico-check.svg
	diff assets/grafico.svg /tmp/ara289-grafico-check.svg
	./bin/ara289 demo > /dev/null
	./bin/ara289 conferir exemplo/perfis.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
