# Vocab Extractor

A Python tool that extracts English vocabulary from text files with flexible configuration options.

🎴 **NEW:** Export to Anki flashcards! Check out [anki-vocab-generator](https://github.com/nhatnamduong688/anki-vocab-generator) to convert your CSV output to beautiful Anki decks.

## Features

- Extract single words with POS tagging
- Extract phrasal verbs (e.g., "look up", "go over")
- Extract verb + preposition + noun phrases
- Extract collocations (adj+noun, noun+noun patterns)
- Extract noun phrases
- Automatic definition lookup using WordNet
- Configurable filters for POS, stopwords, duplicates
- CSV output format

## Requirements

- Python 3.6+
- spaCy
- NLTK
- spaCy English model (`en_core_web_sm`)

## Installation

1. Clone this repository:
```bash
git clone https://github.com/YOUR_USERNAME/vocab-extractor.git
cd vocab-extractor
```

2. Install required packages:
```bash
pip install spacy nltk
python -m spacy download en_core_web_sm
```

## Usage

```bash
python vocab_extractor.py input.txt output.csv
```

### Configuration

Edit the `CONFIG` dictionary in `vocab_extractor.py` to customize extraction:

```python
CONFIG = {
    "FILTER": {
        "allowed_pos": ["ADJ"],           # POS tags to extract
        "min_phrase_length": 1,            # Minimum words in phrase
        "remove_duplicates": True,         # Remove duplicates
        "exclude_stopwords": True,         # Exclude stopwords
    },
    "INCLUDE": {
        "single_words": True,              # Extract single words
        "phrasal_verbs": False,            # Extract phrasal verbs
        "verb_prep": False,                # Extract verb+prep+noun
        "collocations": False,             # Extract collocations
        "noun_phrases": False,             # Extract noun phrases
    },
    "DEFINITION": {
        "use_wordnet": True,               # Use WordNet definitions
    }
}
```

## Example

Input text file (`input.txt`):
```
This is a beautiful example of text processing...
```

Output CSV (`output.csv`):
```
text,type,pos/structure,lemma,definition
beautiful,word,ADJ,beautiful,delighting the senses or exciting intellectual or emotional admiration
example,word,NOUN,example,an item of information that is typical of a class or group
```

## Next Steps: Create Anki Flashcards

After extracting vocabulary, convert your CSV to Anki decks:

```bash
# Clone anki-vocab-generator
git clone https://github.com/nhatnamduong688/anki-vocab-generator.git
cd anki-vocab-generator

# Install dependencies
pip install -r requirements.txt

# Generate Anki deck
python generator.py ../vocab-extractor/output.csv -n "My Vocabulary Deck"

# Import the generated .apkg file into Anki!
```

Learn more: [anki-vocab-generator](https://github.com/nhatnamduong688/anki-vocab-generator)

## Related Projects

- [anki-vocab-generator](https://github.com/nhatnamduong688/anki-vocab-generator) - Convert CSV vocabulary to Anki flashcards

## License

MIT License

