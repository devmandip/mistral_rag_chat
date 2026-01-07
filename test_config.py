#!/usr/bin/env python3
"""
Test script to verify configuration paths
"""
import sys
import os

# Add backend to path
sys.path.append('./backend')

from app.config import settings

def test_paths():
    print("Testing configuration paths...")
    print(f"Current working directory: {os.getcwd()}")
    print(f"Documents path setting: {settings.documents_path}")
    print(f"Resolved documents path: {os.path.abspath(settings.documents_path)}")
    print(f"Documents directory exists: {os.path.exists(settings.documents_path)}")

    print(f"Vector store path setting: {settings.vector_store_path}")
    print(f"Resolved vector store path: {os.path.abspath(settings.vector_store_path)}")
    print(f"Vector store directory exists: {os.path.exists(settings.vector_store_path)}")

    # Test creating directories
    try:
        os.makedirs(settings.documents_path, exist_ok=True)
        print("✓ Successfully created documents directory")
    except Exception as e:
        print(f"✗ Failed to create documents directory: {e}")

    try:
        os.makedirs(settings.vector_store_path, exist_ok=True)
        print("✓ Successfully created vector store directory")
    except Exception as e:
        print(f"✗ Failed to create vector store directory: {e}")

if __name__ == "__main__":
    test_paths()
