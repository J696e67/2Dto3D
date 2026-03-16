#import <Capacitor/Capacitor.h>

CAP_PLUGIN(SVGPickerPlugin, "SVGPickerPlugin",
  CAP_PLUGIN_METHOD(pick, CAPPluginReturnPromise);
)
