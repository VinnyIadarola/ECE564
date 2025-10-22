#!/bin/bash

JSON_DIR="../ebay_data"



set -e
set -x

echo "Removing old dat files"
rm -f *.dat

echo "Starting parser..."
python ./json_parser.py "$JSON_DIR"/*.json

echo "Parser finished."
