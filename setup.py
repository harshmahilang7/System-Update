#!/usr/bin/env python3
"""
Quick setup script for System Update Auto-Blogging System
"""

import os
import sys

def check_python():
    """Check Python version"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    print("✅ Python version OK")
    return True

def install_dependencies():
    """Install required packages"""
    print("\n📦 Installing dependencies...")
    try:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed")
        return True
    except Exception as e:
        print(f"❌ Install failed: {e}")
        return False

def create_env_file():
    """Create .env file from example"""
    if os.path.exists(".env"):
        print("\n✅ .env file already exists")
        return True

    if os.path.exists(".env.example"):
        with open(".env.example", "r") as f:
            content = f.read()
        with open(".env", "w") as f:
            f.write(content)
        print("\n✅ Created .env file from .env.example")
        print("   ⚠️  Please edit .env and add your WordPress credentials")
        return True

    print("\n⚠️  No .env.example found, skipping...")
    return True

def test_connection():
    """Test WordPress connection"""
    if not os.path.exists(".env"):
        print("\n⏭️  Skipping connection test (no .env file)")
        return True

    print("\n🔌 Testing WordPress connection...")
    try:
        from wordpress_publisher import WordPressPublisher
        from dotenv import load_dotenv
        load_dotenv()

        config = {
            "url": os.getenv("WP_URL", ""),
            "username": os.getenv("WP_USERNAME", ""),
            "application_password": os.getenv("WP_APP_PASSWORD", "")
        }

        publisher = WordPressPublisher(config)
        result = publisher.test_connection()

        if result['success']:
            print(f"   ✅ Connected as: {result['user']}")
            return True
        else:
            print(f"   ⚠️  Connection failed: {result['error']}")
            return False

    except Exception as e:
        print(f"   ⚠️  Could not test connection: {e}")
        return False

def main():
    print("="*50)
    print("  SYSTEM UPDATE BLOGGING SYSTEM")
    print("  Setup Wizard")
    print("="*50)

    checks = []
    checks.append(("Python Version", check_python()))
    checks.append(("Dependencies", install_dependencies()))
    checks.append(("Environment File", create_env_file()))

    print("\n" + "="*50)
    print("  Setup Summary")
    print("="*50)

    for name, result in checks:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")

    all_passed = all(r for _, r in checks)

    print("\n" + "="*50)
    if all_passed:
        print("  ✅ Setup complete!")
        print("  Run: python main.py")
    else:
        print("  ⚠️  Setup completed with issues")
        print("  Check errors above and retry")
    print("="*50)

if __name__ == "__main__":
    main()