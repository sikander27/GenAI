"""
This is the main file for the custom LLM project.
"""
from vocabalizer import create_vocab
from tokenizer import SimpleTokenizerV1

# Create vocabulary
vocab = create_vocab("the-verdict.txt")
print("Vocabulary:", vocab)

# Create tokenizer
tokenizer = SimpleTokenizerV1(vocab)
print("Tokenizer:", tokenizer)

# Encode text
text = "Hey, Gisburn had a curious smile in his eyes."
encoded = tokenizer.encode(text)
print("Encoded:", encoded)

# Decode tokens
decoded = tokenizer.decode(encoded)
print("Decoded:", decoded)