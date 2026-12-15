import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_sdk_host/sdk_channel.dart';

/// Mocked-channel unit tests. These do not load the native Android SDK.
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  const MethodChannel channel =
      MethodChannel('com.mobilesdkqualitylab.flutter_sdk_host/sdk');

  tearDown(() {
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, null);
  });

  test('mocked isExpired forwards integers and returns the channel boolean', () async {
    late MethodCall seen;
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, (MethodCall call) async {
      seen = call;
      return false;
    });

    final SdkChannel sdk = SdkChannel(channel: channel);
    final bool expired = await sdk.isExpired(currentTime: 999, expiryTime: 1000);

    expect(expired, isFalse);
    expect(seen.method, 'isExpired');
    expect(seen.arguments, <String, Object?>{
      'currentTime': 999,
      'expiryTime': 1000,
    });
  });

  test('non-boolean native payload becomes invalid_argument', () async {
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, (MethodCall call) async {
      return 'yes';
    });

    final SdkChannel sdk = SdkChannel(channel: channel);
    expect(
      () => sdk.isExpired(currentTime: 1, expiryTime: 2),
      throwsA(
        isA<PlatformException>().having(
          (PlatformException error) => error.code,
          'code',
          SdkChannel.invalidArgumentCode,
        ),
      ),
    );
  });
}
