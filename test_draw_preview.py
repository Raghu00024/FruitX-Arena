#!/usr/bin/env python3
"""Test pygame surface creation from numpy arrays (draw_preview)."""

import numpy as np
import pygame

def test_draw_preview():
    """Test pygame surface creation for hand tracker preview."""
    print("Testing pygame surface creation...")
    
    # Simulate a frame (height, width, 3) in RGB
    frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    target_size = (280, 180)
    
    try:
        # Resize
        import cv2
        frame = cv2.resize(frame, target_size)
        
        # Create pygame surface using surfarray (simpler approach)
        pygame_surface = pygame.surfarray.make_surface(
            np.transpose(frame, (1, 0, 2))
        )
        print(f"✓ pygame.surfarray.make_surface works")
        print(f"  - Surface size: {pygame_surface.get_size()}")
        print(f"  - Surface format: {pygame_surface.get_flags()}")
        
        return True
    except Exception as e:
        print(f"✗ Error creating pygame surface: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    import sys
    pygame.init()
    success = test_draw_preview()
    sys.exit(0 if success else 1)
