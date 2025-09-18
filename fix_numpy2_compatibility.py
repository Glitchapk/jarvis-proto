#!/usr/bin/env python3
"""
Fix NumPy 2.0 compatibility issues in AI Core modules
This script fixes the 'np.float_' deprecation issues.
"""

import os
import glob
import re

def fix_numpy_float_deprecation(file_path):
    """Fix np.float_ deprecation in a Python file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Track changes
        changes_made = False
        original_content = content
        
        # Replace np.float_ with np.float64
        if 'np.float_' in content:
            content = content.replace('np.float_', 'np.float64')
            changes_made = True
            print(f"  Fixed np.float_ -> np.float64")
        
        # Replace numpy.float_ with numpy.float64
        if 'numpy.float_' in content:
            content = content.replace('numpy.float_', 'numpy.float64')
            changes_made = True
            print(f"  Fixed numpy.float_ -> numpy.float64")
        
        # Replace np.int_ with np.int64
        if 'np.int_' in content:
            content = content.replace('np.int_', 'np.int64')
            changes_made = True
            print(f"  Fixed np.int_ -> np.int64")
        
        # Replace numpy.int_ with numpy.int64
        if 'numpy.int_' in content:
            content = content.replace('numpy.int_', 'numpy.int64')
            changes_made = True
            print(f"  Fixed numpy.int_ -> numpy.int64")
        
        # Replace np.complex_ with np.complex128
        if 'np.complex_' in content:
            content = content.replace('np.complex_', 'np.complex128')
            changes_made = True
            print(f"  Fixed np.complex_ -> np.complex128")
        
        # Replace np.bool_ with np.bool_
        if 'np.bool_' in content and 'np.bool_(' not in content:
            # This one is more complex, need to be careful
            content = re.sub(r'np\.bool_(?!\()', 'np.bool_', content)
        
        if changes_made:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        
        return False
        
    except Exception as e:
        print(f"  Error processing {file_path}: {e}")
        return False

def main():
    print("=" * 60)
    print("JARVIS AI AGENT - NumPy 2.0 Compatibility Fix")
    print("=" * 60)
    
    # Find all Python files in src directory
    python_files = []
    for root, dirs, files in os.walk('src'):
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    
    # Also check main files
    main_files = ['main.py', 'jarvis_gui.py', 'jarvis_web_gui.py']
    for file in main_files:
        if os.path.exists(file):
            python_files.append(file)
    
    print(f"\\nFound {len(python_files)} Python files to check")
    
    fixed_files = 0
    for file_path in python_files:
        print(f"\\nChecking: {file_path}")
        if fix_numpy_float_deprecation(file_path):
            print(f"  ✅ Fixed compatibility issues")
            fixed_files += 1
        else:
            print(f"  ✓ No issues found")
    
    print("\\n" + "=" * 60)
    print(f"COMPATIBILITY FIX COMPLETED")
    print(f"Files processed: {len(python_files)}")
    print(f"Files fixed: {fixed_files}")
    print("=" * 60)
    
    if fixed_files > 0:
        print("\\nRecommended next steps:")
        print("1. Test the web GUI: python jarvis_web_gui.py")
        print("2. Test individual components to ensure they work")
    
    return True

if __name__ == "__main__":
    main()