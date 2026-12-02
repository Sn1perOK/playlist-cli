#!/usr/bin/env bash
python main.py --help
python main.py -i data/input.json -o data/output.json --mode process --genre Поп --max-seconds 200 -v
python main.py -i data/input.json --mode analyze --bpm-range 95 135
python main.py -i data/input.json --mode stats
