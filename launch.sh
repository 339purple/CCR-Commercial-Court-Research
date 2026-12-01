#!/bin/sh
cd -- "$(dirname -- "$0")" || exit 1
python3 launch.py
result=$?
if [ "$result" -ne 0 ]; then
    printf '\nPress Enter to close…'
    read -r reply
fi
exit "$result"
