# MatTech - Project Validation Script
# Run this to verify all components are in place

import os
from pathlib import Path

def check_structure():
    """Verify project structure is complete"""
    
    base_path = Path(__file__).parent
    
    # Required directories
    required_dirs = [
        'apps/core',
        'apps/tenants',
        'apps/business',
        'apps/users',
        'apps/themes',
        'apps/components',
        'apps/pages',
        'apps/media_library',
        'apps/showcase',
        'apps/forms_builder',
        'apps/api',
        'config/settings',
        'templates/showcase',
        'templates/themes/modern_business',
        'templates/themes/modern_business/sections',
        'static/css',
        'static/js',
        'media/uploads',
        'logs',
    ]
    
    # Required files
    required_files = [
        'manage.py',
        'config/settings/base.py',
        'config/settings/development.py',
        'config/settings/production.py',
        'config/urls.py',
        'config/urls_public.py',
        'config/urls_tenant.py',
        'apps/tenants/middleware.py',
        'apps/business/models.py',
        'apps/users/models.py',
        'apps/themes/models.py',
        'apps/components/models.py',
        'apps/pages/models.py',
        'requirements/base.txt',
        'requirements/development.txt',
        'requirements/production.txt',
        '.env',
        'Dockerfile',
        'docker-compose.yml',
        'setup.ps1',
    ]
    
    print("=" * 60)
    print("MatTech Project Structure Validation")
    print("=" * 60)
    
    # Check directories
    print("\n📁 Checking directories...")
    missing_dirs = []
    for dir_path in required_dirs:
        full_path = base_path / dir_path
        if full_path.exists():
            print(f"  ✅ {dir_path}")
        else:
            print(f"  ❌ {dir_path}")
            missing_dirs.append(dir_path)
    
    # Check files
    print("\n📄 Checking critical files...")
    missing_files = []
    for file_path in required_files:
        full_path = base_path / file_path
        if full_path.exists():
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path}")
            missing_files.append(file_path)
    
    # Summary
    print("\n" + "=" * 60)
    if not missing_dirs and not missing_files:
        print("✅ All components verified successfully!")
        print("\n🚀 Next steps:")
        print("  1. Run: .\\setup.ps1 (automatic setup)")
        print("  2. Or follow SETUP_INSTRUCTIONS.md for manual setup")
        print("  3. Create database and run migrations")
        print("  4. Create superuser")
        print("  5. Access http://localhost:8000")
    else:
        print("⚠️  Some components are missing:")
        if missing_dirs:
            print(f"\n  Missing directories ({len(missing_dirs)}):")
            for d in missing_dirs:
                print(f"    - {d}")
        if missing_files:
            print(f"\n  Missing files ({len(missing_files)}):")
            for f in missing_files:
                print(f"    - {f}")
    print("=" * 60)

if __name__ == '__main__':
    check_structure()
