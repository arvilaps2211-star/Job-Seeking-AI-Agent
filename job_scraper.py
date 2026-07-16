import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import time
from typing import List, Dict, Any
import re
from urllib.parse import quote_plus

class JobScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
    
    def search_naukri(self, keywords: str, location: str = None, experience: str = None) -> List[Dict]:
        """Fetch real jobs from Naukri.com"""
        jobs = []
        try:
            base_url = "https://www.naukri.com"
            search_query = quote_plus(keywords)
            location_query = f"&location={quote_plus(location)}" if location else ""
            
            url = f"{base_url}/{search_query}-jobs"
            if location:
                url = f"{base_url}/{search_query}-jobs-in-{quote_plus(location)}"
            
            print(f"Fetching from Naukri: {url}")
            
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find job listings
            job_cards = soup.find_all('article', class_='jobTuple')
            
            for card in job_cards[:10]:  # Limit to 10 jobs
                try:
                    title_elem = card.find('a', class_='title')
                    company_elem = card.find('a', class_='subTitle')
                    location_elem = card.find('li', class_='location')
                    exp_elem = card.find('li', class_='experience')
                    salary_elem = card.find('li', class_='salary')
                    
                    if title_elem:
                        job = {
                            'id': f"naukri_{hash(title_elem.get('href', ''))}",
                            'title': title_elem.text.strip(),
                            'company': company_elem.text.strip() if company_elem else 'Not specified',
                            'location': location_elem.text.strip() if location_elem else location or 'Remote',
                            'experience': exp_elem.text.strip() if exp_elem else 'Not specified',
                            'salary': salary_elem.text.strip() if salary_elem else 'Not disclosed',
                            'apply_link': title_elem.get('href', ''),
                            'platform': 'Naukri',
                            'posted_date': datetime.now().strftime('%Y-%m-%d'),
                            'match_score': self.calculate_match_score(keywords, location, title_elem.text.strip())
                        }
                        
                        # Validate URL
                        if self.validate_url(job['apply_link']):
                            jobs.append(job)
                except Exception as e:
                    print(f"Error parsing Naukri job card: {e}")
                    continue
            
        except Exception as e:
            print(f"Error fetching from Naukri: {e}")
        
        return jobs
    
    def search_linkedin(self, keywords: str, location: str = None) -> List[Dict]:
        """Fetch jobs from LinkedIn"""
        jobs = []
        try:
            search_query = quote_plus(f"{keywords} {location}" if location else keywords)
            url = f"https://www.linkedin.com/jobs/search/?keywords={search_query}"
            
            if location:
                url += f"&location={quote_plus(location)}"
            
            print(f"Fetching from LinkedIn: {url}")
            
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # LinkedIn job listings
            job_cards = soup.find_all('div', class_='base-card')
            
            for card in job_cards[:10]:  # Limit to 10 jobs
                try:
                    title_elem = card.find('h3', class_='base-search-card__title')
                    company_elem = card.find('h4', class_='base-search-card__subtitle')
                    location_elem = card.find('span', class_='job-search-card__location')
                    link_elem = card.find('a', class_='base-card__full-link')
                    
                    if title_elem and link_elem:
                        job = {
                            'id': f"linkedin_{hash(link_elem.get('href', ''))}",
                            'title': title_elem.text.strip(),
                            'company': company_elem.text.strip() if company_elem else 'Not specified',
                            'location': location_elem.text.strip() if location_elem else location or 'Remote',
                            'experience': 'Not specified',  # LinkedIn doesn't show this in search
                            'salary': 'Not disclosed',
                            'apply_link': link_elem.get('href', ''),
                            'platform': 'LinkedIn',
                            'posted_date': datetime.now().strftime('%Y-%m-%d'),
                            'match_score': self.calculate_match_score(keywords, location, title_elem.text.strip())
                        }
                        
                        # Validate URL
                        if self.validate_url(job['apply_link']):
                            jobs.append(job)
                except Exception as e:
                    print(f"Error parsing LinkedIn job card: {e}")
                    continue
            
        except Exception as e:
            print(f"Error fetching from LinkedIn: {e}")
        
        return jobs
    
    def search_indeed(self, keywords: str, location: str = None) -> List[Dict]:
        """Fetch jobs from Indeed"""
        jobs = []
        try:
            search_query = quote_plus(keywords)
            location_query = f"&l={quote_plus(location)}" if location else ""
            url = f"https://in.indeed.com/jobs?q={search_query}{location_query}"
            
            print(f"Fetching from Indeed: {url}")
            
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_cards = soup.find_all('div', class_='job_seen_beacon')
            
            for card in job_cards[:10]:
                try:
                    title_elem = card.find('h2', class_='jobTitle')
                    company_elem = card.find('span', class_='companyName')
                    location_elem = card.find('div', class_='companyLocation')
                    
                    if title_elem:
                        link_elem = title_elem.find('a')
                        if link_elem:
                            job = {
                                'id': f"indeed_{hash(link_elem.get('href', ''))}",
                                'title': title_elem.text.strip(),
                                'company': company_elem.text.strip() if company_elem else 'Not specified',
                                'location': location_elem.text.strip() if location_elem else location or 'Remote',
                                'experience': 'Not specified',
                                'salary': 'Not disclosed',
                                'apply_link': f"https://in.indeed.com{link_elem.get('href', '')}",
                                'platform': 'Indeed',
                                'posted_date': datetime.now().strftime('%Y-%m-%d'),
                                'match_score': self.calculate_match_score(keywords, location, title_elem.text.strip())
                            }
                            
                            if self.validate_url(job['apply_link']):
                                jobs.append(job)
                except Exception as e:
                    print(f"Error parsing Indeed job card: {e}")
                    continue
            
        except Exception as e:
            print(f"Error fetching from Indeed: {e}")
        
        return jobs
    
    def calculate_match_score(self, keywords: str, location: str, title: str) -> int:
        """Calculate match score based on keywords and location"""
        score = 50  # Base score
        
        keywords_lower = keywords.lower().split()
        title_lower = title.lower()
        location_lower = location.lower() if location else ""
        
        # Keyword matching
        for keyword in keywords_lower:
            if keyword in title_lower:
                score += 20
        
        # Location matching (if specified)
        if location and location_lower in title_lower.lower():
            score += 15
        
        # Experience level detection
        exp_keywords = ['senior', 'lead', 'principal', 'manager', 'director']
        fresher_keywords = ['fresher', 'entry', 'junior', 'trainee', 'intern']
        
        for exp_keyword in exp_keywords:
            if exp_keyword in title_lower:
                if 'senior' in keywords_lower or 'experienced' in keywords_lower:
                    score += 10
                break
        
        for fresh_keyword in fresher_keywords:
            if fresh_keyword in title_lower:
                if 'fresher' in keywords_lower or 'entry' in keywords_lower:
                    score += 10
                break
        
        return min(score, 100)
    
    def validate_url(self, url: str) -> bool:
        """Validate if URL is accessible"""
        if not url or not url.startswith('http'):
            return False
        
        try:
            # Quick check without downloading entire page
            response = requests.head(url, headers=self.headers, timeout=5, allow_redirects=True)
            return response.status_code < 400
        except:
            return True  # Assume valid if we can't check
    
    def search_all_platforms(self, keywords: str, location: str = None) -> List[Dict]:
        """Search jobs from all platforms"""
        all_jobs = []
        
        # Search from different platforms
        naukri_jobs = self.search_naukri(keywords, location)
        linkedin_jobs = self.search_linkedin(keywords, location)
        indeed_jobs = self.search_indeed(keywords, location)
        
        # Combine all jobs
        all_jobs.extend(naukri_jobs)
        all_jobs.extend(linkedin_jobs)
        all_jobs.extend(indeed_jobs)
        
        # Remove duplicates based on title and company
        unique_jobs = []
        seen = set()
        
        for job in all_jobs:
            identifier = f"{job['title']}_{job['company']}"
            if identifier not in seen:
                seen.add(identifier)
                unique_jobs.append(job)
        
        # Sort by match score
        unique_jobs.sort(key=lambda x: x['match_score'], reverse=True)
        
        return unique_jobs[:20]  # Return top 20 jobs