#!/bin/bash
# What a session may leave open on the Mac is closed before the next one: the app of the tasks, and the
# bench's documents in Numbers (no other document is touched, and Numbers is left running).
pkill -x Splitter
if pgrep -xq Numbers; then
    osascript -e 'with timeout of 20 seconds
tell application "Numbers"
    repeat with doc in (every document)
        try
            if (POSIX path of (file of doc as alias)) contains "hata-bench" then close doc saving no
        on error
            if name of doc starts with "orders" then close doc saving no
        end try
    end repeat
end tell
end timeout' >/dev/null 2>&1
fi
exit 0
