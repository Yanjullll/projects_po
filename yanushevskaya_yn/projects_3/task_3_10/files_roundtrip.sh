#!/bin/bash

# for: создать test1.txt ... test10.txt
for i in {1..10}; do
    touch "test${i}.txt"
    echo "Создан: test${i}.txt"
done

# while: i от 10 до 1
i=10
while [ "$i" -ge 1 ]; do
    rm "test${i}.txt"
    echo "Удалён: test${i}.txt"
    i=$((i - 1))
done

echo "Г67ово!"
