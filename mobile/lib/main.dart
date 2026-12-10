
import 'package:flutter/material.dart';
import 'dart:io';
import 'package:image_picker/image_picker.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:typed_data';
import 'package:flutter/foundation.dart';

void main() {
  runApp(BrinjalDiseaseApp());
}

class BrinjalDiseaseApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Brinjal Disease Detector',
      theme: ThemeData(
        primarySwatch: Colors.green,
        visualDensity: VisualDensity.adaptivePlatformDensity,
      ),
      home: HomeScreen(),
      debugShowCheckedModeBanner: false,
    );
  }
}

class HomeScreen extends StatefulWidget {
  @override
  _HomeScreenState createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  File? _image;
  bool _loading = false;
  Map<String, dynamic>? _prediction;
  String _language = 'english';
  final ImagePicker _picker = ImagePicker();

  // Backend URL is supplied at runtime/build time.
  // No IP address is hardcoded in this source file.
  // Example:
  // flutter run --dart-define=API_BASE_URL=<your-backend-address>
  final String API_URL =
      const String.fromEnvironment('API_BASE_URL');

  Future<void> _pickImage(ImageSource source) async {
    try {
      final XFile? pickedFile = await _picker.pickImage(
        source: source,
        maxWidth: 1024,
        maxHeight: 1024,
        imageQuality: 85,
      );

      if (pickedFile != null) {
        setState(() {
          _image = File(pickedFile.path);
          _prediction = null;
        });
      }
    } catch (e) {
      _showError('Error picking image: $e');
    }
  }

  Future<void> _analyzeImage() async {
    if (_image == null) return;

    if (API_URL.trim().isEmpty) {
      _showError(
        'Backend URL is not configured. Run with --dart-define=API_BASE_URL=<your-backend-address>.',
      );
      return;
    }

    setState(() => _loading = true);

    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$API_URL/predict'),
      );

      request.files.add(
        await http.MultipartFile.fromPath('file', _image!.path),
      );

      var streamedResponse = await request.send();
      var response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        var data = json.decode(response.body);

        setState(() {
          _prediction = data['prediction'];
          _loading = false;
        });

