"""
Diagnostic tool to check enrollment ID consistency across the system
Run this to verify your data integrity before taking attendance
"""

import pandas as pd
from pathlib import Path
import cv2
import config

def diagnose_system():
    """Check for enrollment ID type mismatches"""
    
    print("=" * 60)
    print("FACELOG AI - System Diagnostic Tool")
    print("=" * 60)
    print()
    
    issues_found = []
    
    # 1. Check StudentDetails.csv
    print("📋 Checking StudentDetails.csv...")
    try:
        df = pd.read_csv(config.STUDENT_DETAILS_FILE)
        print(f"   ✓ Found {len(df)} students")
        print(f"   Enrollment IDs: {df['Enrollment'].tolist()}")
        print(f"   Enrollment types: {[type(x).__name__ for x in df['Enrollment'].tolist()]}")
        
        # Check if all are integers
        if not all(isinstance(x, (int, float)) for x in df['Enrollment']):
            issues_found.append("StudentDetails.csv contains non-numeric enrollment IDs")
            print("   ⚠️  WARNING: Some enrollment IDs are not numeric!")
        else:
            print("   ✓ All enrollment IDs are numeric")
            
    except FileNotFoundError:
        issues_found.append("StudentDetails.csv not found")
        print("   ❌ File not found!")
    except Exception as e:
        issues_found.append(f"Error reading StudentDetails.csv: {e}")
        print(f"   ❌ Error: {e}")
    
    print()
    
    # 2. Check training images folder
    print("📁 Checking TrainingImage folder...")
    training_dir = Path(config.TRAINING_IMG_DIR)
    if training_dir.exists():
        image_files = list(training_dir.glob("*.jpg"))
        print(f"   ✓ Found {len(image_files)} training images")
        
        # Extract enrollment IDs from filenames
        enrollment_ids_from_files = set()
        for img in image_files[:5]:  # Show first 5
            # Assuming format: Name.EnrollmentID.SampleNumber.jpg
            parts = img.stem.split('.')
            if len(parts) >= 2:
                try:
                    enr_id = int(parts[1])
                    enrollment_ids_from_files.add(enr_id)
                    print(f"   Example: {img.name} -> Enrollment: {enr_id}")
                except ValueError:
                    print(f"   ⚠️  Cannot parse enrollment from: {img.name}")
        
        if enrollment_ids_from_files:
            print(f"   Unique enrollments in images: {sorted(enrollment_ids_from_files)}")
    else:
        issues_found.append("TrainingImage folder not found")
        print("   ❌ Folder not found!")
    
    print()
    
    # 3. Check trained model
    print("🧠 Checking trained model...")
    model_file = Path(config.TRAIN_LABEL_FILE)
    if model_file.exists():
        print(f"   ✓ Model exists: {model_file}")
        print(f"   Size: {model_file.stat().st_size / 1024:.2f} KB")
        
        # Try to load and check
        try:
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            recognizer.read(str(model_file))
            print("   ✓ Model loaded successfully")
            
            # Get label info if possible
            labels = recognizer.getLabels()
            if labels is not None and len(labels) > 0:
                print(f"   Trained labels: {sorted(set(labels))}")
            
        except Exception as e:
            issues_found.append(f"Cannot load model: {e}")
            print(f"   ❌ Error loading model: {e}")
    else:
        issues_found.append("Trained model not found - need to train!")
        print("   ❌ Model file not found! You need to train the model.")
    
    print()
    
    # 4. Cross-check consistency
    print("🔍 Cross-checking enrollment ID consistency...")
    try:
        df = pd.read_csv(config.STUDENT_DETAILS_FILE)
        csv_enrollments = set(df['Enrollment'].tolist())
        
        if training_dir.exists():
            image_files = list(training_dir.glob("*.jpg"))
            file_enrollments = set()
            for img in image_files:
                parts = img.stem.split('.')
                if len(parts) >= 2:
                    try:
                        file_enrollments.add(int(parts[1]))
                    except ValueError:
                        pass
            
            # Compare
            in_csv_not_files = csv_enrollments - file_enrollments
            in_files_not_csv = file_enrollments - csv_enrollments
            
            if in_csv_not_files:
                issues_found.append(f"Students in CSV but no training images: {in_csv_not_files}")
                print(f"   ⚠️  In CSV but missing training images: {in_csv_not_files}")
            
            if in_files_not_csv:
                issues_found.append(f"Training images but not in CSV: {in_files_not_csv}")
                print(f"   ⚠️  Training images exist but not in CSV: {in_files_not_csv}")
            
            if not in_csv_not_files and not in_files_not_csv:
                print("   ✓ All enrollments are consistent!")
                
    except Exception as e:
        print(f"   ⚠️  Could not perform cross-check: {e}")
    
    print()
    print("=" * 60)
    
    # Summary
    if issues_found:
        print("❌ ISSUES FOUND:")
        for i, issue in enumerate(issues_found, 1):
            print(f"   {i}. {issue}")
        print()
        print("RECOMMENDATIONS:")
        print("   1. Ensure all enrollment IDs are INTEGERS (not strings)")
        print("   2. Re-register any students with mismatched IDs")
        print("   3. Train the model after fixing issues")
        print("   4. Use numeric enrollment IDs only (e.g., 101, 102, not 'ABC123')")
    else:
        print("✅ ALL CHECKS PASSED!")
        print("   Your system is properly configured.")
        print("   You can now take attendance.")
    
    print("=" * 60)
    
    return len(issues_found) == 0


if __name__ == "__main__":
    success = diagnose_system()
    exit(0 if success else 1)