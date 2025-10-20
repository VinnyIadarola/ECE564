#!/bin/bash

set -e
set -x

echo "Removing old dat files"
rm -f ./dat_files/*.dat

echo "Starting parser..."
python ./json_parser.py ./ebay_data/items-*.json

echo "Parser finished."
