from enum import Enum

class TextType(Enum):
	TEXT = "text"
	BOLD = "bold"
	ITALIC = "italic"
	CODE = "code"
	LINK = "link"
	IMAGE = "image"
     
class BlockType(Enum):
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    ORDERED_LIST = "ordered_list"
    UNORDERED_LIST = "unordered_list"
    PARAGRAPH = "paragraph"


class TextNode:
    def __init__(self, text: str, text_type: TextType = TextType.TEXT, url: str = None):
        self.text = text
        self.text_type = text_type
        self.url = url

    def __eq__(self, other):
        if not isinstance(other, TextNode):
            return False
        return (
            self.text == other.text
            and self.text_type == other.text_type
            and self.url == other.url
        )

    def __repr__(self):
        return f"TextNode(text={self.text}, text_type={self.text_type.value}, url={self.url})"
    
import re
def block_to_block_type(block_str: str) -> BlockType:
    lines = block_str.split('\n')
    
    # Check for code block (starts and ends with 3 backticks)
    if lines and lines[0].startswith("```") and lines[0].endswith("```"):
        return BlockType.CODE
    
    # Check for heading (starts with 1-6 # followed by space)
    if lines and re.match(r'^#{1,6}\s', lines[0]):
        return BlockType.HEADING
    
    # Check for quote (every line starts with >)
    if all(line.strip().startswith('>') for line in lines):
        return BlockType.QUOTE
    
    # Check for unordered list (every line starts with - followed by space)
    if all(re.match(r'^\s*- ', line) for line in lines):
        return BlockType.UNORDERED_LIST
    
    # Check for ordered list (1. 2. 3. etc.)
    if all(re.match(r'^\s*\d+\.\s', line) for line in lines):
        numbers = [int(re.match(r'^\s*(\d+)', line).group(1)) for line in lines if line.strip()]
        if numbers == list(range(1, len(numbers) + 1)):
            return BlockType.ORDERED_LIST
    
    # Default to paragraph
    return BlockType.PARAGRAPH