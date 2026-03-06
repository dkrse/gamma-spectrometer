#!/bin/bash
# Spúšťací skript pre RadiaCode Gamma Spektrometer Analyzer

echo "=================================================="
echo "RadiaCode Gamma Spektrometer Analyzer"
echo "=================================================="

# Skontroluj či existuje virtuálne prostredie
if [ ! -d "venv" ]; then
    echo "Virtuálne prostredie neexistuje. Vytváram..."
    python3 -m venv venv

    echo "Inštalujem závislosti..."
    ./venv/bin/pip install -r requirements.txt

    echo "Inštalácia dokončená!"
fi

# Spusti aplikáciu
echo "Spúšťam aplikáciu..."
./venv/bin/python main.py
