
"""
This file is used to create a vocabulary from a text file.
"""

import re

def create_vocab(file_name):
    with open(file_name, 'r') as f:
        text = f.read()
    
    # Split text into words
    words = re.split(r'([.,:?!"\']|--|\s)', text)

    # Remove empty strings
    words = [word.strip() for word in words if word.strip()]

    # Get unique sorted words
    preprocessed = sorted(set(words))
    preprocessed.extend(["<|unk|>", "<|endoftext|>"])

    # Create vocabulary dictionary
    vocab = {}
    for token, word in enumerate(preprocessed):
        vocab[word] = token
    
    return vocab
    