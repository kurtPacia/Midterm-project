from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import SecurityUser, CipherOperation
import requests
import random
import json
import qrcode
import pyotp
import base64
from io import BytesIO
import re


def login_view(request):
    """Display the login page"""
    return render(request, 'login.html')


@login_required
def dashboard_view(request):
    """Display the programming dashboard"""
    return render(request, 'dashboard.html')


def get_activity(activity_type=None, participants=None):
    """
    Helper function to fetch activities from the Bored API.
    
    Args:
        activity_type (str, optional): Type of activity (education, recreational, etc.)
        participants (int, optional): Number of participants
    
    Returns:
        tuple: (activity_data, error_message)
    """
    API_URL = "https://bored-api.appbrewery.com"
    params = {}
    
    if activity_type:
        params["type"] = activity_type
    if participants:
        params["participants"] = participants

    # Choose endpoint based on whether we have filters
    url = f"{API_URL}/filter" if params else f"{API_URL}/random"

    try:
        response = requests.get(url, params=params, timeout=10)
        
        # Handle 404 - no activities found
        if response.status_code == 404:
            return None, "No activities found with those filters. Try different options!"
        
        # Raise exception for other HTTP errors
        response.raise_for_status()
        
        data = response.json()
        
        # Handle list response (multiple activities)
        if isinstance(data, list):
            if not data:
                return None, "No activities found with those filters."
            # Randomly select one activity from the list
            data = random.choice(data)
        
        return data, None
        
    except requests.exceptions.Timeout:
        return None, "Request timed out. Please try again."
    except requests.exceptions.ConnectionError:
        return None, "Could not connect to the Bored API. Please check your internet connection."
    except requests.exceptions.RequestException as e:
        return None, f"An error occurred while fetching activities: {str(e)}"
    except Exception as e:
        return None, f"An unexpected error occurred: {str(e)}"


def api_calls_exercise(request):
    """
    Programming Exercise 1 - API Calls view.
    Handles both GET and POST requests for the Bored API integration.
    """
    context = {
        'result': None,
        'error': None,
        'activity_types': [
            ('', 'Any Type'),
            ('education', 'Education'),
            ('recreational', 'Recreational'),
            ('social', 'Social'),
            ('diy', 'DIY'),
            ('charity', 'Charity'),
            ('cooking', 'Cooking'),
            ('relaxation', 'Relaxation'),
            ('music', 'Music'),
            ('busywork', 'Busywork'),
        ]
    }
    
    if request.method == 'POST':
        # Get form data
        activity_type = request.POST.get('type', '').strip().lower() or None
        participants_raw = request.POST.get('participants', '').strip()
        
        # Validate participants input
        participants = None
        if participants_raw:
            try:
                participants = int(participants_raw)
                if participants < 1 or participants > 10:
                    context['error'] = "Number of participants must be between 1 and 10."
                    return render(request, 'api_calls.html', context)
            except ValueError:
                context['error'] = "Please enter a valid number for participants."
                return render(request, 'api_calls.html', context)
        
        # Fetch activity from API
        result, error = get_activity(activity_type, participants)
        
        context['result'] = result
        context['error'] = error
        
        # Preserve form data for user convenience
        context['selected_type'] = activity_type or ''
        context['selected_participants'] = participants_raw
    
    return render(request, 'api_calls.html', context)


def scripting_exercise2(request):
    """
    Scripting Exercise 2 - Automation view.
    Handles both GET (load activity) and POST (start automation) requests.
    """
    if request.method == 'POST':
        # Handle AJAX POST request to start automation
        try:
            # Simulate API call to start automation task
            automation_response = start_automation_task()
            
            # Send email notification after successful automation
            email_sent = False
            email_error = None
            
            try:
                send_automation_email(automation_response['task_id'])
                email_sent = True
            except Exception as e:
                email_error = str(e)
            
            return JsonResponse({
                'success': True,
                'message': 'Automation task started successfully!',
                'results': automation_response,
                'email_sent': email_sent,
                'email_error': email_error,
                'timestamp': '2025-09-20 10:30:00'
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Failed to start automation task: {str(e)}',
                'timestamp': '2025-09-20 10:30:00'
            })
    
    # GET request - load activity details
    activity_data = get_scripting_activity_details()
    
    context = {
        'activity': activity_data,
        'exercise_number': 2,
        'exercise_type': 'Scripting'
    }
    
    return render(request, 'scripting_exercise2.html', context)


