import argparse
import json
import time
import os
import logging
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from bs4 import BeautifulSoup
import validators


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def fetch_html(url):
    
    headers = {'User-Agent': 'SEOAnalyzer/2.0'}
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=10, headers=headers)
            response.raise_for_status()
            logger.debug(f"Fetched {url} successfully on attempt {attempt + 1}")
            return response.text
        except requests.RequestException as e:
            logger.warning(f"Attempt {attempt + 1} failed for {url}: {str(e)}")
            if attempt == 2:
                logger.error(f"Failed to fetch {url} after 3 attempts")
                raise ValueError(f"Unable to fetch page: {str(e)}")
            time.sleep(1)

def parse_html(html_content):
    return BeautifulSoup(html_content, 'lxml')

def analyze_title(soup):
    title_tag = soup.find('title')
    if title_tag:
        title = title_tag.text.strip()
        length = len(title)
        return {
            'title': title,
            'length': length,
            'optimal': 30 <= length <= 60,
            'recommendation': 'Title should be 30-60 chars for SEO.' if not (30 <= length <= 60) else 'Optimal length.'
        }
    return {'title': None, 'length': 0, 'optimal': False, 'recommendation': 'Missing title tag - critical for SEO.'}

def analyze_meta_description(soup):
    meta_desc = soup.find('meta', attrs={'name': 'description'})
    if meta_desc and 'content' in meta_desc.attrs:
        content = meta_desc['content'].strip()
        length = len(content)
        return {
            'content': content,
            'length': length,
            'optimal': 50 <= length <= 160,
            'recommendation': 'Meta description should be 50-160 chars.' if not (50 <= length <= 160) else 'Optimal length.'
        }
    return {
        'content': None,
        'length': 0,
        'optimal': False,
        'recommendation': 'Missing meta description - affects click-through rates.'
    }

def extract_headings(soup):
    headings = {'h1': [], 'h2': [], 'h3': []}
    for tag in soup.find_all(['h1', 'h2', 'h3']):
        text = tag.text.strip()
        if text:
            headings[tag.name].append(text)
    return {
        'h1': {'count': len(headings['h1']), 'list': headings['h1']},
        'h2': {'count': len(headings['h2']), 'list': headings['h2']},
        'h3': {'count': len(headings['h3']), 'list': headings['h3']},
        'recommendation': 'Ensure one H1 per page and logical hierarchy.' if len(headings['h1']) != 1 else 'Good heading structure.'
    }

def analyze_alt_tags(soup):
    images = soup.find_all('img')
    missing_alt = []
    for img in images:
        if 'alt' not in img.attrs or not img['alt'].strip():
            src = img.get('src', 'No src')
            missing_alt.append(src)
    total_images = len(images)
    missing_count = len(missing_alt)
    return {
        'total_images': total_images,
        'missing_alt_count': missing_count,
        'missing_alt_list': missing_alt,
        'recommendation': f'{missing_count} images missing alt tags. Add descriptive alt text.' if missing_count > 0 else 'All images have alt tags - excellent.'
    }

def extract_links(soup, base_url):
    internal = set()
    external = set()
    parsed_base = urlparse(base_url)
    for a in soup.find_all('a', href=True):
        href = a['href'].strip()
        if not href or href.startswith('#'):
            continue
        absolute_url = urljoin(base_url, href)
        parsed = urlparse(absolute_url)
        if parsed.netloc == parsed_base.netloc:
            internal.add(absolute_url)
        else:
            external.add(absolute_url)
    return {
        'internal': {'count': len(internal), 'list': list(internal)},
        'external': {'count': len(external), 'list': list(external)}
    }

def check_broken_link(link, timeout=5):
    try:
        response = requests.head(link, timeout=timeout, allow_redirects=True, headers={'User-Agent': 'SEOAnalyzer/2.0'})
        if response.status_code >= 400:
            return {'url': link, 'status': response.status_code}
        return None
    except requests.RequestException as e:
        return {'url': link, 'status': f'Error: {str(e)}'}

def check_broken_links(links):
    broken = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        future_to_url = {executor.submit(check_broken_link, link): link for link in links}
        for future in as_completed(future_to_url):
            result = future.result()
            if result:
                broken.append(result)
    return broken

