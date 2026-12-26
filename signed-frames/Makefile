.PHONY: check
check: reproduce
	./reproduce > reproduced.csv
	diff --strip-trailing-cr counts.csv reproduced.csv

reproduce: reproduce.cpp canonical.c calibration.c
	gcc -O3 -std=c99 -c canonical.c calibration.c
	g++ -O3 -std=c++14 reproduce.cpp canonical.o calibration.o -o reproduce
