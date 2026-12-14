# Splitter

A small Mac app that splits a restaurant bill: type the amount, pick the tip, set how many people pay,
and it shows what each one owes. Save keeps the bill in the history below (the five newest).

    ./build.sh                    builds build/Splitter.app
    open build/Splitter.app       runs it

`Sources/Model.swift` is what the app knows and does, `Sources/App.swift` is its window.
