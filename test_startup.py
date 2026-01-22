#!/usr/bin/env python3
"""
Simple startup test script to identify issues
"""

import sys
import traceback

def test_imports():
    """Test basic imports"""
    print("🔍 Testing imports...")
    
    # Test basic packages
    try:
        import flask
        print("✅ Flask imported successfully")
    except Exception as e:
        print(f"❌ Flask import failed: {e}")
        return False
    
    try:
        import flask_cors
        print("✅ Flask-CORS imported successfully")
    except Exception as e:
        print(f"❌ Flask-CORS import failed: {e}")
        return False
    
    try:
        import sqlalchemy
        print("✅ SQLAlchemy imported successfully")
    except Exception as e:
        print(f"❌ SQLAlchemy import failed: {e}")
        return False
    
    return True

def test_modules():
    """Test module imports"""
    print("\n🔍 Testing module imports...")
    
    modules = [
        'modules.knowledge_base',
        'modules.database_manager', 
        'modules.content_retriever',
        'modules.teaching_flow',
        'modules.quiz_generator',
        'modules.model_paper_generator',
        'modules.notes_manager',
        'modules.short_notes_manager',
        'modules.interaction_logger',
        'modules.performance_analyzer',
        'modules.retrainer',
        'modules.text_processor'
    ]
    
    failed_modules = []
    
    for module_name in modules:
        try:
            __import__(module_name)
            print(f"✅ {module_name} - OK")
        except Exception as e:
            print(f"❌ {module_name} - FAILED: {e}")
            failed_modules.append((module_name, str(e)))
    
    return failed_modules

def test_knowledge_base():
    """Test knowledge base loading"""
    print("\n🔍 Testing knowledge base...")
    
    try:
        from modules.knowledge_base import KnowledgeBase
        kb = KnowledgeBase()
        print("✅ KnowledgeBase initialized")
        
        # Test basic functionality
        grades = kb.get_grades_available()
        print(f"📚 Available grades: {len(grades)}")
        
        if grades:
            print(f"   - {grades[:3]}")
        
        return True
    except Exception as e:
        print(f"❌ KnowledgeBase failed: {e}")
        traceback.print_exc()
        return False

def test_database():
    """Test database setup"""
    print("\n🔍 Testing database...")
    
    try:
        from modules.database_manager import DatabaseManager
        db = DatabaseManager()
        print("✅ DatabaseManager initialized")
        return True
    except Exception as e:
        print(f"❌ DatabaseManager failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    print("🚀 Starting System Diagnostic...")
    print("=" * 50)
    
    # Add current directory to path
    sys.path.insert(0, '.')
    
    # Test imports
    if not test_imports():
        print("\n❌ Basic imports failed. Cannot continue.")
        return 1
    
    # Test modules
    failed_modules = test_modules()
    if failed_modules:
        print(f"\n⚠️  {len(failed_modules)} modules failed to import")
    
    # Test knowledge base
    if not test_knowledge_base():
        print("\n⚠️  Knowledge base issues detected")
    
    # Test database
    if not test_database():
        print("\n⚠️  Database issues detected")
    
    print("\n" + "=" * 50)
    print("📋 DIAGNOSTIC SUMMARY")
    print("=" * 50)
    
    if not failed_modules:
        print("✅ All modules imported successfully")
    else:
        print(f"❌ {len(failed_modules)} module(s) failed:")
        for module, error in failed_modules:
            print(f"   - {module}: {error}")
    
    print("\n🔧 Next steps:")
    if failed_modules:
        print("1. Fix module import errors first")
    print("2. Test Flask server startup")
    print("3. Verify frontend files")
    
    return 0 if not failed_modules else 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)