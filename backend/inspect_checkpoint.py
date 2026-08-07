import torch

# Check Model 1
print("=== Checking Model 1 ===")
try:
    checkpoint1 = torch.load("/Users/pawan/Downloads/brinjal-disease-detection/backend/models/model1.pth", map_location="cpu")
    print(f"Checkpoint 1 keys: {checkpoint1.keys()}")
    
    for key in checkpoint1.keys():
        if 'classifier' in key or 'weight' in key or 'bias' in key:
            print(f"{key}: {checkpoint1[key].shape}")
            
    # Check classifier weight shape
    if 'classifier.weight' in checkpoint1:
        print(f"\nModel 1 classifier.weight shape: {checkpoint1['classifier.weight'].shape}")
        num_classes_1 = checkpoint1['classifier.weight'].shape[0]
        print(f"Model 1 has {num_classes_1} classes")
except Exception as e:
    print(f"Error loading Model 1: {e}")

print("\n=== Checking Model 2 ===")
try:
    checkpoint2 = torch.load("/Users/pawan/Downloads/brinjal-disease-detection/backend/models/model2.pth", map_location="cpu")
    print(f"Checkpoint 2 keys: {checkpoint2.keys()}")
    
    for key in checkpoint2.keys():
        if 'head' in key or 'weight' in key or 'bias' in key:
            print(f"{key}: {checkpoint2[key].shape}")
            
    # Check head weights
    if 'head.fc.weight' in checkpoint2:
        print(f"\nModel 2 head.fc.weight shape: {checkpoint2['head.fc.weight'].shape}")
        num_classes_2 = checkpoint2['head.fc.weight'].shape[0]
        print(f"Model 2 has {num_classes_2} classes")
except Exception as e:
    print(f"Error loading Model 2: {e}")
