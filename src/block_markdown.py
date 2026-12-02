from enum import Enum
from inline_markdown import text_to_textnodes
from htmlnode import (
    HTMLNode, 
    ParentNode
)
from textnode import (
    TextNode, 
    TextType, 
    text_node_to_html_node
)


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"

def block_to_block_type(block: str) -> BlockType:
    lines = block.split("\n")

    if block.startswith(("# ", "## ", "### ", "#### ", "##### ", "###### ")):
        return BlockType.HEADING
    if len(lines) > 1 and lines[0].startswith("```") and lines[-1].startswith("```"):
        return BlockType.CODE
    if block.startswith(">"):
        for line in lines:
            if not line.startswith(">"):
                return BlockType.PARAGRAPH
        return BlockType.QUOTE
    if block.startswith("- "):
        for line in lines:
            if not line.startswith("- "):
                return BlockType.PARAGRAPH
        return BlockType.UNORDERED_LIST
    if block.startswith("1. "):
        i = 1
        for line in lines:
            if not line.startswith(f"{i}. "):
                return BlockType.PARAGRAPH
            i += 1
        return BlockType.ORDERED_LIST
    return BlockType.PARAGRAPH

def markdown_to_blocks(markdown: str) -> list[str]:
    blocks = markdown.split("\n\n")
    filtered_blocks = []
    for block in blocks:
        if block == "":
            continue
        block = block.strip()
        filtered_blocks.append(block)
    return filtered_blocks


# --------------------------------------------


def markdown_to_html_node(markdown: str) -> ParentNode:
    blocks = markdown_to_blocks(markdown)
    children = []

    for block in blocks:
        html_node = block_to_html_node(block)
        children.append(html_node)
    return ParentNode("div", children, None)


def block_to_html_node(block: str) -> ParentNode:
    block_type = block_to_block_type(block)

    if block_type == BlockType.PARAGRAPH:
        return paragraph_to_html_node(block)
    if block_type == BlockType.HEADING:
        return heading_to_html_node(block)
    if block_type == BlockType.ORDERED_LIST:
        return olist_to_html_node(block)
    if block_type == BlockType.UNORDERED_LIST:
        return ulist_to_html_node(block)
    if block_type == BlockType.QUOTE:
        return quote_to_html_node(block)
    if block_type == BlockType.CODE:
        return code_to_html_node(block)
    raise ValueError("invalid block type")

def text_to_children(text: str) -> list[HTMLNode]:
    # convert the string to TextNodes
    text_nodes = text_to_textnodes(text)

    # make the TextNodes into HTMLNodes
    children = []
    for text_node in text_nodes:
        html_node = text_node_to_html_node(text_node)
        children.append(html_node)
    return children

def paragraph_to_html_node(block: str) -> ParentNode:
    # combine each line into a single string
    lines = block.split("\n")
    paragraph = " ".join(lines)

    # make the string the child of a paragraph node
    children = text_to_children(paragraph)
    return ParentNode("p", children)

def heading_to_html_node(block: str) -> ParentNode:
    # figure out heading level by counting '#' in beginning
    level = 0
    for char in block:
        if char == "#":
            level += 1
        else:
            break

    # skip the beginning '#' and convert that string into a child of a heading
    text = block[level + 1:]
    children = text_to_children(text)
    return ParentNode(f"h{level}", children)

def olist_to_html_node(block: str) -> ParentNode:
    # split each list item
    items = block.split("\n")
    html_items = []

    for item in items:
        # split the item from the "X. ", "text"
        parts = item.split(". ", 1)
        text = parts[1]
        children = text_to_children(text)
        # each item needs to be a list item before being put into the full ordered list
        html_items.append(ParentNode("li", children))
    return ParentNode("ol", html_items)

def ulist_to_html_node(block: str) -> ParentNode:
    items = block.split("\n")
    html_items = []

    for item in items:
        # split the item from the "- ", "text"
        parts = item.split("- ", 1)
        text = parts[1]
        children = text_to_children(text)
        # each item needs to be a list item before being put into the full ordered list
        html_items.append(ParentNode("li", children))
    return ParentNode("ul", html_items)

def quote_to_html_node(block: str) -> ParentNode:
    lines = block.split("\n")
    new_lines = []
    for line in lines:
        new_lines.append(line.lstrip(">").strip())
    content = " ".join(new_lines)
    children = text_to_children(content)
    return ParentNode("blockquote", children)

def code_to_html_node(block: str) -> ParentNode:
    # check that the block is correctly wrapped in "```"
    if not block.startswith("```") or not block.endswith("```"):
        raise ValueError("invalid code block")
    
    # remove the starting and ending "```"
    text = block[4: -3]
    raw_text_node = TextNode(text, TextType.TEXT)
    child = text_node_to_html_node(raw_text_node)
    code = ParentNode("code", [child])
    return ParentNode("pre", [code])