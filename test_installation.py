#!/usr/bin/env python3

import sys
import importlib

def test_imports():
    """Test that all required packages can be imported"""
    packages = [
        'llvmlite', 'numpy', 'scipy', 'networkx', 
        'qiskit', 'pytest', 'black', 'mypy'
    ]
    
    print("Testing package imports...")
    for package in packages:
        try:
            importlib.import_module(package)
            print(f"✓ {package} imported successfully")
        except ImportError as e:
            print(f"✗ Failed to import {package}: {e}")
            return False
    
    print("\nAll packages imported successfully!")
    return True

def test_llvmlite():
    """Test that llvmlite is working"""
    try:
        from llvmlite import ir
        print("✓ llvmlite IR module works")
        return True
    except Exception as e:
        print(f"✗ llvmlite test failed: {e}")
        return False

def test_qiskit():
    """Test that Qiskit is working"""
    try:
        from qiskit import QuantumCircuit
        qc = QuantumCircuit(2)
        qc.h(0)
        qc.cx(0, 1)
        print("✓ Qiskit quantum circuit creation works")
        return True
    except Exception as e:
        print(f"✗ Qiskit test failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing Quantum LLVM Compiler Installation")
    print("=" * 50)
    
    success = True
    success &= test_imports()
    success &= test_llvmlite()
    success &= test_qiskit()
    
    print("\n" + "=" * 50)
    if success:
        print("✓ All tests passed! Installation is successful.")
        sys.exit(0)
    else:
        print("✗ Some tests failed. Please check the installation.")
        sys.exit(1)