"""
The bs4 requires installation via pip (it's not in the main project requirements).:
    pip install beautifulsoup4


EXAMPLES:
# Extract all <a> tags
python extract_links.py page.html

# Remove 'class' and 'id' attributes
python extract_links.py page.html --remove-attrs class id

# Filter only links to example.com
python extract_links.py page.html --domain example.com

# Save output to a file
python extract_links.py page.html --output links.txt

"""

import argparse
from bs4 import BeautifulSoup
import sys
import os


def extract_links(html, remove_attrs=None, domain_filter=None, p_wrap=False):
    soup = BeautifulSoup(html, 'html.parser')
    links = soup.find_all('a')

    start_p = '<p>'
    end_p = '</p>'
    if not p_wrap:
        start_p = ''
        end_p = ''

    results = []
    for link in links:
        if domain_filter:
            href = link.get('href', '')
            if domain_filter not in href:
                continue

        if remove_attrs:
            for attr in remove_attrs:
                if attr in link.attrs:
                    del link.attrs[attr]

        results.append(start_p + str(link) + end_p)

    return results


def unique_domains(links):
    domains = set()
    for link in links:
        href = link.get('href', '')
        if href:
            domain = href.split('/')[2] if '//' in href else href.split('/')[0]
            domains.add(domain)
    return sorted(domains)


def main():
    parser = argparse.ArgumentParser(description="Extract <a> elements from an HTML file.")
    parser.add_argument("source", help="Path to the HTML source file.")
    parser.add_argument("--remove-attrs", nargs='*', help="Attributes to remove from <a> tags.")
    parser.add_argument("--domain", help="Filter links by domain.")
    parser.add_argument("--output", help="File to save the output. If not specified, prints to stdout.")
    parser.add_argument("--p-wrap", help="Wrap each <a> element in a <p> (list format).", action='store_true',
                        default=False)
    parser.add_argument("--uniques", help="List domains.", action='store_true',
                        default=False)

    args = parser.parse_args()

    if not os.path.isfile(args.source):
        print(f"Error: File '{args.source}' not found.", file=sys.stderr)
        sys.exit(1)

    with open(args.source, 'r', encoding='utf-8') as f:
        html = f.read()

    links = extract_links(html, args.remove_attrs, args.domain, args.p_wrap)

    output = ''

    if args.uniques:
        domains = unique_domains(BeautifulSoup(html, 'html.parser').find_all('a'))
        output = '\n'.join(domains)
    else:
        output = '\n'.join(links)

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(output)
    else:
        print(output)


if __name__ == "__main__":
    main()
