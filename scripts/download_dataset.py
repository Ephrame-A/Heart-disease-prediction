#!/usr/bin/env python3
"""
Download heart disease dataset from Kaggle or create synthetic data as fallback
"""

import os
import sys
import pandas as pd
import requests
from pathlib import Path
import zipfile
import tempfile
import subprocess

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / 'data' / 'raw'
TARGET_FILE = DATA_DIR / 'heart_disease_risk_dataset_earlymed.csv'

def try_kaggle_download():
    """
    Try to download the actual dataset from Kaggle using multiple methods
    """
    print("🔄 Attempting to download real dataset from Kaggle...")
    
    # Method 1: Try kagglehub
    try:
        print("   Trying kagglehub...")
        import kagglehub
        
        # Download the dataset
        path = kagglehub.dataset_download("mahatiratusher/heart-disease-risk-prediction-dataset")
        print(f"   Dataset downloaded to: {path}")
        
        # Find CSV files in the downloaded path
        import glob
        csv_files = glob.glob(os.path.join(path, "*.csv"))
        
        if csv_files:
            source_file = csv_files[0]  # Take the first CSV file
            print(f"   Found CSV: {source_file}")
            
            # Copy to our target location
            import shutil
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_file, TARGET_FILE)
            
            # Verify the data structure
            df = pd.read_csv(TARGET_FILE)
            print(f"   ✅ Successfully downloaded! Shape: {df.shape}")
            print(f"   Columns: {list(df.columns)}")
            return True
            
    except ImportError:
        print("   ❌ kagglehub not installed")
    except Exception as e:
        print(f"   ❌ kagglehub failed: {e}")
    
    # Method 2: Try kaggle API
    try:
        print("   Trying kaggle API...")
        
        # Try to install kaggle if not available
        try:
            import kaggle
        except ImportError:
            print("   Installing kaggle API...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "kaggle", "-q"])
            import kaggle
        
        from kaggle.api.kaggle_api_extended import KaggleApi
        
        # Initialize API
        api = KaggleApi()
        api.authenticate()
        
        # Download dataset
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        api.dataset_download_files(
            'mahatiratusher/heart-disease-risk-prediction-dataset',
            path=str(DATA_DIR),
            unzip=True
        )
        
        # Find the CSV file
        csv_files = list(DATA_DIR.glob("*.csv"))
        if csv_files:
            # Rename if necessary
            if csv_files[0] != TARGET_FILE:
                csv_files[0].rename(TARGET_FILE)
            
            df = pd.read_csv(TARGET_FILE)
            print(f"   ✅ Successfully downloaded via API! Shape: {df.shape}")
            return True
            
    except Exception as e:
        print(f"   ❌ Kaggle API failed: {e}")
    
    print("   ❌ Could not download from Kaggle")
    return False

def create_sample_dataset():
    """
    Create a sample heart disease dataset for testing purposes
    This mimics the structure expected by the training script
    """
    print("🔄 Creating synthetic heart disease dataset as fallback...")
    
    # Sample data structure based on your prediction form
    import numpy as np
    np.random.seed(42)  # For reproducible results
    
    # Generate 50000 sample rows for better training
    n_samples = 50000
    
    data = {
        'Age': np.random.randint(18, 100, n_samples),
        'Gender': np.random.choice([0, 1], n_samples),  # 0=Female, 1=Male
        'Chest_Pain': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
        'Shortness_of_Breath': np.random.choice([0, 1], n_samples, p=[0.6, 0.4]),
        'Fatigue': np.random.choice([0, 1], n_samples, p=[0.5, 0.5]),
        'Palpitations': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
        'Dizziness': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
        'Swelling': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
        'Pain_Arms_Jaw_Back': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
        'Cold_Sweats_Nausea': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
        'High_BP': np.random.choice([0, 1], n_samples, p=[0.6, 0.4]),
        'High_Cholesterol': np.random.choice([0, 1], n_samples, p=[0.6, 0.4]),
        'Diabetes': np.random.choice([0, 1], n_samples, p=[0.8, 0.2]),
        'Smoking': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
        'Obesity': np.random.choice([0, 1], n_samples, p=[0.6, 0.4]),
        'Sedentary_Lifestyle': np.random.choice([0, 1], n_samples, p=[0.5, 0.5]),
        'Family_History': np.random.choice([0, 1], n_samples, p=[0.6, 0.4]),
        'Chronic_Stress': np.random.choice([0, 1], n_samples, p=[0.6, 0.4]),
    }
    
    # Create target variable with realistic correlations
    # Higher risk factors = higher probability of heart disease
    risk_factors = (
        data['Age'] / 100 * 0.3 +  # Age factor
        data['Chest_Pain'] * 0.4 +
        data['High_BP'] * 0.3 +
        data['High_Cholesterol'] * 0.2 +
        data['Diabetes'] * 0.25 +
        data['Smoking'] * 0.2 +
        data['Family_History'] * 0.2 +
        np.random.normal(0, 0.1, n_samples)  # Add some noise
    )
    
    # Convert to probability and then to binary outcome
    probabilities = 1 / (1 + np.exp(-risk_factors))  # Sigmoid function
    data['Heart_Disease'] = (probabilities > 0.5).astype(int)
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Save to CSV
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(TARGET_FILE, index=False)
    
    print(f"   ✅ Synthetic dataset created with {len(df)} samples")
    print(f"   Shape: {df.shape}")
    print(f"   Target distribution: {df['Heart_Disease'].value_counts().to_dict()}")
    print(f"   Saved to: {TARGET_FILE}")
    
    return df

def download_from_kaggle():
    """
    Try to download the actual dataset from Kaggle
    """
    try:
        print("Attempting to download from Kaggle...")
        
        # Try using kaggle API
        import kaggle
        
        # Download the dataset
        kaggle.api.dataset_download_files(
            'mahatiratusher/heart-disease-risk-prediction-dataset',
            path=str(DATA_DIR.parent),
            unzip=True
        )
        
        # Look for the CSV file in downloaded content
        for file in (DATA_DIR.parent).rglob("*.csv"):
            if "heart" in file.name.lower():
                # Move to correct location
                file.rename(TARGET_FILE)
                print(f"✅ Successfully downloaded dataset to {TARGET_FILE}")
                return True
                
    except ImportError:
        print("⚠️  Kaggle API not installed. Install with: pip install kaggle")
    except Exception as e:
        print(f"⚠️  Failed to download from Kaggle: {e}")
    
    return False

def download_alternative():
    """
    Try alternative download methods or create sample data
    """
    print("Trying alternative download methods...")
    
    # You could add other download sources here
    # For now, we'll create sample data
    
    print("Creating sample dataset for testing...")
    df = create_sample_dataset()
    
    # Ensure directory exists
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    # Save the dataset
    df.to_csv(TARGET_FILE, index=False)
    print(f"✅ Created sample dataset with {len(df)} rows at {TARGET_FILE}")
    
    # Show dataset info
    print("\nDataset Info:")
    print(f"Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print(f"Heart Disease cases: {df['Heart_Disease'].sum()} ({df['Heart_Disease'].mean():.1%})")
    
    return True

def main():
    """
    Main function to download or create the dataset
    """
    print("🔄 Heart Disease Dataset Downloader")
    print("=" * 40)
    
    # Check if dataset already exists
    if TARGET_FILE.exists():
        print(f"✅ Dataset already exists at {TARGET_FILE}")
        df = pd.read_csv(TARGET_FILE)
        print(f"Dataset shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        return
    
    # Try to download the real dataset from Kaggle first
    if try_kaggle_download():
        print("🎉 Real dataset downloaded successfully!")
        return
    
    # Fall back to creating synthetic data
    print("⚠️  Real dataset download failed. Creating synthetic dataset...")
    create_sample_dataset()
    
    print("\n🎉 Dataset is ready for training!")

if __name__ == "__main__":
    main()