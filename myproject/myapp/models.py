from django.db import models
from django.utils import timezone
import bcrypt
import secrets

class SecurityUser(models.Model):
    """
    Custom user model for Application Security Programming exercise.
    Implements secure password hashing with bcrypt and account locking.
    """
    username = models.CharField(max_length=150, unique=True)
    password_hash = models.CharField(max_length=255)  # bcrypt hash
    salt = models.CharField(max_length=64)  # Salt for additional security
    failed_attempts = models.IntegerField(default=0)
    is_locked = models.BooleanField(default=False)
    locked_until = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'security_users'
        verbose_name = 'Security User'
        verbose_name_plural = 'Security Users'
    
    def __str__(self):
        return self.username
    
    def set_password(self, password):
        """
        Hash password with bcrypt and store with salt.
        """
        # Generate a random salt
        self.salt = secrets.token_hex(32)
        
        # Combine password with salt
        salted_password = (password + self.salt).encode('utf-8')
        
        # Hash with bcrypt
        self.password_hash = bcrypt.hashpw(salted_password, bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        """
        Verify password against stored hash.
        """
        try:
            # Combine password with stored salt
            salted_password = (password + self.salt).encode('utf-8')
            
            # Check against stored hash
            return bcrypt.checkpw(salted_password, self.password_hash.encode('utf-8'))
        except Exception:
            return False
    
    def increment_failed_attempts(self):
        """
        Increment failed login attempts and lock account if necessary.
        """
        self.failed_attempts += 1
        
        if self.failed_attempts >= 3:
            self.is_locked = True
            # Lock for 15 minutes
            self.locked_until = timezone.now() + timezone.timedelta(minutes=15)
        
        self.save()
    
    def reset_failed_attempts(self):
        """
        Reset failed attempts after successful login.
        """
        self.failed_attempts = 0
        self.is_locked = False
        self.locked_until = None
        self.last_login = timezone.now()
        self.save()
    
    def is_account_locked(self):
        """
        Check if account is currently locked.
        """
        if not self.is_locked:
            return False
        
        if self.locked_until and timezone.now() > self.locked_until:
            # Lock period expired, unlock account
            self.is_locked = False
            self.locked_until = None
            self.failed_attempts = 0
            self.save()
            return False
        
        return True


class CipherOperation(models.Model):
    """
    Model to store cipher operations for learning purposes.
    """
    CIPHER_CHOICES = [
        ('atbash', 'Atbash Cipher'),
        ('caesar', 'Caesar Cipher'),
        ('vigenere', 'Vigenère Cipher'),
    ]
    
    OPERATION_CHOICES = [
        ('encrypt', 'Encrypt'),
        ('decrypt', 'Decrypt'),
    ]
    
    user = models.ForeignKey(SecurityUser, on_delete=models.CASCADE)
    cipher_type = models.CharField(max_length=20, choices=CIPHER_CHOICES)
    operation = models.CharField(max_length=10, choices=OPERATION_CHOICES)
    input_text = models.TextField()
    output_text = models.TextField()
    key_value = models.CharField(max_length=100, blank=True)  # For Caesar shift or Vigenère key
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'cipher_operations'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.cipher_type} - {self.operation}"