        Navigator.push(
          context,
          MaterialPageRoute(
            builder: (context) => ResultsScreen(
              image: _image!,
              prediction: _prediction!,
              language: _language,
              apiUrl: API_URL,
            ),
          ),
        );
      } else {
        throw Exception('Prediction failed');
      }
    } catch (e) {
      setState(() => _loading = false);
      _showError('Error: $e');
    }
  }

  void _showError(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: Colors.red,
      ),
    );
  }

  Widget _buildLanguageToggle() {
    return Container(
      padding: EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: Colors.green.shade100,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(
            Icons.language,
            color: Colors.green.shade800,
            size: 20,
          ),
          SizedBox(width: 8),
          GestureDetector(
            onTap: () => setState(() => _language = 'english'),
            child: Text(
              'English',
              style: TextStyle(
                color: _language == 'english'
                    ? Colors.green.shade900
                    : Colors.green.shade600,
                fontWeight: _language == 'english'
                    ? FontWeight.bold
                    : FontWeight.normal,
              ),
            ),
          ),
          Text(
            ' | ',
            style: TextStyle(color: Colors.green.shade600),
          ),
          GestureDetector(
            onTap: () => setState(() => _language = 'tamil'),
            child: Text(
              'தமிழ்',
              style: TextStyle(
                color: _language == 'tamil'
                    ? Colors.green.shade900
                    : Colors.green.shade600,
                fontWeight: _language == 'tamil'
                    ? FontWeight.bold
                    : FontWeight.normal,
              ),
            ),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [
              Colors.green.shade50,
              Colors.green.shade100,
            ],
          ),
        ),
        child: SafeArea(
          child: Column(
            children: [
              // Header
              Padding(
                padding: EdgeInsets.all(20),
                child: Column(
                  children: [
                    Row(
                      mainAxisAlignment:
                          MainAxisAlignment.spaceBetween,
                      children: [
                        Column(
                          crossAxisAlignment:
                              CrossAxisAlignment.start,
                          children: [
                            Text(
                              '🍆 Brinjal Disease',
                              style: TextStyle(
                                fontSize: 24,
                                fontWeight: FontWeight.bold,
                                color: Colors.green.shade900,
                              ),
                            ),
                            Text(
                              _language == 'english'
                                  ? 'AI-Powered Detection'
                                  : 'AI அடிப்படையிலான கண்டறிதல்',
                              style: TextStyle(
                                fontSize: 14,
                                color: Colors.green.shade700,
                              ),
                            ),
                          ],
                        ),
                        _buildLanguageToggle(),
                      ],
                    ),
                  ],
                ),
              ),

              // Main content
              Expanded(
                child: _image == null
                    ? _buildInitialScreen()
                    : _buildImagePreview(),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildInitialScreen() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(
            Icons.eco,
            size: 100,
            color: Colors.green.shade300,
          ),
          SizedBox(height: 20),
          Text(
            _language == 'english'
                ? 'Upload or Capture Plant Image'
                : 'செடி படத்தை பதிவேற்றவும் அல்லது எடுக்கவும்',
            style: TextStyle(
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: Colors.green.shade900,
            ),
            textAlign: TextAlign.center,
          ),
          SizedBox(height: 10),
          Padding(
            padding: EdgeInsets.symmetric(horizontal: 40),
            child: Text(
              _language == 'english'
                  ? 'Get instant disease detection and expert advice'
                  : 'உடனடி நோய் கண்டறிதல் மற்றும் நிபுணர் ஆலோசனை',
              style: TextStyle(
                fontSize: 14,
                color: Colors.green.shade700,
              ),
              textAlign: TextAlign.center,
            ),
          ),
          SizedBox(height: 40),
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              _buildActionButton(
                icon: Icons.photo_library,
                label: _language == 'english'
                    ? 'Gallery'
                    : 'கேலரி',
                onTap: () => _pickImage(ImageSource.gallery),
              ),
              SizedBox(width: 20),
              _buildActionButton(
                icon: Icons.camera_alt,
                label: _language == 'english'
                    ? 'Camera'
                    : 'கேமரா',
                onTap: () => _pickImage(ImageSource.camera),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildActionButton({
    required IconData icon,
    required String label,
    required VoidCallback onTap,
  }) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        width: 140,
        padding: EdgeInsets.all(20),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(20),
          boxShadow: [
            BoxShadow(
              color: Colors.green.withOpacity(0.2),
              blurRadius: 10,
              offset: Offset(0, 5),
            ),
          ],
        ),
        child: Column(
          children: [
            Icon(
              icon,
              size: 50,
              color: Colors.green.shade600,
            ),
            SizedBox(height: 10),
            Text(
              label,
              style: TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.bold,
                color: Colors.green.shade900,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildImagePreview() {
    return Column(
      children: [
        Expanded(
          child: Center(
            child: Container(
              margin: EdgeInsets.all(20),
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(20),
                boxShadow: [
                  BoxShadow(
                    color: Colors.green.withOpacity(0.3),
                    blurRadius: 10,
                    offset: Offset(0, 5),
                  ),
                ],
              ),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(20),
                child: Image.file(
                  _image!,
                  fit: BoxFit.cover,
                ),
              ),
            ),
          ),
        ),
        Padding(
          padding: EdgeInsets.all(20),
          child: Column(
            children: [
              SizedBox(
                width: double.infinity,
                height: 55,
                child: ElevatedButton(
                  onPressed: _loading ? null : _analyzeImage,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.green.shade600,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(15),
                    ),
                  ),
                  child: _loading
                      ? CircularProgressIndicator(
                          color: Colors.white,
                        )
                      : Text(
                          _language == 'english'
                              ? 'Analyze Plant'
                              : 'செடியை பகுப்பாய்வு செய்யவும்',
                          style: TextStyle(
                            fontSize: 18,
                            color: Colors.white,
                          ),
                        ),
                ),
              ),
              SizedBox(height: 10),
              TextButton(
                onPressed: () => setState(() {
                  _image = null;
                  _prediction = null;
                }),
                child: Text(
                  _language == 'english'
                      ? 'Choose Another Image'
                      : 'வேறு படம் தேர்வு செய்யவும்',
                  style: TextStyle(
                    color: Colors.green.shade700,
                  ),
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

// Results Screen with Chat
class ResultsScreen extends StatefulWidget {
  final File image;
  final Map<String, dynamic> prediction;
  final String language;
  final String apiUrl;

  ResultsScreen({
    required this.image,
    required this.prediction,
    required this.language,
    required this.apiUrl,
  });

  @override
  _ResultsScreenState createState() => _ResultsScreenState();
}

class _ResultsScreenState extends State<ResultsScreen> {
  List<Map<String, dynamic>> _messages = [];
  TextEditingController _messageController =
      TextEditingController();
  ScrollController _scrollController = ScrollController();
  bool _chatLoading = false;

  @override
  void initState() {
    super.initState();
    _addInitialMessage();
  }

  void _addInitialMessage() {
    String disease = widget.prediction['disease'];
    double confidence = widget.prediction['confidence'];
    var info = widget.prediction['info'];

    String initialMsg = widget.language == 'english'
        ? "I've analyzed your plant. The diagnosis is $disease with ${confidence}% confidence. ${info['description']}. How can I help you?"
        : "உங்கள் செடியை பகுப்பாய்வு செய்துள்ளேன். நோய்: $disease, ${confidence}% நம்பிக்கை. ${info['tamil']}. எப்படி உதவ முடியும்?";

    setState(() {
      _messages.add({
        'type': 'ai',
        'text': initialMsg,
        'timestamp': DateTime.now(),
      });
    });
  }

  Future<void> _sendMessage() async {
    if (_messageController.text.trim().isEmpty) return;

    if (widget.apiUrl.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text(
            'Backend URL is not configured. Run with --dart-define=API_BASE_URL=<your-backend-address>.',
          ),
        ),
      );
      return;
    }

    String userMessage = _messageController.text;
    _messageController.clear();

    setState(() {
      _messages.add({
        'type': 'user',
        'text': userMessage,
        'timestamp': DateTime.now(),
      });
      _chatLoading = true;
    });

    _scrollToBottom();

    try {
      var response = await http.post(
        Uri.parse('${widget.apiUrl}/chat'),
        headers: {
          'Content-Type': 'application/json',
        },
        body: json.encode({
          'message': userMessage,
          'language': widget.language,
          'disease': widget.prediction['disease'],
        }),
      );

      if (response.statusCode == 200) {
        var data = json.decode(response.body);

        setState(() {
          _messages.add({
            'type': 'ai',
            'text': data['response'],
            'timestamp': DateTime.now(),
          });
          _chatLoading = false;
        });

        _scrollToBottom();
      }
    } catch (e) {
      setState(() => _chatLoading = false);

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e')),
      );
    }
  }

  void _scrollToBottom() {
    Future.delayed(Duration(milliseconds: 100), () {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  Color _getSeverityColor(String severity) {
    switch (severity) {
      case 'none':
        return Colors.green;
      case 'low':
        return Colors.blue;
      case 'medium':
        return Colors.orange;
      case 'high':
        return Colors.deepOrange;
      case 'critical':
        return Colors.red;
      default:
        return Colors.grey;
    }
  }

  @override
  Widget build(BuildContext context) {
    var info = widget.prediction['info'];
    String disease = widget.prediction['disease'];
    double confidence = widget.prediction['confidence'];

    return Scaffold(
      appBar: AppBar(
        title: Text(
          widget.language == 'english'
              ? 'Results'
              : 'முடிவுகள்',
        ),
        backgroundColor: Colors.green.shade600,
      ),
      body: Column(
        children: [
          // Results Summary
          Container(
            color: _getSeverityColor(info['severity'])
                .withOpacity(0.1),
            padding: EdgeInsets.all(16),
            child: Column(
              children: [
                Row(
                  children: [
                    ClipRRect(
                      borderRadius: BorderRadius.circular(10),
                      child: Image.file(
                        widget.image,
                        width: 100,
                        height: 100,
                        fit: BoxFit.cover,
                      ),
                    ),
                    SizedBox(width: 16),
                    Expanded(
                      child: Column(
                        crossAxisAlignment:
                            CrossAxisAlignment.start,
                        children: [
                          Text(
                            disease,
                            style: TextStyle(
                              fontSize: 20,
                              fontWeight: FontWeight.bold,
                              color: _getSeverityColor(
                                info['severity'],
                              ),
                            ),
                          ),
                          SizedBox(height: 4),
                          Text(
                            '${confidence}% ${widget.language == 'english' ? 'Confidence' : 'நம்பிக்கை'}',
                            style: TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          SizedBox(height: 8),
                          Text(
                            widget.language == 'english'
                                ? info['description']
                                : info['tamil'],
                            style: TextStyle(fontSize: 12),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
                SizedBox(height: 12),
                Container(
                  padding: EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: Colors.blue.shade50,
                    borderRadius: BorderRadius.circular(10),
                    border: Border.all(
                      color: Colors.blue.shade200,
                    ),
                  ),
                  child: Row(
                    children: [
                      Icon(
                        Icons.tips_and_updates,
                        color: Colors.blue.shade700,
                      ),
                      SizedBox(width: 8),
                      Expanded(
                        child: Text(
                          widget.language == 'english'
                              ? info['treatment']
                              : info['tamil_treatment'],
                          style: TextStyle(fontSize: 12),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),

          // Chat Section
          Padding(
            padding: EdgeInsets.all(12),
            child: Row(
              children: [
                Icon(
                  Icons.chat_bubble_outline,
                  color: Colors.green.shade700,
                ),
                SizedBox(width: 8),
                Text(
                  widget.language == 'english'
                      ? 'Ask AI Assistant'
                      : 'AI உதவியாளரிடம் கேளுங்கள்',
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.bold,
                    color: Colors.green.shade900,
                  ),
                ),
              ],
            ),
          ),

          // Messages
          Expanded(
            child: ListView.builder(
              controller: _scrollController,
              padding: EdgeInsets.symmetric(horizontal: 12),
              itemCount: _messages.length,
              itemBuilder: (context, index) {
                var message = _messages[index];
                bool isUser = message['type'] == 'user';

                return Align(
                  alignment: isUser
                      ? Alignment.centerRight
                      : Alignment.centerLeft,
                  child: Container(
                    margin: EdgeInsets.only(bottom: 12),
                    padding: EdgeInsets.symmetric(
                      horizontal: 16,
                      vertical: 12,
                    ),
                    constraints: BoxConstraints(
                      maxWidth:
                          MediaQuery.of(context).size.width * 0.75,
                    ),
                    decoration: BoxDecoration(
                      color: isUser
                          ? Colors.green.shade600
                          : Colors.grey.shade200,
                      borderRadius: BorderRadius.circular(16),
                    ),
                    child: Text(
                      message['text'],
                      style: TextStyle(
                        color: isUser
                            ? Colors.white
                            : Colors.black87,
                        fontSize: 14,
                      ),
                    ),
                  ),
                );
              },
            ),
          ),

          if (_chatLoading)
            Padding(
              padding: EdgeInsets.all(8),
              child: CircularProgressIndicator(
                color: Colors.green,
              ),
            ),

          // Input
          Container(
            padding: EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: Colors.white,
              boxShadow: [
                BoxShadow(
                  color: Colors.grey.withOpacity(0.2),
                  blurRadius: 5,
                  offset: Offset(0, -2),
                ),
              ],
            ),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _messageController,
                    decoration: InputDecoration(
                      hintText: widget.language == 'english'
                          ? 'Ask about treatment, prevention...'
                          : 'சிகிச்சை, தடுப்பு பற்றி கேளுங்கள்...',
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(25),
                        borderSide: BorderSide(
                          color: Colors.grey.shade300,
                        ),
                      ),
                      contentPadding: EdgeInsets.symmetric(
                        horizontal: 20,
                        vertical: 10,
                      ),
                    ),
                    onSubmitted: (_) => _sendMessage(),
                  ),
                ),
                SizedBox(width: 8),
                CircleAvatar(
                  backgroundColor: Colors.green.shade600,
                  child: IconButton(
                    icon: Icon(
                      Icons.send,
                      color: Colors.white,
                    ),
                    onPressed: _sendMessage,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  @override
  void dispose() {
    _messageController.dispose();
    _scrollController.dispose();
    super.dispose();
  }
}
