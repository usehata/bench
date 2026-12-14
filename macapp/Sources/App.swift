import SwiftUI

/// The app opens its one window itself when it starts, in front or not
final class AppDelegate: NSObject, NSApplicationDelegate {
    let store = Store()
    var window: NSWindow?

    func applicationDidFinishLaunching(_ notification: Notification) {
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 360, height: 440), styleMask: [.titled, .closable, .miniaturizable], backing: .buffered, defer: false)
        window.title = "Splitter"
        window.contentView = NSHostingView(rootView: ContentView().environmentObject(store))
        window.isReleasedWhenClosed = false
        window.center()
        window.orderFrontRegardless()
        self.window = window
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
}

@main
enum Main {
    static func main() {
        let app = NSApplication.shared
        let delegate = AppDelegate()
        app.delegate = delegate
        app.setActivationPolicy(.regular)
        app.run()
    }
}

struct ContentView: View {
    @EnvironmentObject var store: Store

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            TextField("Bill amount", text: $store.amountText)
                .textFieldStyle(.roundedBorder)
            Picker("Tip", selection: $store.tipPercent) {
                ForEach(Store.tips, id: \.self) { tip in
                    Text("\(tip)%").tag(tip)
                }
            }
            .pickerStyle(.segmented)
            Stepper("People: \(store.people)", value: $store.people, in: 1...20)
            HStack {
                Text("Each pays")
                Spacer()
                Text(store.perPersonText).font(.title2).monospacedDigit()
            }
            HStack {
                Button("Save") { store.save() }
                    .disabled(!store.canSave)
                    .keyboardShortcut(.defaultAction)
                Button("Reset") { store.reset() }
            }
            Divider()
            Text("History").font(.headline)
            List(Array(store.history.enumerated()), id: \.offset) { entry in
                Text(entry.element).monospacedDigit()
            }
        }
        .padding()
        .frame(width: 360, height: 440)
    }
}
