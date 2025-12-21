from textnode import TextType
class HTMLNode:
    def __init__(self, tag=None, value=None, props=None, children=None):
        self.tag = tag
        self.value = value
        self.props = props if props is not None else {}
        self.children = children if children is not None else []

    def add_child(self, child_node):
        self.children.append(child_node)

    def set_attribute(self, key, value):
        self.props[key] = value
    
    def to_html(self):
        if self.tag is None:
            # No tag = just return the value (plain text)
            return self.value if self.value is not None else ""
        
        # Build attributes string
        attrs = self.props_to_html()
        if attrs:
            opening_tag = f"<{self.tag} {attrs}>"
        else:
            opening_tag = f"<{self.tag}>"
        
        closing_tag = f"</{self.tag}>"
        
        # Handle value (for leaf-like nodes)
        value_html = self.value if self.value is not None else ""
        
        # Handle children (for parent nodes)
        children_html = "".join(child.to_html() for child in self.children)
        
        return f"{opening_tag}{value_html}{children_html}{closing_tag}"

    def props_to_html(self):
        return ' '.join(f'{key}="{value}"' for key, value in self.props.items())



    def __repr__(self):
        attrs = ' '.join(f'{key}="{value}"' for key, value in self.props.items())
        opening_tag = f"<{self.tag} {attrs}>".strip()
        closing_tag = f"</{self.tag}>"
        children_str = ''.join(str(child) for child in self.children)
        return f"{opening_tag}{children_str}{closing_tag}"
    

class LeafNode(HTMLNode):
    def __init__(self, tag=None, value=None, props=None):
        if value is None:
            raise ValueError("Leaf nodes must have a value")
        super().__init__(tag, value, props, children=None)

    def to_html(self):
        if self.value is None:
            raise ValueError("Leaf nodes must have a value")
        if self.tag is None:    
            return self.value
        return f"<{self.tag} {self.props_to_html()}>{self.value}</{self.tag}>" if self.tag == "img" or self.tag == "a" else f"<{self.tag}>{self.value}</{self.tag}>"
        
class ParentNode(HTMLNode):
    def __init__(self, tag, children, props=None):
        if tag is None:
            raise ValueError("ParentNode must have a tag")
        if children is None or len(children) == 0:
            raise ValueError("ParentNode must have children")
        
        super().__init__(tag=tag, children=children, props=props, value=None)
    
    def to_html(self):
        if self.tag is None:
            raise ValueError("ParentNode must have a tag")
        
        # Render opening tag with props
        tag_attrs = self.props_to_html()
        
        opening_tag = f"<{self.tag}{tag_attrs}>"
        closing_tag = f"</{self.tag}>"
        
        # Recursively render all children
        children_html = "".join(child.to_html() for child in self.children)
        
        return f"{opening_tag}{children_html}{closing_tag}"

def text_node_to_html_node(text_node):
    tag = None
    if text_node.text_type == TextType.TEXT:
        tag = None
    elif text_node.text_type == TextType.BOLD:
        tag = "b"
    elif text_node.text_type == TextType.ITALIC:
        tag = "i"
    elif text_node.text_type == TextType.CODE:
        tag = "code"
    elif text_node.text_type == TextType.LINK:
        tag = "a"
    elif text_node.text_type == TextType.IMAGE:
        tag = "img"
    else:
        raise Exception("Unsupported TextType for HTML conversion")
    
    props = {}
    if text_node.url:
        if text_node.text_type == TextType.LINK:
            props["href"] = text_node.url
        elif text_node.text_type == TextType.IMAGE:
            props["src"] = text_node.url
    
    return LeafNode(tag=tag, value=text_node.text, props=props)


