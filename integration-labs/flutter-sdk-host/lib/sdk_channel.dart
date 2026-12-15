import 'package:flutter/services.dart';

/// Dart side of the training MethodChannel.
///
/// This adapter does not reimplement [isExpired]. It only forwards validated
/// integer arguments to the native Android SDK bridge.
class SdkChannel {
  SdkChannel({MethodChannel? channel})
      : _channel = channel ??
            const MethodChannel('com.mobilesdkqualitylab.flutter_sdk_host/sdk');

  final MethodChannel _channel;

  static const String invalidArgumentCode = 'invalid_argument';
  static const String notImplementedCode = 'not_implemented';

  Future<bool> isExpired({
    required int currentTime,
    required int expiryTime,
  }) async {
    try {
      final Object? raw = await _channel.invokeMethod<Object?>(
        'isExpired',
        <String, Object?>{
          'currentTime': currentTime,
          'expiryTime': expiryTime,
        },
      );
      if (raw is bool) {
        return raw;
      }
      throw PlatformException(
        code: invalidArgumentCode,
        message: 'native isExpired returned a non-boolean value',
      );
    } on MissingPluginException {
      throw PlatformException(
        code: notImplementedCode,
        message: 'isExpired is not available on this platform',
      );
    }
  }

  Future<Object?> invokeRaw(String method, [Map<String, Object?>? arguments]) {
    return _channel.invokeMethod<Object?>(method, arguments);
  }
}
