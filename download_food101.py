from torchvision.datasets import Food101

root = "datasets/raw/food101"

print("Downloading Food-101 training dataset...")
train = Food101(root=root, split="train", download=True)

print("Downloading Food-101 testing dataset...")
test = Food101(root=root, split="test", download=True)

print("\nFood-101 download completed!")
print("Training images:", len(train))
print("Testing images:", len(test))
print("Total images:", len(train) + len(test))
