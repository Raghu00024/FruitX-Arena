#!/usr/bin/env python3
"""Test MediaPipe and game initialization."""

import sys
import traceback

def test_imports():
    """Test all critical imports."""
    print("=" * 60)
    print("MEDIAIPE AND GAME INITIALIZATION TEST")
    print("=" * 60)
    
    # Test MediaPipe
    try:
        import mediapipe as mp
        print("✓ MediaPipe imported successfully")
        print(f"  - mp.solutions available: {hasattr(mp, 'solutions')}")
        print(f"  - mp.solutions.hands available: {hasattr(mp.solutions, 'hands')}")
        print(f"  - Hands class available: {hasattr(mp.solutions.hands, 'Hands')}")
    except Exception as e:
        print(f"✗ MediaPipe import failed: {e}")
        traceback.print_exc()
        return False
    
    # Test HandTracker
    try:
        from webcam.hand_tracker import HandTracker
        print("✓ HandTracker imported successfully")
    except Exception as e:
        print(f"✗ HandTracker import failed: {e}")
        traceback.print_exc()
        return False
    
    # Test FruitXEngine
    try:
        from engine.game_engine import FruitXEngine
        print("✓ FruitXEngine imported successfully")
    except Exception as e:
        print(f"✗ FruitXEngine import failed: {e}")
        traceback.print_exc()
        return False
    
    # Test database
    try:
        from auth.database import DatabaseManager
        print("✓ DatabaseManager imported successfully")
    except Exception as e:
        print(f"✗ DatabaseManager import failed: {e}")
        traceback.print_exc()
        return False
    
    # Test screens
    try:
        from ui.screens.screen_manager import (
            IntroScreen,
            LoginScreen,
            SignupScreen,
            DashboardScreen,
        )
        print("✓ All UI screens imported successfully")
    except Exception as e:
        print(f"✗ UI screens import failed: {e}")
        traceback.print_exc()
        return False
    
    print()
    print("=" * 60)
    print("ALL TESTS PASSED!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