def check_robots_and_sitemap(base_url):
    robots_url = urljoin(base_url, '/robots.txt')
    sitemap_url = urljoin(base_url, '/sitemap.xml')
    
    robots = {'exists': False, 'url': robots_url}
    sitemap = {'exists': False, 'url': sitemap_url}
    
    try:
        resp = requests.head(robots_url, timeout=5)
        robots['exists'] = resp.status_code == 200
    except:
        pass
    
    try:
        resp = requests.head(sitemap_url, timeout=5)
        sitemap['exists'] = resp.status_code == 200
    except:
        pass
    
    return {
        'robots.txt': robots,
        'sitemap.xml': sitemap,
        'recommendation': 'Ensure robots.txt allows crawling and sitemap.xml is present.'
    }

def measure_page_load_time(url, runs=3):
    times = []
    for _ in range(runs):
        start = time.time()
        try:
            requests.get(url, timeout=10, headers={'User-Agent': 'SEOAnalyzer/2.0'})
            times.append(time.time() - start)
        except:
            pass
    if times:
        avg = sum(times) / len(times)
        return {
            'average_seconds': round(avg, 2),
            'recommendation': 'Aim for under 3 seconds for better UX/SEO.' if avg > 3 else 'Excellent load time.'
        }
    return {'average_seconds': None, 'recommendation': 'Unable to measure load time.'}

def check_mobile_viewport(soup):
    viewport = soup.find('meta', attrs={'name': 'viewport'})
    if viewport and 'content' in viewport.attrs:
        content = viewport['content'].lower()
        if 'width=device-width' in content and 'initial-scale=1' in content:
            return {'mobile_friendly': True, 'recommendation': 'Viewport meta tag present - mobile-friendly.'}
    return {'mobile_friendly': False, 'recommendation': 'Add viewport meta for mobile compatibility.'}

def calculate_seo_score(report):
    score = 0
    recommendations = []
    
    title = report['on_page_analysis']['title']
    if title['title']:
        score += 10
        if title['optimal']:
            score += 10
        else:
            recommendations.append(f"Title length ({title['length']} chars) is not optimal: {title['recommendation']}")
    else:
        recommendations.append(title['recommendation'])
    
    
    meta = report['on_page_analysis']['meta_description']
    if meta['content']:
        score += 10
        if meta['optimal']:
            score += 10
        else:
            recommendations.append(f"Meta description length ({meta['length']} chars) is not optimal: {meta['recommendation']}")
    else:
        recommendations.append(meta['recommendation'])
    
    headings = report['on_page_analysis']['headings']
    if headings['h1']['count'] == 1:
        score += 10
        if headings['h2']['count'] > 0:
            score += 5
        else:
            recommendations.append("Add H2 headings for better content structure.")
    else:
        recommendations.append(headings['recommendation'])
    
    
    alt_tags = report['on_page_analysis']['alt_tags']
    if alt_tags['total_images'] == 0 or alt_tags['missing_alt_count'] == 0:
        score += 15
    else:
        score += max(0, 15 - (alt_tags['missing_alt_count'] * 2))
        recommendations.append(alt_tags['recommendation'])
    
    
    broken_links = report['on_page_analysis']['broken_links']
    if not broken_links:
        score += 15
    else:
        score += max(0, 15 - (len(broken_links) * 3))
        recommendations.append(f"Fix {len(broken_links)} broken links: {[link['url'] for link in broken_links]}")
    
    
    technical = report['technical_analysis']
    
    if technical['load_time']['average_seconds'] and technical['load_time']['average_seconds'] <= 3:
        score += 10
    elif technical['load_time']['average_seconds']:
        recommendations.append(technical['load_time']['recommendation'])
    
    if technical['robots_and_sitemap']['robots.txt']['exists'] and technical['robots_and_sitemap']['sitemap.xml']['exists']:
        score += 10
    else:
        recommendations.append(technical['robots_and_sitemap']['recommendation'])
    
    if technical['mobile_viewport']['mobile_friendly']:
        score += 10
    else:
        recommendations.append(technical['mobile_viewport']['recommendation'])
    
    return {'score': score, 'recommendations': recommendations}

