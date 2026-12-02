from textnode import TextNode, TextType
from static_to_public import static_to_public

def main() -> None:
    #node = TextNode("This is some anchor text", TextType.LINK, "https://www.boot.dev")
    #print(node)

    static_to_public("./static", "./public")


main()
