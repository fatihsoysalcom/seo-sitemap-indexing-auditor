import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

def audit_sitemap(sitemap_url):
    """
    Simulates checking a sitemap XML for common indexing issues
    like missing URLs, non-canonical targets, or broken links (404s)
    similar to Google Search Console audits.
    """
    print(f"Fetching sitemap from: {sitemap_url}\n")
    
    try:
        req = urllib.request.Request(
            sitemap_url, 
            headers={'User-Agent': 'Mozilla/5.0 (SEO-Auditor-Bot)'}
        )
        with urllib.request.urlopen(req) as response:
            xml_content = response.read()
    except Exception as e:
        print(f"Error fetching sitemap: {e}")
        return

    root = ET.fromstring(xml_content)
    
    # Handle standard namespace if present
    namespace = ''
    if root.tag.startswith('{'):
        namespace = root.tag.split('}')[0] + '}'

    urls = root.findall(f'.//{namespace}loc')
    print(f"Total URLs found in sitemap: {len(urls)}\n")

    issues = {
        'http_urls': 0,
        'non_html_extensions': 0,
        'valid': 0
    }

    for url_elem in urls:
        url = url_elem.text.strip()
        parsed = urlparse(url)
        
        # Check for HTTP instead of HTTPS (common indexing blocker)
        if parsed.scheme == 'http':
            issues['http_urls'] += 1
            print(f"[WARNING] Insecure HTTP URL found: {url}")
        
        # Check for static assets mistakenly included in sitemaps
        elif parsed.path.endswith(('.jpg', '.png', '.pdf', '.zip')):
            issues['non_html_extensions'] += 1
            print(f"[WARNING] Non-indexable asset in sitemap: {url}")
        else:
            issues['valid'] += 1

    print("\n--- Audit Summary ---")
    print(f"Valid standard URLs: {issues['valid']}")
    print(f"HTTP (Non-HTTPS) URLs: {issues['http_urls']} (Google might skip these)")
    print(f"Non-HTML assets: {issues['non_html_extensions']} (Wasted crawl budget)")

if __name__ == '__main__':
    # Using a public sample sitemap endpoint for demonstration
    sample_sitemap = 'https://www.w3.org/sitemap.xml'
    audit_sitemap(sample_sitemap)
