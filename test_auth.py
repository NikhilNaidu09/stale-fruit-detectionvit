#!/usr/bin/env python
"""
Test script for authentication system
Tests: Signup, Login with email, Login with username, Password validation
"""

import os
import sys
from database import create_table, register_user, verify_user

def test_authentication():
    print("=" * 60)
    print("AUTHENTICATION SYSTEM TEST")
    print("=" * 60)
    
    # Clean up old database
    if os.path.exists('history.db'):
        os.remove('history.db')
        print("✓ Old database removed")
    
    # Create tables
    create_table()
    print("✓ Database tables created\n")
    
    # Test 1: Register users
    print("TEST 1: User Registration")
    print("-" * 60)
    
    test_users = [
        ("john@example.com", "john_doe", "SecurePass123"),
        ("alice@example.com", "alice", "Password456"),
        ("bob@example.com", "bobby", "MyPassword789"),
    ]
    
    for email, username, password in test_users:
        success, msg = register_user(email, username, password)
        status = "✓" if success else "✗"
        print(f"{status} {username}: {msg}")
    
    print()
    
    # Test 2: Duplicate email
    print("TEST 2: Prevent Duplicate Credentials")
    print("-" * 60)
    
    success, msg = register_user("john@example.com", "different_user", "password123")
    status = "✓" if not success else "✗"
    print(f"{status} Duplicate email rejected: {msg}")
    
    success, msg = register_user("new@example.com", "john_doe", "password123")
    status = "✓" if not success else "✗"
    print(f"{status} Duplicate username rejected: {msg}")
    
    print()
    
    # Test 3: Login with email
    print("TEST 3: Login with Email")
    print("-" * 60)
    
    success, user = verify_user("john@example.com", "SecurePass123")
    if success:
        print(f"✓ Login success with email: john@example.com")
        print(f"  └─ Username: {user['username']}")
    else:
        print("✗ Login failed with email")
    
    print()
    
    # Test 4: Login with username
    print("TEST 4: Login with Username")
    print("-" * 60)
    
    success, user = verify_user("alice", "Password456")
    if success:
        print(f"✓ Login success with username: alice")
        print(f"  └─ Email: {user['email']}")
    else:
        print("✗ Login failed with username")
    
    print()
    
    # Test 5: Wrong password
    print("TEST 5: Password Validation")
    print("-" * 60)
    
    success, user = verify_user("bob", "WrongPassword")
    if not success:
        print("✓ Wrong password correctly rejected")
    else:
        print("✗ Wrong password was accepted (SECURITY ISSUE!)")
    
    print()
    
    # Test 6: Non-existent user
    print("TEST 6: Non-existent User")
    print("-" * 60)
    
    success, user = verify_user("nonexistent@example.com", "anypassword")
    if not success:
        print("✓ Non-existent user correctly rejected")
    else:
        print("✗ Non-existent user was accepted (SECURITY ISSUE!)")
    
    print()
    print("=" * 60)
    print("ALL TESTS COMPLETED!")
    print("=" * 60)

if __name__ == "__main__":
    test_authentication()
