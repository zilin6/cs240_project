#!/bin/bash

echo "Cleaning json files..."
find . -type f -name "phase_*_grouped.json" -exec rm -v {} \;
find . -type f -name "state_phase_*.json" -exec rm -v {} \;
find . -type f -name "tmp_*_*.json" -exec rm -v {} \;
echo "Clean up completed."
