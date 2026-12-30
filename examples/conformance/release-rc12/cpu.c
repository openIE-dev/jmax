// Read-only IOReport on macOS 27, AppleT6032CLPC. The CPU report includes
// both dies. Counter identity and units: macmon 0.13.0, src/clpc.rs.
// Restrict the mapping to the tested driver and OS family.
#include <IOKit/IOKitLib.h>
#include <CoreFoundation/CoreFoundation.h>
#include <sys/sysctl.h>
#include <string.h>

static CFMutableDictionaryRef dict(void) {
    return CFDictionaryCreateMutable(NULL, 0, &kCFTypeDictionaryKeyCallBacks,
                                     &kCFTypeDictionaryValueCallBacks);
}

CFDictionaryRef jmax_cpu_channels(CFDictionaryRef all) {
    char version[64] = {0}; size_t length = sizeof version;
    uint64_t driver = 0;
    if (!all || sysctlbyname("kern.osproductversion", version, &length, NULL, 0) || strncmp(version, "27.", 3)) return NULL;
    io_service_t svc = IOServiceGetMatchingService(kIOMainPortDefault, IOServiceMatching("AppleCLPC"));
    if (!svc) return NULL;
    CFTypeRef bundle = IORegistryEntryCreateCFProperty(svc, CFSTR("CFBundleIdentifier"), NULL, 0);
    int ok = bundle && CFEqual(bundle, CFSTR("com.apple.driver.AppleT6032CLPC"))
             && IORegistryEntryGetRegistryEntryID(svc, &driver) == KERN_SUCCESS;
    if (bundle) CFRelease(bundle);
    IOObjectRelease(svc);
    if (!ok) return NULL;

    CFArrayRef old = CFDictionaryGetValue(all, CFSTR("IOReportChannels"));
    if (!old || CFGetTypeID(old) != CFArrayGetTypeID()) return NULL;
    CFMutableDictionaryRef copy = CFDictionaryCreateMutableCopy(NULL, 0, all);
    // Do not subscribe to thousands of unrelated channels. In particular,
    // a long delta walk makes short interval timings unreliable.
    CFMutableArrayRef array = CFArrayCreateMutable(NULL, 0, &kCFTypeArrayCallBacks);
    CFMutableDictionaryRef item = dict(), info = dict();
    const int64_t fields[] = { (int64_t)driver, INT64_C(0x10f4a21308),
                              INT64_C(0x100020001), INT64_C(0x0300007600000000) };
    CFNumberRef numbers[4] = {NULL};
    CFArrayRef spec = NULL;
    ok = 0;
    if (!copy || !array || !item || !info) goto done;
    for (CFIndex i=0;i<CFArrayGetCount(old);i++) {
        CFDictionaryRef channel = CFArrayGetValueAtIndex(old, i);
        if (CFGetTypeID(channel) != CFDictionaryGetTypeID()) continue;
        CFTypeRef group = CFDictionaryGetValue(channel, CFSTR("IOReportGroupName"));
        if (group && CFEqual(group, CFSTR("Energy Model"))) CFArrayAppendValue(array, channel);
    }
    for (int i=0;i<4;i++) {
        numbers[i] = CFNumberCreate(NULL, kCFNumberSInt64Type, &fields[i]);
        if (!numbers[i]) goto done;
    }
    const void *legend[] = { numbers[1], numbers[2], CFSTR("CPU Energy") };
    spec = CFArrayCreate(NULL, legend, 3, &kCFTypeArrayCallBacks);
    if (!spec) goto done;
    CFDictionarySetValue(item, CFSTR("LegendChannel"), spec);
    CFDictionarySetValue(item, CFSTR("DriverID"), numbers[0]);
    CFDictionarySetValue(item, CFSTR("DriverName"), CFSTR("AppleCLPC"));
    CFDictionarySetValue(item, CFSTR("IOReportGroupName"), CFSTR("CLPC"));
    CFDictionarySetValue(item, CFSTR("IOReportSubGroupName"), CFSTR("Energy Counters"));
    CFDictionarySetValue(info, CFSTR("IOReportChannelUnit"), numbers[3]);
    CFDictionarySetValue(item, CFSTR("IOReportChannelInfo"), info);
    CFArrayAppendValue(array, item);
    CFDictionarySetValue(copy, CFSTR("IOReportChannels"), array);
    ok = 1;
done:
    if (spec) CFRelease(spec);
    for (int i=0;i<4;i++) if (numbers[i]) CFRelease(numbers[i]);
    if (array) CFRelease(array);
    if (item) CFRelease(item);
    if (info) CFRelease(info);
    if (!ok && copy) CFRelease(copy);
    return ok ? copy : NULL;
}
