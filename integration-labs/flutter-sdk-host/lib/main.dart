import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'sdk_channel.dart';

void main() {
  runApp(const SdkHostApp());
}

class SdkHostApp extends StatelessWidget {
  const SdkHostApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Flutter SDK Host',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF1F4B3A)),
        useMaterial3: true,
      ),
      home: const SdkDiagnosticPage(),
    );
  }
}

class SdkDiagnosticPage extends StatefulWidget {
  const SdkDiagnosticPage({super.key, this.channel});

  final SdkChannel? channel;

  @override
  State<SdkDiagnosticPage> createState() => SdkDiagnosticPageState();
}

class SdkDiagnosticPageState extends State<SdkDiagnosticPage> {
  late final SdkChannel _channel;
  final TextEditingController _currentController =
      TextEditingController(text: '999');
  final TextEditingController _expiryController =
      TextEditingController(text: '1000');

  String _integrationStatus = 'Native Android SDK bridge ready for checks';
  String _result = 'Result: not run';
  String _error = '';

  @override
  void initState() {
    super.initState();
    _channel = widget.channel ?? SdkChannel();
  }

  @override
  void dispose() {
    _currentController.dispose();
    _expiryController.dispose();
    super.dispose();
  }

  Future<void> runSdkCheck() async {
    setState(() {
      _error = '';
      _result = 'Result: running';
    });
    final int? currentTime = int.tryParse(_currentController.text.trim());
    final int? expiryTime = int.tryParse(_expiryController.text.trim());
    if (currentTime == null || expiryTime == null) {
      setState(() {
        _result = 'Result: not run';
        _error =
            'Enter whole-number epoch millis for both timestamps. Fractional values are rejected.';
      });
      return;
    }
    try {
      final bool expired = await _channel.isExpired(
        currentTime: currentTime,
        expiryTime: expiryTime,
      );
      setState(() {
        _result = 'Result: isExpired=$expired';
        _error = '';
      });
    } on PlatformException catch (error) {
      setState(() {
        _result = 'Result: error';
        _error = 'Error: ${error.code} ${error.message ?? ''}'.trim();
      });
    } catch (error) {
      setState(() {
        _result = 'Result: error';
        _error = 'Error: unexpected failure';
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('SDK Diagnostic')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text(_integrationStatus, key: const Key('integration_status')),
          const SizedBox(height: 16),
          TextField(
            key: const Key('current_time_field'),
            controller: _currentController,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(
              labelText: 'Current timestamp (epoch millis)',
            ),
          ),
          const SizedBox(height: 12),
          TextField(
            key: const Key('expiry_time_field'),
            controller: _expiryController,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(
              labelText: 'Expiration timestamp (epoch millis)',
            ),
          ),
          const SizedBox(height: 16),
          FilledButton(
            key: const Key('run_sdk_check'),
            onPressed: runSdkCheck,
            child: const Text('Run SDK Check'),
          ),
          const SizedBox(height: 16),
          Text(_result, key: const Key('sdk_result')),
          if (_error.isNotEmpty) ...[
            const SizedBox(height: 8),
            Text(_error, key: const Key('sdk_error')),
          ],
        ],
      ),
    );
  }
}
