import os
import pytest
from src.utils import slugify, get_versioned_filename, extract_html

def test_slugify():
    assert slugify("Hello World!") == "hello-world"
    assert slugify("Coffee & Code") == "coffee-code"
    assert slugify("  Extra   Spaces  ") == "extra-spaces"

def test_extract_html():
    markdown = "Here is the code:\n```html\n<h1>Hello</h1>\n```\nHope you like it."
    assert extract_html(markdown) == "<h1>Hello</h1>"
    
    no_markdown = "<h1>Hello</h1>"
    assert extract_html(no_markdown) == "<h1>Hello</h1>"

def test_versioning(tmp_path):
    # Move to a temporary directory for file testing
    os.chdir(tmp_path)
    
    base = "test.html"
    # First time, should be base
    assert get_versioned_filename(base) == base
    
    # Create the file
    open(base, "w").close()
    
    # Next should be v1
    assert get_versioned_filename(base) == "test-v1.html"
    
    # Create v1
    open("test-v1.html", "w").close()
    
    # Next should be v2
    assert get_versioned_filename(base) == "test-v2.html"
