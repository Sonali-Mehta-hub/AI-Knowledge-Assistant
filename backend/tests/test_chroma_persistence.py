from vectorstore.chroma_store import get_collection

collection = get_collection()

print("CHROMADB PERSISTENCE TEST")
print("-------------------------")

print("Collection name:", collection.name)
print("Total stored records:", collection.count())

if collection.count() == 40:
    print("Persistence test PASSED!")
else:
    print("Persistence test needs investigation.")
