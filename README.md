# SEOAnalyzer: Advanced SEO Analysis and Reporting Tool

![Version](https://img.shields.io/badge/version-v1.0-blue.svg) ![License](https://img.shields.io/badge/license-MIT-green.svg) ![Python](https://img.shields.io/badge/python-3.8+-brightgreen.svg) ![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20Windows%20%7C%20MacOS-orange.svg)

**SEOAnalyzer** is a powerful all-in-one SEO auditing tool designed for website owners, developers, and SEO specialists. It performs in-depth **on-page and technical SEO analysis**, generates an SEO score, and provides actionable recommendations. Reports can be exported in both **JSON** and **styled HTML** formats.

---

## 📑 Table of Contents
- [Purpose of the Tool](#-purpose-of-the-tool)
- [Key Features](#-key-features)
- [Legal and Ethical Disclaimer](#️-legal-and-ethical-disclaimer)
- [Installation](#-installation)
  - [Prerequisites](#prerequisites)
  - [Installation on Linux / MacOS](#installation-on-linux--macos)
  - [Installation on Windows](#installation-on-windows)
- [Usage](#️-usage)
  - [Basic Command](#basic-command)
  - [Options](#options)
- [SEO Scoring System](#-seo-scoring-system)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Purpose of the Tool
This tool helps identify SEO weaknesses and optimization opportunities for any given website. By analyzing **titles, meta descriptions, headings, alt tags, links, broken links, robots.txt, sitemap, load time, and mobile viewport**, it provides a complete SEO health report.  

The results are scored (0–100) and accompanied by **practical recommendations** for immediate improvement.

---

## ✨ Key Features
- 🔎 **On-Page Analysis:** Title, meta description, headings, images (alt tags).
- 🔗 **Link Analysis:** Internal & external links, broken link detection with multi-threading.
- ⚡ **Performance Check:** Page load time benchmarking with multiple runs.
- 🤖 **Technical SEO:** Robots.txt and Sitemap presence detection.
- 📱 **Mobile Optimization:** Viewport meta tag check for mobile-friendliness.
- 📊 **SEO Score:** Generates a 0–100 SEO score with improvement suggestions.
- 💾 **Exportable Reports:** Saves results as JSON and styled HTML.
- 🛠 **Customizable Logging:** Adjustable log levels (DEBUG, INFO, WARNING, ERROR).

---

## ⚠️ Legal and Ethical Disclaimer
> **DISCLAIMER:** This tool is developed for **educational and auditing purposes**. You should only analyze websites you **own** or are **authorized** to test. Unauthorized scanning of third-party websites may be illegal and subject to penalties. The developer assumes no responsibility for misuse. **Use responsibly.**

---

## 🚀 Installation
### Prerequisites
- Python 3.8+
- `pip`
- Internet connection

### Installation on Linux / MacOS
```bash
git clone https://github.com/burakdevelopment/SEOAnalyzer
cd SEOAnalyzer
pip install -r requirements.txt
```
### Installation on Windows
- Install Python 3.8+
- Open PowerShell and run:
```bash
git clone https://github.com/burakdevelopment/SEOAnalyzer
cd SEOAnalyzer
pip install -r requirements.txt
```

## 🛠️ Usage
## Basic Command
```bash
python seoanalyzer.py --url https://awesome.com
```

## Options
- --url (required): Website to analyze:
```bash
python seoanalyzer.py --url https://awesome.com
```

- --html-report: Generates a styled HTML report alongside JSON output:
```bash
python seoanalyzer.py --url https://awesome.com --html-report
```

- --log-level: Set log verbosity (DEBUG, INFO, WARNING, ERROR):
```bash
python seoanalyzer.py --url https://awesome.com --log-level DEBUG
```

## 📊 SEO Scoring System

- The tool calculates a score from 0 to 100 based on:

- ✅ Title & meta description quality

- ✅ Heading structure

- ✅ Image alt tags

- ✅ Broken links

- ✅ Page load time

- ✅ Robots.txt & Sitemap

- ✅ Mobile optimization

- Each factor contributes to the final score, and a detailed recommendation list is included.

## 🤝 Contributing
Contributions make the open-source community an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**. Feel free to fork the repo and submit a pull request. For bug reports or feature requests, please open an "Issue".

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📜 License
This project is distributed under the MIT License. See the `LICENSE` file for more information.
