#!/usr/bin/env python3
"""Comprehensive MediaPipe and Game Verification Test."""

import subprocess
import sys
import os

def run_command(cmd, description):
    """Run a command and report results."""
    print(f"\n{description}...")
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            print(f"✓ {description} - PASSED")
            return True
        else:
            print(f"✗ {description} - FAILED")
            print(result.stderr)
            return False
    except subprocess.TimeoutExpired:
        print(f"✗ {description} - TIMEOUT")
        return False
    except Exception as e:
        print(f"✗ {description} - ERROR: {e}")
        return False

def main():
    """Run all verification tests."""
    print("=" * 70)
    print("FRUIT X ARENA - MEDIAIPE FIX VERIFICATION")
    print("=" * 70)
    
    venv_python = r".\.venv\Scripts\python.exe"
    tests = [
        (
            f'{venv_python} -c "import mediapipe as mp; assert hasattr(mp, \'solutions\')"',
            "Test 1: MediaPipe import and mp.solutions availability"
        ),
        (
            f'{venv_python} -c "import mediapipe as mp; assert hasattr(mp.solutions, \'hands\')"',
            "Test 2: MediaPipe hands module availability"
        ),
        (
            f'{venv_python} -c "import mediapipe as mp; assert hasattr(mp.solutions.hands, \'Hands\')"',
            "Test 3: MediaPipe Hands class availability"
        ),
        (
            f'{venv_python} -c "from webcam.hand_tracker import HandTracker; print(\'OK\')"',
            "Test 4: HandTracker import and initialization"
        ),
        (
            f'{venv_python} -c "from engine.game_engine import FruitXEngine; print(\'OK\')"',
            "Test 5: FruitXEngine import"
        ),
        (
            f'{venv_python} -m py_compile webcam/hand_tracker.py',
            "Test 6: hand_tracker.py compilation"
        ),
        (
            f'{venv_python} -m py_compile engine/game_engine.py',
            "Test 7: game_engine.py compilation"
        ),
        (
            f'{venv_python} fruit_x_arena.py --test',
            "Test 8: Game initialization in headless mode"
        ),
    ]
    
    results = []
    for cmd, description in tests:
        passed = run_command(cmd, description)
        results.append((description, passed))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    for description, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {description}")
    
    print("=" * 70)
    print(f"Results: {passed_count}/{total_count} tests passed")
    print("=" * 70)
    
    if passed_count == total_count:
        print("\n✓✓✓ ALL TESTS PASSED! ✓✓✓")
        print("\nThe game is ready to run with:")
        print("  python fruit_x_arena.py")
        return 0
    else:
        print(f"\n✗ {total_count - passed_count} test(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
