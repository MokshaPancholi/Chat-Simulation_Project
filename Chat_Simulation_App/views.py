# Chat_Simulation_App/views.py
"""
Updated views to support double-layer encryption system.
Handles: Polyalphabetic + DES encryption with integrity verification
"""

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
    Handle message sending with DOUBLE-LAYER encryption and integrity check.

    Process:
    1. Get plaintext message from user
    2. Encrypt with Polyalphabetic cipher (Layer 1)
    3. Encrypt with DES (Layer 2)
    4. Generate SHA-256 integrity hash
    5. Store only encrypted data in cloud database
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            sender_id = data.get('sender_id')
            receiver_id = data.get('receiver_id')
            message = data.get('message')

            if not all([sender_id, receiver_id, message]):
                return JsonResponse({
                    'success': False,
                    'error': 'Missing required fields'
                }, status=400)

            # Get current message count for THIS SENDER (for key rotation)
            message_count = db.get_sender_message_count(sender_id)

            # ==========================================
            # DOUBLE-LAYER ENCRYPTION
            # ==========================================
            encrypted_data = encryptor.encrypt(message, message_count)

            # Store in cloud database (ONLY encrypted data)
            message_id = db.save_encrypted_message(
                sender_id=sender_id,
                receiver_id=receiver_id,
                encrypted_message=encrypted_data['ciphertext'],  # Double-encrypted
                key_index=encrypted_data['key_index'],
                integrity_hash=encrypted_data['integrity_hash']  # For verification
            )

            return JsonResponse({
                'success': True,
                'message_id': str(message_id),
                'encryption_info': {
                    'encrypted_preview': encrypted_data['ciphertext'][:50] + '...',
                    'polyalphabetic_key': encrypted_data['key_used'],
                    'des_encryption': 'Applied',
                    'integrity_hash': encrypted_data['integrity_hash'][:16] + '...',
                    'layers': 2
                },
                'message_count': message_count + 1
            })

        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Encryption failed: {str(e)}'
            }, status=500)

    return JsonResponse({
        'success': False,
        'error': 'Invalid request method'
    }, status=405)


def get_messages(request):
    """
    Retrieve and decrypt messages for display.

    Process:
    1. Fetch double-encrypted messages from database
    2. Verify integrity hash (optional)
    3. Decrypt with DES (Layer 2)
    4. Decrypt with Polyalphabetic cipher (Layer 1)
    5. Return plaintext or encrypted view based on parameter
    """
    try:
        sender_id = request.GET.get('sender_id')
        receiver_id = request.GET.get('receiver_id')
        show_encrypted = request.GET.get('show_encrypted', 'false') == 'true'
        verify_integrity = request.GET.get('verify_integrity', 'true') == 'true'

        if not sender_id or not receiver_id:
            return JsonResponse({
                'success': False,
                'error': 'Missing sender_id or receiver_id'
            }, status=400)

        # Get all messages for this conversation
        encrypted_messages = db.get_conversation(sender_id, receiver_id)

        messages = []
        integrity_warnings = []

        for msg in encrypted_messages:
            try:
                if show_encrypted:
                    # Show encrypted version (for demonstration)
                    messages.append({
                        'sender': msg['sender_id'],
                        'message': msg['encrypted_message'],
                        'key_used': encryptor.get_key_name(msg['key_index']),
                        'timestamp': msg['timestamp'].strftime('%H:%M:%S'),
                        'is_encrypted': True,
                        'layers': msg.get('encryption_layers', 2),
                        'has_integrity_hash': bool(msg.get('integrity_hash'))
                    })
                else:
                    # ==========================================
                    # DOUBLE-LAYER DECRYPTION
                    # ==========================================

                    # Optional: Verify integrity before decrypting
                    verify_hash = msg.get('integrity_hash') if verify_integrity else None

                    try:
                        decrypted = encryptor.decrypt(
                            msg['encrypted_message'],
                            msg['key_index'],
                            verify_hash
                        )

                        messages.append({
                            'sender': msg['sender_id'],
                            'message': decrypted,
                            'timestamp': msg['timestamp'].strftime('%H:%M:%S'),
                            'is_encrypted': False,
                            'integrity_verified': verify_integrity
                        })

                    except ValueError as ve:
                        # Integrity check failed
                        if "INTEGRITY CHECK FAILED" in str(ve):
                            integrity_warnings.append({
                                'timestamp': msg['timestamp'].strftime('%H:%M:%S'),
                                'sender': msg['sender_id'],
                                'error': 'Message integrity compromised!'
                            })
                            # Still attempt decryption without verification
                            decrypted = encryptor.decrypt(
                                msg['encrypted_message'],
                                msg['key_index'],
                                None  # Skip verification
                            )
                            messages.append({
                                'sender': msg['sender_id'],
                                'message': decrypted + ' [⚠️ INTEGRITY WARNING]',
                                'timestamp': msg['timestamp'].strftime('%H:%M:%S'),
                                'is_encrypted': False,
                                'integrity_verified': False
                            })
                        else:
                            raise ve

            except Exception as e:
                print(f"Error processing message: {e}")
                continue

        response_data = {
            'success': True,
            'messages': messages,
            'total_count': len(messages),
            'encryption_layers': 2
        }

        if integrity_warnings:
            response_data['integrity_warnings'] = integrity_warnings

        return JsonResponse(response_data)

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Retrieval failed: {str(e)}'
        }, status=500)


