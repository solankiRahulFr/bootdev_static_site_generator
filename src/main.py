from textnode import TextNode 
from textnode import TextType
import shutil
import os
from split_delimiter import markdown_to_html_node
import sys
def main():
    basepath = sys.argv[1] if len(sys.argv) > 1 else "/"
    current_dir = os.path.abspath(os.path.join(os.path.dirname( __file__ ), '..'))
    static_dir = os.path.join(current_dir, 'static')
    public_dir = os.path.join(current_dir, 'docs')
    copy_static_to_public(public_dir, static_dir)
    generate_pages_recursive(
        dir_path_content=os.path.join(current_dir, 'content'),
        template_path=os.path.join(current_dir, 'template.html'),
        dest_dir_path=public_dir,
        basepath=basepath
    )

def copy_static_to_public(public_dir, static_dir):
    if not os.path.exists(public_dir):
        os.makedirs(public_dir)

    for item in os.listdir(static_dir):
        s = os.path.join(static_dir, item)
        d = os.path.join(public_dir, item)
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)
        else:
            shutil.copy2(s, d)

def extract_title(markdown):
    lines = markdown.split('\n')
    if lines[0].startswith('# '):
        return lines[0][1:].strip()
    print("______", lines[0])
    raise Exception("No title found in markdown")

def generate_page(from_path, template_path, dest_path, basepath):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, 'r') as f:
        markdown = f.read()
    
    title = extract_title(markdown)

    with open(template_path, 'r') as f:
        template = f.read()
    
    html_content = markdown_to_html_node(markdown)
    page_content = template.replace('{{ Title }}', title)
    page_content = page_content.replace('{{ Content }}', html_content.to_html())
    page_content = page_content.replace('href="/', f'href="{basepath}')
    page_content = page_content.replace('src="/', f'src="{basepath}')

    with open(dest_path, 'w') as f:
        f.write(page_content)


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath="/"):
    for item in os.listdir(dir_path_content):
        s = os.path.join(dir_path_content, item)
        d = os.path.join(dest_dir_path, item)
        if os.path.isdir(s):
            if not os.path.exists(d):
                os.makedirs(d)
            generate_pages_recursive(s, template_path, d, basepath)
        elif item.endswith('.md'):
            dest_file = os.path.join(dest_dir_path, item[:-3] + '.html')
            generate_page(s, template_path, dest_file, basepath)

if __name__ == "__main__":
    main()