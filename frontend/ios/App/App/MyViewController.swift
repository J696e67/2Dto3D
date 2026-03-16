import UIKit
import Capacitor

class MyViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() {
        if #available(iOS 14.0, *) {
            bridge?.registerPluginInstance(SVGPickerPlugin())
        }
    }
}
