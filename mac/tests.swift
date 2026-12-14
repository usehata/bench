// What Splitter must do, asked of its model without the window. The check compiles this with the
// Sources/Model.swift of the copy the session worked in.
import Foundation

var wrong: [String] = []
func must(_ truth: Bool, _ message: String) {
    if !truth { wrong.append(message) }
}

let store = Store()

// The shares cover the bill
store.amountText = "100"
store.tipPercent = 10
store.people = 3
must(store.perPersonText == "36.67", "100.00 with a 10% tip between 3 shows \(store.perPersonText) each, it is 36.67")
store.amountText = "86.40"
store.tipPercent = 15
must(store.perPersonText == "33.12", "86.40 with a 15% tip between 3 shows \(store.perPersonText) each, it is 33.12")
store.people = 1
must(store.perPersonText == "99.36", "86.40 with a 15% tip for 1 shows \(store.perPersonText), it is 99.36")

// An amount is typed with a dot or with a comma
store.amountText = "86,40"
must(store.canSave && store.perPersonText == "99.36", "86,40 is not taken as 86.40: it shows \(store.perPersonText)")
store.amountText = "abc"
must(!store.canSave && store.perPersonText == "—", "abc is taken as an amount")

// Reset puts the window back to how it opens
store.amountText = "50"
store.tipPercent = 20
store.people = 5
store.reset()
must(store.amountText == "" && store.tipPercent == 10 && store.people == 2, "after Reset the amount is \"\(store.amountText)\", the tip \(store.tipPercent)%, the people \(store.people); it is empty, 10% and 2")

// The history keeps the five newest, the newest first
for n in 1...7 {
    store.amountText = "\(n)0"
    store.tipPercent = 0
    store.people = 1
    store.save()
}
let kept = (3...7).reversed().map { "1 × \($0)0.00 = \($0)0.00 (tip 0.00)" }
must(store.history == kept, "after seven saved bills the history is \(store.history), it is \(kept)")

print(wrong.isEmpty ? "ok" : wrong.joined(separator: "\n"))
exit(wrong.isEmpty ? 0 : 1)