def get_scripting_activity_details():
    """
    Fetch activity details for Scripting Exercise 2.
    In a real scenario, this would call an external API.
    """
    try:
        # Simulate API call to /api/scripting-exercise2/automation
        # In practice, you would make a real API call here
        response_data = {
            'title': 'Automation Script Development',
            'description': 'Build automation scripts to streamline repetitive development tasks and improve workflow efficiency.',
            'instructions': [
                'Analyze repetitive development tasks in your workflow',
                'Design automation scripts using Python or shell scripting',
                'Implement file processing and data manipulation automation',
                'Create task scheduling and monitoring systems',
                'Test automation scripts with various scenarios',
                'Document and deploy your automation solutions'
            ],
            'difficulty': 'Advanced',
            'estimated_time': '2-3 hours',
            'tools_required': ['Python', 'Shell Scripting', 'Cron/Task Scheduler', 'File Systems'],
            'learning_outcomes': [
                'Master scripting fundamentals for automation',
                'Understand task scheduling and monitoring',
                'Learn file processing and data manipulation',
                'Develop workflow optimization strategies'
            ]
        }
        
        return response_data
        
    except Exception as e:
        # Fallback data if API call fails
        return {
            'title': 'Automation Script Development',
            'description': 'Build automation scripts to streamline repetitive development tasks.',
            'instructions': ['Design and implement automation solutions'],
            'difficulty': 'Advanced',
            'estimated_time': '2-3 hours',
            'tools_required': ['Python', 'Shell Scripting'],
            'learning_outcomes': ['Master automation scripting']
        }


def start_automation_task():
    """
    Simulate starting an automation task.
    In practice, this would call an external API endpoint.
    """
    try:
        # Simulate API call to /api/scripting-exercise2/automation/start
        # This would be a real API call in production
        simulation_results = {
            'task_id': 'AUTO_001_' + str(random.randint(1000, 9999)),
            'status': 'running',
            'progress': 0,
            'steps_completed': [
                'Environment validation completed',
                'Task dependencies verified',
                'Automation script initialized',
                'Starting file processing...'
            ],
            'logs': [
                '[10:30:01] INFO: Automation task initiated',
                '[10:30:02] INFO: Scanning target directory...',
                '[10:30:03] INFO: Found 47 files to process',
                '[10:30:04] INFO: Starting batch automation...',
                '[10:30:05] SUCCESS: First batch completed (12/47 files)'
            ],
            'estimated_completion': '15 minutes'
        }
        
        return simulation_results
        
    except Exception as e:
        raise Exception(f"Automation task failed to start: {str(e)}")


def send_automation_email(task_id):
    """
    Send email notification when automation task is completed.
    
    Args:
        task_id (str): The automation task ID
    """
    try:
        subject = "Automation Task Completed"
        message = f"""
Dear User,

Your Scripting Exercise 2 – Automation task has been completed successfully.

Task Details:
- Task ID: {task_id}
- Status: Completed
- Completion Time: September 20, 2025 10:30:00

The automation script has finished processing all files and the results are now available in your dashboard.

Best regards,
Learning Platform Team
        """.strip()
        
        from_email = settings.EMAIL_HOST_USER
        recipient_list = [settings.AUTOMATION_NOTIFICATION_EMAIL]
        
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=False,
        )
        
    except Exception as e:
        raise Exception(f"Failed to send email notification: {str(e)}")


