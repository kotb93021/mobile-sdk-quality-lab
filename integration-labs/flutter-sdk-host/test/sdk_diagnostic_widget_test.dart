import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_sdk_host/main.dart';
import 'package:flutter_sdk_host/sdk_channel.dart';

/// Mocked-channel widget tests. No native Android SDK is loaded here.
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  const MethodChannel channel =
      MethodChannel('com.mobilesdkqualitylab.flutter_sdk_host/sdk');

  tearDown(() {
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, null);
  });

  testWidgets('diagnostic page shows mocked isExpired result', (WidgetTester tester) async {
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, (MethodCall call) async {
      final Map<dynamic, dynamic> args = call.arguments as Map<dynamic, dynamic>;
      final int current = args['currentTime'] as int;
      final int expiry = args['expiryTime'] as int;
      return current >= expiry;
    });

    await tester.pumpWidget(
      MaterialApp(
        home: SdkDiagnosticPage(channel: SdkChannel(channel: channel)),
      ),
    );

    await tester.enterText(find.byKey(const Key('current_time_field')), '1001');
    await tester.enterText(find.byKey(const Key('expiry_time_field')), '1000');
    await tester.tap(find.byKey(const Key('run_sdk_check')));
    await tester.pumpAndSettle();

    expect(find.text('Result: isExpired=true'), findsOneWidget);
  });

  testWidgets('diagnostic page shows platform error message', (WidgetTester tester) async {
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(channel, (MethodCall call) async {
      throw PlatformException(
        code: SdkChannel.invalidArgumentCode,
        message: 'expiryTime must be a whole-number epoch millis value',
      );
    });

    await tester.pumpWidget(
      MaterialApp(
        home: SdkDiagnosticPage(channel: SdkChannel(channel: channel)),
      ),
    );

    await tester.tap(find.byKey(const Key('run_sdk_check')));
    await tester.pumpAndSettle();

    expect(find.textContaining('Error: invalid_argument'), findsOneWidget);
  });
}
