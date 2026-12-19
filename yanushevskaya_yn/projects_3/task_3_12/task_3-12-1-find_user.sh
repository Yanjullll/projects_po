#!/bin/bash

# Ище строку текущего пользователя в /etc/passwd
grep "$USER" /etc/passwd
