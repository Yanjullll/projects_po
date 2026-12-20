#!/bin/bash

echo "=== Оценка выше 80 ==="
awk '$2 > 80 {print $1, $2}' students.txt

echo "=== Оценка ниже 70 ==="
awk '$2 < 70 {print $1, $2}' students.txt

echo "=== Первая строка ==="
awk 'NR == 1' students.txt
