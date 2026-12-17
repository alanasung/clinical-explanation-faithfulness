#!/bin/sh
# KTAS (Moon et al. 2019), via a public mirror of the Kaggle copy.
set -e
mkdir -p data
curl -sL -o data/ktas.csv https://raw.githubusercontent.com/potlatiy/emergency-triage-ai/main/data/ktas_data.csv
echo "9876383970fa0577c5ba5dca80bea6a93f715e721c543f88bfeca8367e0951ce  data/ktas.csv" | sha256sum -c -
