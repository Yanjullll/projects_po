#!/bin/bash

read -p "Введите массу тела (кг): " WEIGHT
read -p "Введите рост (м): " HEIGHT_M

# ПЕреводим в целые: "1.75" → "175" (только если введено 2 знака после точки)
HEIGHT_CM=${HEIGHT_M/./}

BMI=$((WEIGHT * 10000 / (HEIGHT_CM * HEIGHT_CM)))

echo "Ваш индекс массы тела: $BMI"
