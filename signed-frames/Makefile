.PHONY: check paper
check: build/reproduce
	cd build && ./reproduce > reproduced.csv
	diff --strip-trailing-cr data/counts.csv build/reproduced.csv
	diff --strip-trailing-cr data/results.csv build/graphs.csv
	python3 src/verify.py

build/reproduce: src/reproduce.cpp src/canonical.c src/calibration.c | build
	gcc -O3 -std=c99 -c src/canonical.c -o build/canonical.o
	gcc -O3 -std=c99 -c src/calibration.c -o build/calibration.o
	g++ -O3 -std=c++14 src/reproduce.cpp build/canonical.o build/calibration.o -o $@

paper: | build
	cd paper && pdflatex -halt-on-error -output-directory=../build paper.tex
	cd paper && pdflatex -halt-on-error -output-directory=../build paper.tex

build:
	mkdir -p build
