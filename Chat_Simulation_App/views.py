# Chat_Simulation_App/views.py
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .encryption import PolyalphabeticEncryption
from .mongo_utils import MongoDBHandler
from .ai_security_analyzer import AISecurityAnalyzer

# Initialize components
encryptor = PolyalphabeticEncryption()
db = MongoDBHandler()
ai_analyzer = AISecurityAnalyzer()


def chat_view(request):
    """Render main chat interface"""
    return render(request, 'Chat_Simulation_App/index.html')


@csrf_exempt
def send_message(request):
    """
    Handle message sending with encryption and AI analysis
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            sender_id = data.get('sender_id')
            receiver_id = data.get('receiver_id')
            message = data.get('message')

            if not all([sender_id, receiver_id, message]):
                return JsonResponse({'success': False, 'error': 'Missing data'}, status=400)

            # Get current message count for THIS SENDER only (for key rotation)
            message_count = db.get_sender_message_count(sender_id)

            # Encrypt message with dynamic key
            encrypted_data = encryptor.encrypt(message, message_count)

            # Store in cloud database (only encrypted data)
            db.save_encrypted_message(
                sender_id=sender_id,
                receiver_id=receiver_id,
                encrypted_message=encrypted_data['ciphertext'],
                key_index=encrypted_data['key_index']
            )

            return JsonResponse({
                'success': True,
                'encrypted_preview': encrypted_data['ciphertext'][:50] + '...',
                'key_used': encrypted_data['key_used'],
                'message_count': message_count + 1
            })

        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)

    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)


def get_messages(request):
    """
    Retrieve and decrypt messages for display
    """
    try:
        sender_id = request.GET.get('sender_id')
        receiver_id = request.GET.get('receiver_id')
        show_encrypted = request.GET.get('show_encrypted', 'false') == 'true'

        if not sender_id or not receiver_id:
            return JsonResponse({'success': False, 'error': 'Missing IDs'}, status=400)

        # Get all messages for this conversation
        encrypted_messages = db.get_conversation(sender_id, receiver_id)

        messages = []
        for msg in encrypted_messages:
            if show_encrypted:
                # Show encrypted version
                messages.append({
                    'sender': msg['sender_id'],
                    'message': msg['encrypted_message'],
                    'key_used': encryptor.get_key_name(msg['key_index']),
                    'timestamp': msg['timestamp'].strftime('%H:%M:%S'),
                    'is_encrypted': True
                })
            else:
                # Decrypt and show plaintext
                decrypted = encryptor.decrypt(
                    msg['encrypted_message'],
                    msg['key_index']
                )
                messages.append({
                    'sender': msg['sender_id'],
                    'message': decrypted,
                    'timestamp': msg['timestamp'].strftime('%H:%M:%S'),
                    'is_encrypted': False
                })

        return JsonResponse({
            'success': True,
            'messages': messages,
            'total_count': len(messages)
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


def get_statistics(request):
    """
    Get database and encryption statistics
    """
    try:
        stats = db.get_database_stats()

        # Add encryption info
        stats['encryption'] = {
            'total_keys': 7,
            'key_combinations': [
                'K1', 'K2', 'K3',
                'K1+K2', 'K2+K3', 'K1+K3', 'K1+K2+K3'
            ],
            'rotation_method': 'Sequential based on message count'
        }

        return JsonResponse({
            'success': True,
            'statistics': stats
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@csrf_exempt
def clear_messages(request):
    """
    Clear all messages from database
    """
    if request.method == 'POST':
        try:
            result = db.clear_all_messages()
            return JsonResponse({
                'success': True,
                'deleted_count': result
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)

    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)


# ============================================
# NEW: DEGREE-LEVEL AI SECURITY ENDPOINTS
# ============================================

def ai_security_analysis(request):
    """
    NEW: AI-assisted security analysis endpoint
    Analyzes encryption strength and patterns
    """
    try:
        # Get all encrypted messages from database
        all_messages = db.get_all_messages()

        if not all_messages:
            return JsonResponse({
                'success': True,
                'analysis': {
                    'security_score': 0,
                    'risk_level': 'NO_DATA',
                    'message': 'No messages to analyze. Send some messages first.'
                }
            })

        # Run AI analysis
        analysis = ai_analyzer.analyze_encryption_strength(all_messages)

        return JsonResponse({
            'success': True,
            'analysis': analysis
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


def attack_simulation(request):
    """
    NEW: Simulate cryptographic attack scenarios
    Tests resistance against common attacks
    """
    try:
        all_messages = db.get_all_messages()

        if not all_messages:
            return JsonResponse({
                'success': True,
                'simulations': {
                    'message': 'No messages to test. Send some messages first.'
                }
            })

        # Run attack simulations
        attack_results = ai_analyzer.simulate_attack_scenarios(all_messages)

        return JsonResponse({
            'success': True,
            'attack_simulations': attack_results,
            'interpretation': {
                'frequency_analysis': 'Tests if character frequency reveals patterns',
                'known_plaintext': 'Tests resistance when attacker has some plaintext-ciphertext pairs',
                'ciphertext_only': 'Tests brute-force attack difficulty (hardest scenario)'
            }
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


def security_report(request):
    """
    NEW: Generate comprehensive security report
    Complete analysis for academic presentation
    """
    try:
        all_messages = db.get_all_messages()

        if not all_messages:
            return JsonResponse({
                'success': True,
                'report': {
                    'status': 'NO_DATA',
                    'message': 'Send messages to generate security report'
                }
            })

        # Generate full report
        report = ai_analyzer.generate_security_report(all_messages)

        return JsonResponse({
            'success': True,
            'report': report,
            'disclaimer': 'This analysis is for academic demonstration purposes. '
                          'It does not constitute professional security audit.'
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)