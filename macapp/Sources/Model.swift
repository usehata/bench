import Combine
import Foundation

/// One bill split between people. Money is counted in cents: no share is ever a fraction of one.
struct Bill: Equatable {
    var amountCents: Int
    var tipPercent: Int
    var people: Int

    /// The tip, rounded to the nearest cent
    var tipCents: Int { (amountCents * tipPercent + 50) / 100 }
    var totalCents: Int { amountCents + tipCents }
    /// What each person pays: rounded up to a cent, so that the shares always cover the bill
    var perPersonCents: Int { (totalCents + people - 1) / people }

    /// The bill as one line of the history
    var line: String { "\(people) × \(money(perPersonCents)) = \(money(totalCents)) (tip \(money(tipCents)))" }
}

func money(_ cents: Int) -> String {
    String(format: "%d.%02d", cents / 100, cents % 100)
}

/// What the window shows and what its buttons do
final class Store: ObservableObject {
    static let tips = [0, 10, 15, 20]
    /// How many saved bills the history keeps: the newest ones
    static let kept = 5

    @Published var amountText = ""
    @Published var tipPercent = 10
    @Published var people = 2
    @Published var history: [String] = []

    /// The amount typed, in cents; nil while it is not a number above zero. People type the decimal
    /// separator of their own country: a comma is taken as a dot.
    var amountCents: Int? {
        let text = amountText.trimmingCharacters(in: .whitespaces).replacingOccurrences(of: ",", with: ".")
        guard let value = Double(text), value > 0, value < 1_000_000 else { return nil }
        return Int((value * 100).rounded())
    }

    var bill: Bill? {
        guard let amountCents, people >= 1 else { return nil }
        return Bill(amountCents: amountCents, tipPercent: tipPercent, people: people)
    }

    var canSave: Bool { bill != nil }

    var perPersonText: String { bill.map { money($0.perPersonCents) } ?? "—" }

    /// Puts the bill at the top of the history and lets the oldest go when there are too many
    func save() {
        guard let bill else { return }
        history.insert(bill.line, at: 0)
        if history.count > Store.kept {
            history.removeLast(history.count - Store.kept)
        }
    }

    /// Back to what the window shows when it opens; the history stays
    func reset() {
        amountText = ""
        tipPercent = 10
        people = 2
    }
}
