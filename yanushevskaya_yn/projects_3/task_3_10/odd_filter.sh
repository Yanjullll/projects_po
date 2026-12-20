#!/bin/bash

for i in {1..20}; do
    # Чётное? — пропустить
    if [ $((i % 2)) -eq 0 ]; then
        continue
    fi

    # Встретили 15? — выйти
    if [ "$i" -eq 15 ]; then
        echo "Встретили 15 — стоооооп"
        break
    fi

    echo "Нечётное: $i"
done
