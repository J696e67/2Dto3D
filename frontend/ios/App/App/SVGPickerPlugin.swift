import UIKit
import UniformTypeIdentifiers
import Capacitor

@available(iOS 14.0, *)
@objc(SVGPickerPlugin)
public class SVGPickerPlugin: CAPInstancePlugin, UIDocumentPickerDelegate {
    private var currentCall: CAPPluginCall?

    @objc func pick(_ call: CAPPluginCall) {
        currentCall = call
        DispatchQueue.main.async { [weak self] in
            guard let vc = self?.bridge?.viewController else {
                call.reject("No view controller")
                return
            }
            let svgType = UTType(filenameExtension: "svg") ?? UTType.svg
            let picker = UIDocumentPickerViewController(forOpeningContentTypes: [svgType])
            picker.delegate = self
            picker.allowsMultipleSelection = false
            vc.present(picker, animated: true)
        }
    }

    public func documentPicker(_ controller: UIDocumentPickerViewController, didPickDocumentsAt urls: [URL]) {
        guard let url = urls.first else {
            currentCall?.reject("No file selected")
            currentCall = nil
            return
        }

        let accessing = url.startAccessingSecurityScopedResource()
        defer { if accessing { url.stopAccessingSecurityScopedResource() } }

        do {
            let attr = try FileManager.default.attributesOfItem(atPath: url.path)
            let size = attr[.size] as? Int ?? 0
            let data = try String(contentsOf: url, encoding: .utf8)
            currentCall?.resolve([
                "content": data,
                "name": url.lastPathComponent,
                "size": size
            ])
        } catch {
            currentCall?.reject("Failed to read file: \(error.localizedDescription)")
        }
        currentCall = nil
    }

    public func documentPickerWasCancelled(_ controller: UIDocumentPickerViewController) {
        currentCall?.reject("Cancelled")
        currentCall = nil
    }
}
