# src

`advcsfb.py` is the scorer and analysis written for this study. It loads the released Adv-CSFB files, rebuilds the gold options, builds the swapped option order, pairs the order A and order B rows, and computes the cluster bootstrap, the decision rule and the false-belief gap.

The file is sealed in results/freeze.json; check it with `PYTHONPATH=../../toolkit python3 -m prt check-seal .` from the package folder. Its tests are in tests/.