def get_statistics(request):
    """
    Get comprehensive database and encryption statistics.
    """
    try:
        # Get database stats
        stats = db.get_database_stats()

        # Add detailed encryption info
        stats['encryption'] = encryptor.get_key_info()

        # Add key distribution
        stats['key_distribution'] = db.get_key_distribution()

        # Add ciphertext statistics
        stats['ciphertext_stats'] = db.get_ciphertext_statistics()

        return JsonResponse({
            'success': True,
            'statistics': stats
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
def clear_messages(request):
    """
    Clear all messages from database.
    """
    if request.method == 'POST':
        try:
            result = db.clear_all_messages()
            return JsonResponse({
                'success': True,
                'deleted_count': result,
                'message': f'Cleared {result} encrypted messages'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)

    return JsonResponse({
        'success': False,
        'error': 'Invalid request method'
    }, status=405)


# ============================================
# AI SECURITY ANALYSIS ENDPOINTS
# ============================================

def ai_security_analysis(request):
    """
    AI-assisted security analysis endpoint.
    Analyzes double-encrypted message security.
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
                    'message': 'No messages to analyze. Send some messages first.',
                    'encryption_layers': 2
                }
            })

        # Run AI analysis on double-encrypted data
        analysis = ai_analyzer.analyze_encryption_strength(all_messages)

        # Add encryption layer info
        analysis['encryption_info'] = {
            'layers': 2,
            'layer_1': 'Polyalphabetic Cipher (7 rotating keys)',
            'layer_2': 'DES (Data Encryption Standard)',
            'integrity': 'SHA-256 Hash Verification'
        }

        return JsonResponse({
            'success': True,
            'analysis': analysis
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


def attack_simulation(request):
    """
    Simulate cryptographic attack scenarios.
    Tests resistance of double-layer encryption.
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

        # Add context about double-layer protection
        attack_results['double_layer_note'] = (
            'Double-layer encryption (Polyalphabetic + DES) significantly '
            'increases attack difficulty. Attacker must break both layers.'
        )

        return JsonResponse({
            'success': True,
            'attack_simulations': attack_results,
            'interpretation': {
                'frequency_analysis': 'Tests if DES-encrypted output reveals character patterns',
                'known_plaintext': 'Tests resistance when attacker has plaintext-ciphertext pairs',
                'ciphertext_only': 'Tests brute-force difficulty (must break DES + Polyalphabetic)'
            },
            'protection_layers': 2
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


def security_report(request):
    """
    Generate comprehensive security report.
    Complete analysis for academic presentation.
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

        # Add encryption system details
        report['encryption_system'] = {
            'architecture': 'Double-Layer Hybrid Encryption',
            'layer_1': {
                'name': 'Polyalphabetic Cipher',
                'type': 'Classical Cryptography',
                'keys': 7,
                'rotation': 'Message count based (modulo 7)'
            },
            'layer_2': {
                'name': 'DES',
                'type': 'Symmetric Key Cryptography',
                'key_size': '64 bits (8 bytes)',
                'block_size': '64 bits',
                'mode': 'ECB'
            },
            'integrity': {
                'method': 'SHA-256 Cryptographic Hash',
                'purpose': 'Detect message tampering',
                'length': '256 bits (32 bytes)'
            }
        }

        return JsonResponse({
            'success': True,
            'report': report,
            'disclaimer': (
                'This analysis demonstrates academic cryptographic concepts. '
                'Production systems should use modern standards like AES-256.'
            )
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


# ==========================================
# NEW: Encryption System Demo Endpoint
# ==========================================

def encryption_demo(request):
    """
    NEW: Demonstrate the complete encryption/decryption flow.
    Useful for presentations and debugging.
    """
    try:
        sample_text = request.GET.get('text', 'Hello World')
        message_num = int(request.GET.get('message_num', 0))

        # Get demonstration
        demo = encryptor.demonstrate_encryption_flow(sample_text, message_num)

        return JsonResponse({
            'success': True,
            'demonstration': demo,
            'educational_note': (
                'This shows the step-by-step encryption process: '
                'Plaintext → Polyalphabetic → DES → Final Ciphertext'
            )
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)