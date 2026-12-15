import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:flutter_sdk_host/sdk_channel.dart';

/// Real native MethodChannel checks on the authorized Android emulator.
///
/// These tests call the published Kotlin SDK through SdkBridge.
/// They do not reimplement the expiry algorithm in Dart.
void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  final SdkChannel sdk = SdkChannel();

  testWidgets('FLT-001 before expiration returns false', (WidgetTester tester) async {
    final bool expired = await sdk.isExpired(currentTime: 999, expiryTime: 1000);
    expect(expired, isFalse);
  });

  testWidgets('FLT-002 exact expiration returns true', (WidgetTester tester) async {
    final bool expired = await sdk.isExpired(currentTime: 1000, expiryTime: 1000);
    expect(expired, isTrue);
  });

  testWidgets('FLT-003 after expiration returns true', (WidgetTester tester) async {
    final bool expired = await sdk.isExpired(currentTime: 1001, expiryTime: 1000);
    expect(expired, isTrue);
  });

  testWidgets('FLT-004 invalid argument returns documented error', (WidgetTester tester) async {
    try {
      await sdk.invokeRaw('isExpired', <String, Object?>{
        'currentTime': 1000.5,
        'expiryTime': 1000,
      });
      fail('expected PlatformException');
    } on PlatformException catch (error) {
      expect(error.code, SdkChannel.invalidArgumentCode);
      expect(error.message, contains('currentTime'));
    }
  });

  testWidgets('FLT-005 unknown method returns not implemented', (WidgetTester tester) async {
    try {
      await sdk.invokeRaw('availableStories');
      fail('expected MissingPluginException or PlatformException');
    } on MissingPluginException {
      // Standard codec path for an unanswered method on some bindings.
    } on PlatformException catch (error) {
      // Flutter may surface notImplemented as a PlatformException.
      expect(
        error.code == 'not_implemented' ||
            (error.message ?? '').toLowerCase().contains('not implemented'),
        isTrue,
        reason: 'unexpected code=${error.code} message=${error.message}',
      );
    }
  });

  testWidgets('FLT-006 repeated valid calls stay independent', (WidgetTester tester) async {
    expect(await sdk.isExpired(currentTime: 1, expiryTime: 2), isFalse);
    expect(await sdk.isExpired(currentTime: 2, expiryTime: 2), isTrue);
    expect(await sdk.isExpired(currentTime: 3, expiryTime: 2), isTrue);
    expect(await sdk.isExpired(currentTime: 1, expiryTime: 2), isFalse);
  });

  testWidgets('large signed integer boundary still rounds through the bridge', (WidgetTester tester) async {
    const int max = 9223372036854775807; // Dart and Kotlin Long max
    expect(await sdk.isExpired(currentTime: max, expiryTime: max), isTrue);
    expect(await sdk.isExpired(currentTime: max - 1, expiryTime: max), isFalse);
  });
}
