#!/bin/sh
# compile the renderer (once per machine), then: python3 prep_assets.py && python3 cut_person.py && python3 masks.py
cd "$(dirname "$0")" && gcc -O3 -march=native -ffast-math -fopenmp -fPIC -shared r3.c -o r3.so -lm && echo "r3.so ready"
