#!/bin/bash

# Замена пути в settings.php с альтернативным разделителем #
sed -i 's#/var/lib/mysql/data#/mnt/ssd/mysql#g' settings.php
