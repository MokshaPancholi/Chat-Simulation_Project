# Chat_Simulation_App/views.py
"""
Django Views for Secure Chat Application
Handles authentication, message encryption/decryption, and user-specific chat
"""

from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
import json

from .encryption import PolyalphabeticEncryption
from .mongo_utils import MongoDBHandler
from .ai_security_analyzer import AISecurityAnalyzer

# Initialize components
encryptor = PolyalphabeticEncryption()
db = MongoDBHandler()
ai_analyzer = AISecurityAnalyzer()


# ==========================================
# AUTHENTICATION VIEWS
# ==========================================

def login_view(request):
    """
    Login page for both User A and User B.
    Shows separate login forms for each user.
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('chat')
        else:
            return render(request, 'Chat_Simulation_App/login.html', {
                'error': 'Invalid credentials'
            })

    return render(request, 'Chat_Simulation_App/login.html')


def logout_view(request):
    """Logout current user"""
    logout(request)
    return redirect('login')


# ==========================================
# CHAT INTERFACE
# ==========================================

@login_required
def chat_view(request):
    """
    Main chat interface (WhatsApp-style UI).
    Shows user-specific chat with their conversation partner.
    """
    current_user = request.user

    # Determine conversation partner
    if current_user.username == 'userA':
        partner_username = 'userB'
        partner_display = 'User B'
    elif current_user.username == 'userB':
        partner_username = 'userA'
        partner_display = 'User A'
    else:
        # Handle other users if needed
        partner_username = 'Unknown'
        partner_display = 'Unknown'

    context = {
        'current_user': current_user.username,
        'current_display': current_user.get_full_name() or current_user.username,
        'partner_username': partner_username,
        'partner_display': partner_display,
        'message_count': current_user.message_count if hasattr(current_user, 'message_count') else 0
    }

    return render(request, 'Chat_Simulation_App/chat.html', context)


# ==========================================
# MESSAGE OPERATIONS (API ENDPOINTS)
# ==========================================

@csrf_exempt
@login_required
def send_message(request):
    """
    Handle message sending with double-layer encryption.

    ENCRYPTION FLOW:
        Plaintext → Polyalphabetic → Ciphertext1 → DES → Ciphertext2 (stored)

    Process:
        1. Get plaintext message from authenticated user
        2. Get message count for key selection
        3. Apply Layer 1: Polyalphabetic encryption
        4. Apply Layer 2: DES encryption
        5. Generate SHA-256 integrity hash
        6. Store ONLY encrypted data in MongoDB
        7. Increment user's message count
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            receiver_username = data.get('receiver_username')
            message = data.get('message')

            if not message or not receiver_username:
                return JsonResponse({
                    'success': False,
                    'error': 'Missing message or receiver'
                }, status=400)

            # Get current user
            sender_username = request.user.username

            # Get message count for key selection
            message_count = db.get_sender_message_count(sender_username)

            # ==========================================
            # DOUBLE-LAYER ENCRYPTION
            # ==========================================
            encrypted_data = encryptor.encrypt(message, message_count)

            # Store ONLY encrypted data in cloud
            message_id = db.save_encrypted_message(
                sender_id=sender_username,
                receiver_id=receiver_username,
                encrypted_message=encrypted_data['ciphertext'],  # Ciphertext2
                key_index=encrypted_data['key_index'],
                integrity_hash=encrypted_data['integrity_hash']
            )

            return JsonResponse({
                'success': True,
                'message_id': str(message_id),
                'encryption_info': {
                    'key_used': encrypted_data['key_used'],
                    'layers': 2,
                    'encrypted_preview': encrypted_data['ciphertext'][:40] + '...'
                }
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


@login_required
def get_messages(request):
    """
    Retrieve and decrypt messages for the authenticated user.

    DECRYPTION FLOW:
        Ciphertext2 → DES → Ciphertext1 → Polyalphabetic → Plaintext

    Process:
        1. Fetch encrypted messages for current user's conversation
        2. For each message:
           a. Verify integrity hash (optional)
           b. Apply DES decryption (Layer 2)
           c. Apply Polyalphabetic decryption (Layer 1)
           d. Return plaintext to authorized user
        3. Messages are decrypted ONLY when displayed to authorized user
    """
    try:
        current_user = request.user.username
        partner_username = request.GET.get('partner_username')
        show_encrypted = request.GET.get('show_encrypted', 'false') == 'true'

        if not partner_username:
            return JsonResponse({
                'success': False,
                'error': 'Partner username required'
            }, status=400)

        # Get conversation between current user and partner
        encrypted_messages = db.get_conversation(current_user, partner_username)

        messages = []

        for msg in encrypted_messages:
            try:
                if show_encrypted:
                    # Show encrypted version (for demonstration/debugging)
                    messages.append({
                        'sender': msg['sender_id'],
                        'message': msg['encrypted_message'],
                        'key_used': encryptor.get_key_name(msg['key_index']),
                        'timestamp': msg['timestamp'].strftime('%H:%M:%S'),
                        'is_encrypted': True,
                        'is_own_message': (msg['sender_id'] == current_user)
                    })
                else:
                    # ==========================================
                    # DOUBLE-LAYER DECRYPTION
                    # ==========================================

                    # Decrypt message (automatic)
                    decrypted = encryptor.decrypt(
                        msg['encrypted_message'],
                        msg['key_index'],
                        msg.get('integrity_hash')  # Verify integrity
                    )

                    messages.append({
                        'sender': msg['sender_id'],
                        'message': decrypted,  # Plaintext shown only to authorized user
                        'timestamp': msg['timestamp'].strftime('%H:%M:%S'),
                        'is_encrypted': False,
                        'is_own_message': (msg['sender_id'] == current_user)
                    })

            except ValueError as e:
                # Handle integrity check failures
                if "INTEGRITY CHECK FAILED" in str(e):
                    messages.append({
                        'sender': msg['sender_id'],
                        'message': '[⚠️ MESSAGE INTEGRITY COMPROMISED]',
                        'timestamp': msg['timestamp'].strftime('%H:%M:%S'),
                        'is_encrypted': False,
                        'is_own_message': (msg['sender_id'] == current_user),
                        'error': 'Integrity verification failed'
                    })
                else:
                    raise e

        return JsonResponse({
            'success': True,
            'messages': messages,
            'total_count': len(messages),
            'current_user': current_user
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Message retrieval failed: {str(e)}'
        }, status=500)


@login_required
def get_user_info(request):
    """Get current user information"""
    user = request.user

    # Determine partner
    if user.username == 'userA':
        partner = 'userB'
    elif user.username == 'userB':
        partner = 'userA'
    else:
        partner = 'Unknown'

    return JsonResponse({
        'success': True,
        'user': {
            'username': user.username,
            'display_name': user.get_full_name() or user.username,
            'message_count': db.get_sender_message_count(user.username),
            'partner': partner
        }
    })


# ==========================================
# STATISTICS & ANALYSIS
# ==========================================

@login_required
def get_statistics(request):
    """Get encryption statistics for current user"""
    try:
        current_user = request.user.username

        # Get user-specific stats
        user_message_count = db.get_sender_message_count(current_user)

        # Get system-wide stats
        system_stats = db.get_database_stats()

        # Add encryption system info
        encryption_info = encryptor.get_system_info()

        return JsonResponse({
            'success': True,
            'user_stats': {
                'username': current_user,
                'messages_sent': user_message_count,
                'current_key_index': user_message_count % 7,
                'current_key_name': encryptor.get_key_name(user_message_count % 7)
            },
            'system_stats': system_stats,
            'encryption_system': encryption_info
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@login_required
def clear_messages(request):
    """Clear all messages (admin function)"""
    if request.method == 'POST':
        try:
            result = db.clear_all_messages()
            return JsonResponse({
                'success': True,
                'deleted_count': result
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


# ==========================================
# AI SECURITY ANALYSIS (Academic Feature)
# ==========================================

@login_required
def ai_security_analysis(request):
    """AI-powered security analysis of encryption"""
    try:
        all_messages = db.get_all_messages()

        if not all_messages:
            return JsonResponse({
                'success': True,
                'analysis': {
                    'security_score': 0,
                    'risk_level': 'NO_DATA',
                    'message': 'No messages to analyze'
                }
            })

        analysis = ai_analyzer.analyze_encryption_strength(all_messages)

        return JsonResponse({
            'success': True,
            'analysis': analysis
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
def security_report(request):
    """Generate comprehensive security report"""
    try:
        all_messages = db.get_all_messages()

        if not all_messages:
            return JsonResponse({
                'success': True,
                'report': {
                    'status': 'NO_DATA',
                    'message': 'No messages to analyze'
                }
            })

        report = ai_analyzer.generate_security_report(all_messages)

        # Add system info
        report['encryption_system'] = encryptor.get_system_info()

        return JsonResponse({
            'success': True,
            'report': report
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
def encryption_demo(request):
    """Demonstrate encryption/decryption process"""
    try:
        sample_text = request.GET.get('text', 'Hello World')
        message_num = int(request.GET.get('message_num', 0))

        # Encrypt
        encrypted = encryptor.encrypt(sample_text, message_num)

        # Get intermediate steps
        key_index = message_num % 7
        key = encryptor.keys[key_index]

        # Layer 1 output
        ciphertext1 = encryptor._encrypt_polyalphabetic(sample_text, key)

        return JsonResponse({
            'success': True,
            'demonstration': {
                'step_0_plaintext': sample_text,
                'step_1_polyalphabetic': {
                    'key_index': key_index,
                    'key_name': encryptor.get_key_name(key_index),
                    'key_value': key,
                    'output': ciphertext1
                },
                'step_2_des': {
                    'input': ciphertext1,
                    'output': encrypted['ciphertext'][:50] + '...'
                },
                'step_3_integrity': {
                    'hash': encrypted['integrity_hash'][:32] + '...'
                },
                'final_ciphertext': encrypted['ciphertext']
            }
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)