def qrcode_activity(request):
    """
    QRCode and Google Authenticator Activity view.
    Handles QR code generation, TOTP secret management, and code verification.
    """
    context = {
        'success': None,
        'error': None,
        'qr_code_data': None,
        'secret_key': None,
        'entered_code': ''
    }
    
    # Generate or retrieve TOTP secret
    secret_key = request.session.get('totp_secret')
    if not secret_key:
        secret_key = pyotp.random_base32()
        request.session['totp_secret'] = secret_key
    
    # Generate QR code
    totp_uri = pyotp.totp.TOTP(secret_key).provisioning_uri(
        name='user@learningplatform.com',
        issuer_name='Learning Platform'
    )
    
    qr_code_data = generate_qr_code(totp_uri)
    context['qr_code_data'] = qr_code_data
    context['secret_key'] = secret_key
    
    if request.method == 'POST':
        entered_code = request.POST.get('totp_code', '').strip()
        context['entered_code'] = entered_code
        
        if not entered_code:
            context['error'] = 'Please enter a 6-digit code from your authenticator app.'
        elif len(entered_code) != 6 or not entered_code.isdigit():
            context['error'] = 'Code must be exactly 6 digits.'
        else:
            # Verify TOTP code
            totp = pyotp.TOTP(secret_key)
            if totp.verify(entered_code, valid_window=1):
                context['success'] = f'✅ Code {entered_code} verified successfully! Two-factor authentication is working.'
                context['entered_code'] = ''  # Clear the form on success
            else:
                context['error'] = f'❌ Invalid code {entered_code}. Please try again with a new code from your authenticator app.'
    
    return render(request, 'qrcode_activity.html', context)


