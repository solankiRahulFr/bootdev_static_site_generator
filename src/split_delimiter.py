from textnode import TextNode, TextType, block_to_block_type
import re
def split_nodes_delimiter(old_nodes, delimiter, text_type):
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        parts = node.text.split(delimiter)
        if len(parts) % 2 == 0:
            raise ValueError(f"Unclosed {delimiter} delimiter in text: {node.text}")
        for i, part in enumerate(parts):
            if i % 2 == 0:
                new_nodes.append(TextNode(part, TextType.TEXT))
            else:
                if part:
                    new_nodes.append(TextNode(part, text_type))
    return new_nodes

def extract_markdown_images(text):
    pattern = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
    matches = re.findall(pattern, text)
    return matches

def extract_markdown_links(text):
    pattern = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"
    matches = re.findall(pattern, text)
    return matches


def split_nodes_image(old_nodes):
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        parts = extract_markdown_images(node.text)
        if not parts:
            new_nodes.append(node)
            continue
        last_index = 0
        for match in parts:
            full_match = f"![{match[0]}]({match[1]})"
            start_index = node.text.find(full_match, last_index)
            if start_index > last_index:
                new_nodes.append(TextNode(node.text[last_index:start_index], TextType.TEXT))
            new_nodes.append(TextNode(match[0], TextType.IMAGE, match[1]))
            last_index = start_index + len(full_match)
        if last_index < len(node.text):
            new_nodes.append(TextNode(node.text[last_index:], TextType.TEXT))
    return new_nodes

def split_nodes_link(old_nodes):
    new_nodes = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        parts = extract_markdown_links(node.text)
        if not parts:
            new_nodes.append(node)
            continue
        last_index = 0
        for match in parts:
            full_match = f"[{match[0]}]({match[1]})"
            start_index = node.text.find(full_match, last_index)
            if start_index > last_index:
                new_nodes.append(TextNode(node.text[last_index:start_index], TextType.TEXT))
            new_nodes.append(TextNode(match[0], TextType.LINK, match[1]))
            last_index = start_index + len(full_match)
        if last_index < len(node.text):
            new_nodes.append(TextNode(node.text[last_index:], TextType.TEXT))
    return new_nodes


def text_to_textnodes(text):
    # Start with a single TEXT node
    nodes = [TextNode(text, TextType.TEXT)]

    # Apply inline formatting splits in a sensible order
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)

    # Then split images and links (which work on TEXT nodes only)
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)

    # Optionally, drop empty TEXT nodes if your earlier functions can create them
    nodes = [n for n in nodes if not (n.text_type == TextType.TEXT and n.text == "")]
    return nodes

def markdown_to_blocks(markdown):
    blocks = []
    for block in markdown.split('\n\n'):
        # Split into lines, strip leading whitespace from each, rejoin
        lines = [line.strip() for line in block.split('\n')]
        cleaned_block = '\n'.join(lines).strip()
        if cleaned_block:
            blocks.append(cleaned_block)
    return blocks


from htmlnode import ParentNode, text_node_to_html_node, HTMLNode, LeafNode
from textnode import BlockType

def text_to_children(text):
    """Convert text to list of HTMLNodes for inline markdown"""
    text_nodes = text_to_textnodes(text)
    return [text_node_to_html_node(node) for node in text_nodes]

def markdown_to_html_node(markdown):
    blocks = markdown_to_blocks(markdown)
    children = []
    
    for block in blocks:
        block_type = block_to_block_type(block)
        
        if block_type == BlockType.CODE:
            # Remove leading/trailing ```
            lines = block.split('\n')
            if lines[0].strip() == '```':
                lines = lines[1:]  # Remove opening ```
            if lines and lines[-1].strip() == '```':
                lines = lines[:-1]  # Remove closing ```

            code_content = '\n'.join(lines).rstrip('\n') + '\n' 

            
            code_node = ParentNode(
                tag='pre', 
                children=[LeafNode(tag='code', value=code_content)]
            )
            children.append(code_node)
            
        elif block_type == BlockType.HEADING:
            # Extract heading level and text
            first_line = block.split('\n')
            level = len(first_line[0].split()[0])
            heading_text = first_line[0][level+1:].strip()
            tag = f'h{level}'
            children.append(ParentNode(tag=tag, children=text_to_children(heading_text)))
            
        elif block_type == BlockType.QUOTE:
            # Join quote content and process inline
            quote_text = '\n'.join(line[1:].strip() for line in block.split('\n'))
            children.append(ParentNode(tag='blockquote', children=text_to_children(quote_text)))
            
        elif block_type == BlockType.UNORDERED_LIST:
            # Split into list items and process each
            list_items = block.split('\n')
            ul_children = []
            for item in list_items:
                if item.strip():
                    item_text = item[2:].strip()  # Remove "- "
                    ul_children.append(ParentNode(tag='li', children=text_to_children(item_text)))
            children.append(ParentNode(tag='ul', children=ul_children))
            
        elif block_type == BlockType.ORDERED_LIST:
            # Split into list items and process each
            list_items = block.split('\n')
            ol_children = []
            for item in list_items:
                if item.strip():
                    # Extract number and text after ". "
                    match = re.match(r'^\s*\d+\.\s*(.*)', item)
                    if match:
                        item_text = match.group(1).strip()
                        ol_children.append(ParentNode(tag='li', children=text_to_children(item_text)))
            children.append(ParentNode(tag='ol', children=ol_children))
            
        else:  # PARAGRAPH
            paragraph_text = ' '.join(block.split())
            children.append(ParentNode(tag='p', children=text_to_children(paragraph_text)))
    
    return ParentNode(tag='div', children=children)