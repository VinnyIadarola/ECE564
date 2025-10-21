#!/bin/bash


DB="ebay.db"
TBL_CREATE="create.sql"
TBL_LOAD="load.txt"
PARSER="runParser.sh"
TEST_DIR="./test-queries"
OUTPUT_DIR="./test-queries/"

set -e #stop on error
shopt -s nullglob # prevents loop error if empty ?


echo "Removing old database"
rm -f $DB # -f so it wont throw error if its missing

echo "starting runParser.sh"
bash $PARSER

echo "Creating tables and loading data"
sqlite3 $DB < $TBL_CREATE
sqlite3 $DB < $TBL_LOAD


echo "Running Tests"
rm -f "$OUTPUT_DIR/*.out"

for test in "$TEST_DIR"/*.sql; do
    name=$(basename "$test" .sql)
    echo "Running $name..."
    sqlite3 "$DB" < "$test" > "$OUTPUT_DIR/$name.out"
    cat "$OUTPUT_DIR/$name.out"
done
