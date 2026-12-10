"""
Simple Tokenizer V1
"""

import re

class SimpleTokenizerV1:
    """
    Simple Tokenizer V1
    
    Args:
        vocab (dict): Vocabulary dictionary mapping tokens to integers
    """
    def __init__(self, vocab):
        self.string_to_int = vocab
        self.int_to_string = {idx: token for token, idx in self.string_to_int.items()}
    
    def encode(self, text):
        preprocessed = re.split(r'([.,:?!"\']|--|\s)', text)
        preprocessed = [word.strip() for word in preprocessed if word.strip()]

        tokens = []
        for word in preprocessed:
            if word in self.string_to_int:
                tokens.append(word)
            else:
                tokens.append('<|unk|>')
        print("Tokens:", tokens)
        token_ids = [self.string_to_int[token] for token in tokens]
        return token_ids
    
    def decode(self, tokens):
        text = ' '.join([self.int_to_string[token] for token in tokens])

        # Replace spaces before the specified punctuations
        text = re.sub(r'\s+([,.:;?!"()\'])', r'\1', text)
        return text