def generate_seo_report(url, html_report=False):
    report = {'url': url, 'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')}
    base_url = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
    
    try:
        html_content = fetch_html(url)
        soup = parse_html(html_content)
        
        on_page = {}
        on_page['title'] = analyze_title(soup)
        on_page['meta_description'] = analyze_meta_description(soup)
        on_page['headings'] = extract_headings(soup)
        on_page['alt_tags'] = analyze_alt_tags(soup)
        
        links = extract_links(soup, url)
        on_page['links'] = links
        all_links = links['internal']['list'] + links['external']['list']
        on_page['broken_links'] = check_broken_links(all_links)
        
        report['on_page_analysis'] = on_page
        
        technical = {}
        technical['load_time'] = measure_page_load_time(url)
        technical['robots_and_sitemap'] = check_robots_and_sitemap(base_url)
        technical['mobile_viewport'] = check_mobile_viewport(soup)
        
        report['technical_analysis'] = technical
        
        report['seo_score'] = calculate_seo_score(report)
        
        logger.info("SEO report generated successfully.")
    
    except Exception as e:
        report['error'] = str(e)
        logger.error(f"Error generating report: {str(e)}")
    
    
    print(json.dumps(report, indent=4, ensure_ascii=False))
    
    json_path = 'seo_report.json'
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=4, ensure_ascii=False)
    logger.info(f"JSON report saved to {json_path}")
    
    
    if html_report:
        html_content = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <title>SEO Analysis Report for {url}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
                h1 {{ color: #2c3e50; }}
                h2, h3 {{ color: #34495e; }}
                .section {{ margin-bottom: 30px; padding: 20px; border: 1px solid #ecf0f1; border-radius: 8px; }}
                .recommendation {{ color: #2980b9; font-weight: bold; }}
                .error {{ color: #c0392b; font-weight: bold; }}
                .score {{ background-color: #2ecc71; color: white; padding: 10px; border-radius: 8px; font-size: 1.2em; }}
                table {{ border-collapse: collapse; width: 100%; margin-top: 10px; }}
                th, td {{ border: 1px solid #bdc3c7; padding: 12px; text-align: left; }}
                th {{ background-color: #ecf0f1; color: #2c3e50; }}
                .summary {{ background-color: #f9f9f9; padding: 15px; border-radius: 8px; }}
            </style>
        </head>
        <body>
            <h1>SEO Analysis Report</h1>
            <div class="summary">
                <p><strong>URL:</strong> {url}</p>
                <p><strong>Timestamp:</strong> {timestamp}</p>
                <p class="score"><strong>SEO Score:</strong> {seo_score}/100</p>
                <h3>Summary of Recommendations</h3>
                <ul>{recommendations_list}</ul>
            </div>
            
            <h2>On-Page SEO Analysis</h2>
            <div class="section">
                <h3>Title</h3>
                <p><strong>Content:</strong> {title}</p>
                <p><strong>Length:</strong> {title_length} chars</p>
                <p class="recommendation">{title_rec}</p>
            </div>
            <div class="section">
                <h3>Meta Description</h3>
                <p><strong>Content:</strong> {meta_content}</p>
                <p><strong>Length:</strong> {meta_length} chars</p>
                <p class="recommendation">{meta_rec}</p>
            </div>
            <div class="section">
                <h3>Headings</h3>
                <p><strong>H1 Count:</strong> {h1_count}</p>
                <ul>{h1_list}</ul>
                <p><strong>H2 Count:</strong> {h2_count}</p>
                <ul>{h2_list}</ul>
                <p><strong>H3 Count:</strong> {h3_count}</p>
                <ul>{h3_list}</ul>
                <p class="recommendation">{headings_rec}</p>
            </div>
            <div class="section">
                <h3>Image Alt Tags</h3>
                <p><strong>Total Images:</strong> {total_images}</p>
                <p><strong>Missing Alt Tags:</strong> {missing_alt_count}</p>
                <ul>{missing_alt_list}</ul>
                <p class="recommendation">{alt_rec}</p>
            </div>
            <div class="section">
                <h3>Links</h3>
                <p><strong>Internal Links:</strong> {internal_count}</p>
                <p><strong>External Links:</strong> {external_count}</p>
                <h4>Broken Links</h4>
                <table>
                    <tr><th>URL</th><th>Status</th></tr>
                    {broken_links_table}
                </table>
            </div>
            
            <h2>Technical SEO Analysis</h2>
            <div class="section">
                <h3>Page Load Time</h3>
                <p><strong>Average:</strong> {load_time} seconds</p>
                <p class="recommendation">{load_rec}</p>
            </div>
            <div class="section">
                <h3>Robots.txt and Sitemap.xml</h3>
                <p><strong>Robots.txt:</strong> {robots_exists} (<a href="{robots_url}">{robots_url}</a>)</p>
                <p><strong>Sitemap.xml:</strong> {sitemap_exists} (<a href="{sitemap_url}">{sitemap_url}</a>)</p>
                <p class="recommendation">{rs_rec}</p>
            </div>
            <div class="section">
                <h3>Mobile Viewport</h3>
                <p><strong>Mobile Friendly:</strong> {mobile_friendly}</p>
                <p class="recommendation">{mobile_rec}</p>
            </div>
            
            {error_section}
        </body>
        </html>
        """.format(
            url=report['url'],
            timestamp=report['timestamp'],
            seo_score=report['seo_score']['score'],
            recommendations_list=''.join(f'<li>{rec}</li>' for rec in report['seo_score']['recommendations']),
            title=report['on_page_analysis']['title']['title'] or 'N/A',
            title_length=report['on_page_analysis']['title']['length'],
            title_rec=report['on_page_analysis']['title']['recommendation'],
            meta_content=report['on_page_analysis']['meta_description']['content'] or 'N/A',
            meta_length=report['on_page_analysis']['meta_description']['length'],
            meta_rec=report['on_page_analysis']['meta_description']['recommendation'],
            h1_count=report['on_page_analysis']['headings']['h1']['count'],
            h1_list=''.join(f'<li>{h}</li>' for h in report['on_page_analysis']['headings']['h1']['list']),
            h2_count=report['on_page_analysis']['headings']['h2']['count'],
            h2_list=''.join(f'<li>{h}</li>' for h in report['on_page_analysis']['headings']['h2']['list']),
            h3_count=report['on_page_analysis']['headings']['h3']['count'],
            h3_list=''.join(f'<li>{h}</li>' for h in report['on_page_analysis']['headings']['h3']['list']),
            headings_rec=report['on_page_analysis']['headings']['recommendation'],
            total_images=report['on_page_analysis']['alt_tags']['total_images'],
            missing_alt_count=report['on_page_analysis']['alt_tags']['missing_alt_count'],
            missing_alt_list=''.join(f'<li>{src}</li>' for src in report['on_page_analysis']['alt_tags']['missing_alt_list']),
            alt_rec=report['on_page_analysis']['alt_tags']['recommendation'],
            internal_count=report['on_page_analysis']['links']['internal']['count'],
            external_count=report['on_page_analysis']['links']['external']['count'],
            broken_links_table=''.join(f'<tr><td>{link["url"]}</td><td>{link["status"]}</td></tr>' for link in report['on_page_analysis']['broken_links']),
            load_time=report['technical_analysis']['load_time']['average_seconds'] or 'N/A',
            load_rec=report['technical_analysis']['load_time']['recommendation'],
            robots_exists='Yes' if report['technical_analysis']['robots_and_sitemap']['robots.txt']['exists'] else 'No',
            robots_url=report['technical_analysis']['robots_and_sitemap']['robots.txt']['url'],
            sitemap_exists='Yes' if report['technical_analysis']['robots_and_sitemap']['sitemap.xml']['exists'] else 'No',
            sitemap_url=report['technical_analysis']['robots_and_sitemap']['sitemap.xml']['url'],
            rs_rec=report['technical_analysis']['robots_and_sitemap']['recommendation'],
            mobile_friendly='Yes' if report['technical_analysis']['mobile_viewport']['mobile_friendly'] else 'No',
            mobile_rec=report['technical_analysis']['mobile_viewport']['recommendation'],
            error_section='<h2>Error</h2><p class="error">' + report['error'] + '</p>' if 'error' in report else ''
        )
        html_path = f'seo_report_{urlparse(url).netloc}_{time.strftime("%Y%m%d_%H%M%S")}.html'
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        logger.info(f"HTML report saved to {html_path}")

def main():
    parser = argparse.ArgumentParser(description="SEO Analyzer")
    parser.add_argument('--url', required=True, help='Website URL to analyze (https://example.com)')
    parser.add_argument('--html-report', action='store_true', help='Generate styled HTML report')
    parser.add_argument('--log-level', default='INFO', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'], help='Set logging level')
    
    args = parser.parse_args()
    
    logging.getLogger().setLevel(args.log_level)
    
    if not validators.url(args.url):
        logger.error("Invalid URL provided.")
        print("Invalid URL. Please provide a valid URL (https://example.com).")
        return
    
    generate_seo_report(args.url, args.html_report)

if __name__ == '__main__':
    main()