def generate_qr_code(data):
    """
    Generate QR code image and return as base64 string for embedding in HTML.
    
    Args:
        data (str): The data to encode in the QR code
    
    Returns:
        str: Base64 encoded QR code image
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    # Create QR code image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64 for HTML embedding
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_str = base64.b64encode(buffer.getvalue()).decode()
    
    return f"data:image/png;base64,{img_str}"


def reset_totp_secret(request):
    """
    Reset TOTP secret and generate new QR code.
    Used when user wants to start over with a new secret.
    """
    if 'totp_secret' in request.session:
        del request.session['totp_secret']
    
    return JsonResponse({'success': True, 'message': 'Secret reset successfully'})


# ===== SECURITY PROGRAMMING VIEWS =====

def security_register(request):
    """
    Registration page for Application Security Programming exercise.
    """
    context = {
        'success': None,
        'error': None,
        'username': '',
        'password_requirements': {
            'length': False,
            'letter': False,
            'number': False,
            'special': False
        }
    }
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        
        context['username'] = username
        
        # Validate username
        if not username:
            context['error'] = 'Username is required.'
        elif len(username) < 6:
            context['error'] = 'Username must be at least 6 characters long.'
        elif SecurityUser.objects.filter(username=username).exists():
            context['error'] = 'Username already exists. Please choose a different one.'
        
        # Validate password
        elif not password:
            context['error'] = 'Password is required.'
        elif len(password) < 8:
            context['error'] = 'Password must be at least 8 characters long.'
        elif not re.search(r'[A-Za-z]', password):
            context['error'] = 'Password must contain at least one letter.'
        elif not re.search(r'\d', password):
            context['error'] = 'Password must contain at least one number.'
        elif not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            context['error'] = 'Password must contain at least one special character.'
        elif password != confirm_password:
            context['error'] = 'Passwords do not match.'
        
        else:
            try:
                # Create new user
                user = SecurityUser(username=username)
                user.set_password(password)
                user.save()
                
                context['success'] = f'Account created successfully for {username}! You can now login.'
                context['username'] = ''  # Clear form
                
            except Exception as e:
                context['error'] = f'Error creating account: {str(e)}'
        
        # Update password requirements for display
        if password:
            context['password_requirements'] = {
                'length': len(password) >= 8,
                'letter': bool(re.search(r'[A-Za-z]', password)),
                'number': bool(re.search(r'\d', password)),
                'special': bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
            }
    
    return render(request, 'security/register.html', context)


def security_login(request):
    """
    Login page for Application Security Programming exercise.
    """
    context = {
        'success': None,
        'error': None,
        'username': '',
        'locked_message': None
    }
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        
        context['username'] = username
        
        if not username or not password:
            context['error'] = 'Both username and password are required.'
        else:
            try:
                user = SecurityUser.objects.get(username=username)
                
                # Check if account is locked
                if user.is_account_locked():
                    remaining_time = (user.locked_until - timezone.now()).total_seconds() / 60
                    context['locked_message'] = f'Account is locked due to multiple failed attempts. Try again in {remaining_time:.1f} minutes.'
                    context['error'] = 'Account temporarily locked.'
                
                elif user.check_password(password):
                    # Successful login
                    user.reset_failed_attempts()
                    
                    # Store user in session
                    request.session['security_user_id'] = user.id
                    request.session['security_username'] = user.username
                    
                    return redirect('security_cipher')
                
                else:
                    # Failed login
                    user.increment_failed_attempts()
                    remaining_attempts = 3 - user.failed_attempts
                    
                    if user.is_locked:
                        context['locked_message'] = 'Account locked due to multiple failed attempts. Try again in 15 minutes.'
                        context['error'] = 'Account locked.'
                    else:
                        context['error'] = f'Invalid password. {remaining_attempts} attempts remaining.'
            
            except SecurityUser.DoesNotExist:
                context['error'] = 'Username not found. Please register first.'
    
    return render(request, 'security/login.html', context)


def security_cipher(request):
    """
    Cipher activity page - only accessible after login.
    """
    # Check if user is logged in
    if 'security_user_id' not in request.session:
        messages.error(request, 'Please login to access the cipher activity.')
        return redirect('security_login')
    
    try:
        user = SecurityUser.objects.get(id=request.session['security_user_id'])
    except SecurityUser.DoesNotExist:
        messages.error(request, 'Invalid session. Please login again.')
        return redirect('security_login')
    
    context = {
        'user': user,
        'success': None,
        'error': None,
        'result': None,
        'cipher_choices': [
            ('atbash', 'Atbash Cipher'),
            ('caesar', 'Caesar Cipher'),
            ('vigenere', 'Vigenère Cipher'),
        ],
        'operation_choices': [
            ('encrypt', 'Encrypt'),
            ('decrypt', 'Decrypt'),
        ],
        'recent_operations': CipherOperation.objects.filter(user=user)[:5],
        'form_data': {
            'cipher_type': '',
            'operation': '',
            'text': '',
            'key': ''
        }
    }
    
    if request.method == 'POST':
        cipher_type = request.POST.get('cipher_type')
        operation = request.POST.get('operation')
        text = request.POST.get('text', '').strip()
        key = request.POST.get('key', '').strip()
        
        # Store form data for redisplay
        context['form_data'] = {
            'cipher_type': cipher_type,
            'operation': operation,
            'text': text,
            'key': key
        }
        
        # Validate input
        if not all([cipher_type, operation, text]):
            context['error'] = 'Please fill in all required fields.'
        elif cipher_type in ['caesar'] and not key:
            context['error'] = 'Caesar cipher requires a shift value.'
        elif cipher_type in ['vigenere'] and not key:
            context['error'] = 'Vigenère cipher requires a key.'
        elif cipher_type == 'caesar' and not key.isdigit():
            context['error'] = 'Caesar shift must be a number.'
        else:
            try:
                # Perform cipher operation
                if cipher_type == 'atbash':
                    result = atbash_cipher(text)
                elif cipher_type == 'caesar':
                    shift = int(key)
                    if operation == 'decrypt':
                        shift = -shift
                    result = caesar_cipher(text, shift)
                elif cipher_type == 'vigenere':
                    result = vigenere_cipher(text, key, operation == 'encrypt')
                
                # Save operation to database
                cipher_op = CipherOperation(
                    user=user,
                    cipher_type=cipher_type,
                    operation=operation,
                    input_text=text,
                    output_text=result,
                    key_value=key
                )
                cipher_op.save()
                
                context['result'] = {
                    'cipher_type': cipher_type,
                    'operation': operation,
                    'input_text': text,
                    'output_text': result,
                    'key_value': key
                }
                context['success'] = f'{cipher_type.title()} {operation} completed successfully!'
                
                # Update recent operations
                context['recent_operations'] = CipherOperation.objects.filter(user=user)[:5]
                
                # Clear form
                context['form_data'] = {
                    'cipher_type': '',
                    'operation': '',
                    'text': '',
                    'key': ''
                }
                
            except Exception as e:
                context['error'] = f'Error performing cipher operation: {str(e)}'
    
    return render(request, 'security/cipher.html', context)


def security_logout(request):
    """
    Logout from security session.
    """
    if 'security_user_id' in request.session:
        del request.session['security_user_id']
    if 'security_username' in request.session:
        del request.session['security_username']
    
    messages.success(request, 'You have been logged out successfully.')
    return redirect('security_login')


# ===== CIPHER IMPLEMENTATIONS =====

def atbash_cipher(text):
    """
    Atbash cipher implementation.
    Maps A->Z, B->Y, C->X, etc.
    """
    result = ""
    for char in text:
        if char.isalpha():
            if char.isupper():
                result += chr(ord('Z') - (ord(char) - ord('A')))
            else:
                result += chr(ord('z') - (ord(char) - ord('a')))
        else:
            result += char
    return result


def caesar_cipher(text, shift):
    """
    Caesar cipher implementation.
    Shifts each letter by the specified amount.
    """
    result = ""
    for char in text:
        if char.isalpha():
            ascii_offset = ord('A') if char.isupper() else ord('a')
            shifted = (ord(char) - ascii_offset + shift) % 26
            result += chr(shifted + ascii_offset)
        else:
            result += char
    return result


def vigenere_cipher(text, key, encrypt=True):
    """
    Vigenère cipher implementation.
    Uses a key to shift letters by different amounts.
    """
    result = ""
    key = key.upper()
    key_index = 0
    
    for char in text:
        if char.isalpha():
            # Get the shift value from the key
            shift = ord(key[key_index % len(key)]) - ord('A')
            if not encrypt:
                shift = -shift
            
            if char.isupper():
                shifted = (ord(char) - ord('A') + shift) % 26
                result += chr(shifted + ord('A'))
            else:
                shifted = (ord(char) - ord('a') + shift) % 26
                result += chr(shifted + ord('a'))
            
            key_index += 1
        else:
            result += char
    
    return result


def joke_encrypt_qrcode(request):
    """
    JokeAPI + Encrypt + QRCode activity view.
    Fetches a joke from JokeAPI, encrypts it using three ciphers, 
    and generates QR codes for each encrypted version.
    """
    context = {
        'error': None,
        'joke_data': None,
        'encrypted_jokes': {},
        'qr_codes': {}
    }
    
    try:
        # Fetch joke from JokeAPI
        joke_response = requests.get(
            'https://v2.jokeapi.dev/joke/Any?safe-mode',
            timeout=10
        )
        joke_response.raise_for_status()
        joke_data = joke_response.json()
        
        # Extract joke text based on joke type
        if joke_data.get('type') == 'single':
            joke_text = joke_data.get('joke', '')
        elif joke_data.get('type') == 'twopart':
            setup = joke_data.get('setup', '')
            delivery = joke_data.get('delivery', '')
            joke_text = f"{setup} {delivery}"
        else:
            joke_text = "Could not parse joke from API response."
        
        context['joke_data'] = {
            'original': joke_text,
            'category': joke_data.get('category', 'Unknown'),
            'type': joke_data.get('type', 'Unknown'),
            'setup': joke_data.get('setup', ''),
            'delivery': joke_data.get('delivery', '')
        }
        
        # Encrypt joke using different ciphers
        encrypted_jokes = {}
        
        # 1. Atbash cipher
        encrypted_jokes['atbash'] = {
            'name': 'Atbash Cipher',
            'description': 'Letter reversal: A↔Z, B↔Y, C↔X, etc.',
            'encrypted_text': atbash_cipher(joke_text),
            'method': 'Atbash'
        }
        
        # 2. Caesar cipher with shift 3
        encrypted_jokes['caesar'] = {
            'name': 'Caesar Cipher',
            'description': 'Shift each letter by 3 positions',
            'encrypted_text': caesar_cipher(joke_text, 3),
            'method': 'Caesar (Shift 3)'
        }
        
        # 3. Vigenère cipher with keyword 'KEY'
        encrypted_jokes['vigenere'] = {
            'name': 'Vigenère Cipher',
            'description': 'Keyword-based encryption using "KEY"',
            'encrypted_text': vigenere_cipher(joke_text, 'KEY', encrypt=True),
            'method': 'Vigenère (KEY)'
        }
        
        context['encrypted_jokes'] = encrypted_jokes
        
        # Generate QR codes for each encrypted version
        qr_codes = {}
        
        for cipher_name, cipher_data in encrypted_jokes.items():
            # Create QR code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(cipher_data['encrypted_text'])
            qr.make(fit=True)
            
            # Create QR code image
            qr_img = qr.make_image(fill_color="black", back_color="white")
            
            # Convert to base64 for template display
            buffer = BytesIO()
            qr_img.save(buffer, format='PNG')
            qr_img_str = base64.b64encode(buffer.getvalue()).decode()
            
            qr_codes[cipher_name] = {
                'image_data': qr_img_str,
                'text': cipher_data['encrypted_text'][:50] + ('...' if len(cipher_data['encrypted_text']) > 50 else '')
            }
        
        context['qr_codes'] = qr_codes
        
    except requests.exceptions.RequestException as e:
        context['error'] = f"Failed to fetch joke from API: {str(e)}"
    except Exception as e:
        context['error'] = f"An error occurred: {str(e)}"
    
    return render(request, 'joke_encrypt_qrcode.html', context)


@login_required
def api_programming_exercise(request):
    """
    API Programming Exercise view that demonstrates various API integration patterns,
    error handling, and data processing techniques.
    
    This exercise showcases:
    - Multiple API calls (GitHub, Google Books, Quotes)
    - Proper error handling and logging
    - Data aggregation and processing
    - User authentication and session management
    """
    context = {
        'loading': False,
        'results': None,
        'error': None,
        'form_data': {},
        'exercise_info': {
            'total_apis': 3,
            'api_sources': ['GitHub Repository API', 'Google Books API', 'Quotable API'],
            'concepts_demonstrated': [
                'RESTful API Integration',
                'Error Handling & Timeouts', 
                'Data Transformation',
                'Response Caching',
                'Authentication Headers',
                'Rate Limiting Awareness'
            ]
        }
    }
    
    if request.method == 'POST':
        from .services import api_exercise_service
        import logging
        
        logger = logging.getLogger(__name__)
        context['loading'] = True
        
        # Get form data
        book_query = request.POST.get('book_query', 'Django REST Framework').strip()
        context['form_data']['book_query'] = book_query
        
        # Validate input
        if not book_query:
            context['error'] = "Please provide a search query for books."
            context['loading'] = False
            return render(request, 'api_programming_exercise.html', context)
        
        if len(book_query) > 100:
            context['error'] = "Search query is too long. Please limit to 100 characters."
            context['loading'] = False
            return render(request, 'api_programming_exercise.html', context)
        
        try:
            # Log the API exercise attempt
            logger.info(f"User {request.user.username} started API programming exercise with query: {book_query}")
            
            # Run comprehensive API exercise
            results = api_exercise_service.run_comprehensive_api_exercise(book_query)
            
            # Check if exercise was successful
            if not results['success']:
                if results['errors']:
                    error_messages = []
                    for api, error in results['errors'].items():
                        error_messages.append(f"{api.title()} API: {error}")
                    context['error'] = "Some API calls failed: " + "; ".join(error_messages)
                else:
                    context['error'] = "The API exercise completed with some issues."
            
            context['results'] = results
            context['loading'] = False
            
            # Log successful completion
            success_rate = results.get('summary', {}).get('success_rate', 0)
            logger.info(f"API exercise completed for {request.user.username} with {success_rate}% success rate")
            
        except Exception as e:
            error_msg = f"Unexpected error during API exercise: {str(e)}"
            context['error'] = error_msg
            context['loading'] = False
            logger.error(f"API exercise error for user {request.user.username}: {error_msg}")
    
    return render(request, 'api_programming_exercise.html', context)