import torch

sd = torch.load(
    "/Users/pawan/Downloads/brinjal-disease-detection/backend/models/model1.pth",
    map_location="cpu"
)

print("First 30 keys:\n")
for k in list(sd.keys())[:30]:
    print(k)