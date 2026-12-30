from embeddings.model import load_model

model = load_model()

print("Model loaded successfully!")
print("Embedding dimensions:", model.get_embedding_dimension())

second_model = load_model()

print("Same model instance:", model is second_model)
