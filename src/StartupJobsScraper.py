from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import time
import json
from datetime import datetime
import re

class StartupJobsScraper:
    def __init__(self):
        self.base_url = "https://www.startupjobs.cz/nabidky"
        self.filters = {
            'lokalita': 'Brno:49.193878:16.606107:20km',
            'pracovni-rezim': 'hybrid,onsite,remote'
        }
        self.url = f"{self.base_url}?{'&'.join(f'{k}={v}' for k, v in self.filters.items())}"
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    def accept_cookies(self):
        """Handle the cookie consent banner"""
        try:
            cookie_accept = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'button.cky-btn.cky-btn-accept'))
            )
            cookie_accept.click()
            time.sleep(1)
        except Exception as e:
            print(f"Cookie banner handling failed: {e}")

    def load_all_jobs(self):
        """Click the 'Load More' button until all jobs are loaded"""
        while True:
            try:
                load_more_button = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[type="button"][state="done"]'))
                )
                
                current_jobs = len(self.driver.find_elements(By.CSS_SELECTOR, 'a.group'))
                
                self.driver.execute_script("arguments[0].scrollIntoView(true);", load_more_button)
                time.sleep(1)
                
                self.driver.execute_script("arguments[0].click();", load_more_button)
                
                WebDriverWait(self.driver, 10).until(
                    lambda driver: len(driver.find_elements(By.CSS_SELECTOR, 'a.group')) > current_jobs
                )
                
                time.sleep(1)
                
            except TimeoutException:
                print("No more jobs to load")
                break
            except Exception as e:
                print(f"Error loading more jobs: {e}")
                break

    def extract_skills_from_detail_page(self, job_url):
        """Extract skills from a job's detail page"""
        try:
            self.driver.get(job_url)
            
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div.label-sm.mb-1.text-neutral-400'))
            )
            
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'aside.relative.col-span-12'))
                )
                print("Right side panel loaded")
                
                time.sleep(3)
            except Exception as e:
                print(f"Error waiting for right side panel: {e}")
            
            right_panel = None
            try:
                right_panel = self.driver.find_element(By.CSS_SELECTOR, 'aside.relative.col-span-12')
                print("Found right side panel")
            except Exception as e:
                print(f"Error finding right side panel: {e}")
                right_panel = self.driver.find_element(By.TAG_NAME, "body")
                print("Using body as fallback")
            
            key_skills = []
            try:
                co_pozadujeme_section = None
                try:
                    co_pozadujeme_section = right_panel.find_element(By.XPATH, ".//button[contains(., 'Co požadujeme')]/..")
                    print("Found 'Co požadujeme' section")
                except Exception as e:
                    print(f"Error finding 'Co požadujeme' section: {e}")
                
                if co_pozadujeme_section:
                    key_skills_heading = None
                    try:
                        key_skills_heading = co_pozadujeme_section.find_element(By.XPATH, ".//div[contains(@class, 'label-sm') and contains(text(), 'Klíčové dovednosti')]")
                        print("Found key skills heading")
                    except Exception as e:
                        print(f"Error finding key skills heading: {e}")
                    
                    if key_skills_heading:
                        key_skills_container = key_skills_heading.find_element(By.XPATH, "./following-sibling::div[contains(@class, 'flex')]")
                        print("Found key skills container")
                        
                        key_skills_elements = key_skills_container.find_elements(By.CSS_SELECTOR, "div.label-base")
                        print(f"Found {len(key_skills_elements)} key skill elements")
                        
                        for skill in key_skills_elements:
                            skill_text = skill.text.strip()
                            if skill_text:
                                print(f"Adding key skill: {skill_text}")
                                key_skills.append(skill_text)
                    else:
                        print("Could not find key skills heading")
                else:
                    print("Could not find 'Co požadujeme' section")
                
            except Exception as e:
                print(f"Error extracting key skills: {e}")
            
            other_skills = []
            try:
                co_pozadujeme_section = None
                if not key_skills:
                    try:
                        co_pozadujeme_section = right_panel.find_element(By.XPATH, ".//button[contains(., 'Co požadujeme')]/..")
                        print("Found 'Co požadujeme' section for other skills")
                    except Exception as e:
                        print(f"Error finding 'Co požadujeme' section for other skills: {e}")
                
                if co_pozadujeme_section:
                    other_skills_heading = None
                    try:
                        other_skills_heading = co_pozadujeme_section.find_element(By.XPATH, ".//div[contains(@class, 'label-sm') and contains(text(), 'Další dovednosti')]")
                        print("Found other skills heading")
                    except Exception as e:
                        print(f"Error finding other skills heading: {e}")
                    
                    if other_skills_heading:
                        other_skills_container = other_skills_heading.find_element(By.XPATH, "./following-sibling::div[contains(@class, 'flex')]")
                        print("Found other skills container")
                        
                        other_skills_elements = other_skills_container.find_elements(By.CSS_SELECTOR, "div.label-base")
                        print(f"Found {len(other_skills_elements)} other skill elements")
                        
                        for skill in other_skills_elements:
                            skill_text = skill.text.strip()
                            if skill_text:
                                print(f"Adding other skill: {skill_text}")
                                other_skills.append(skill_text)
                    else:
                        print("Could not find other skills heading")
                else:
                    print("Could not find 'Co požadujeme' section for other skills")
                
            except Exception as e:
                print(f"Error extracting other skills: {e}")
            
            if not key_skills and not other_skills:
                print("No skills found with specific headings, trying a more general approach")
                try:
                    all_label_elements = right_panel.find_elements(By.CSS_SELECTOR, "div.label-base")
                    print(f"Found {len(all_label_elements)} potential skill elements")
                    
                    all_headings = right_panel.find_elements(By.CSS_SELECTOR, "div.label-sm.mb-1.text-neutral-400")
                    print(f"Found {len(all_headings)} potential headings")
                    
                    for heading in all_headings:
                        heading_text = heading.text.strip().lower()
                        print(f"Checking heading: {heading_text}")
                        
                        if any(keyword in heading_text for keyword in ["dovednosti", "skills", "technologie", "technologies", "znalosti", "knowledge"]):
                            print(f"Found potential skill heading: {heading_text}")
                            
                            try:
                                container = heading.find_element(By.XPATH, "./following-sibling::div[contains(@class, 'flex')]")
                                skill_elements = container.find_elements(By.CSS_SELECTOR, "div.label-base")
                                
                                if skill_elements:
                                    print(f"Found {len(skill_elements)} skills after heading: {heading_text}")
                                    
                                    is_key_skills = any(keyword in heading_text for keyword in ["klíčové", "key", "required", "core", "essential"])
                                    
                                    for skill in skill_elements:
                                        skill_text = skill.text.strip()
                                        if skill_text and len(skill_text) < 50:
                                            if is_key_skills:
                                                print(f"Adding key skill: {skill_text}")
                                                key_skills.append(skill_text)
                                            else:
                                                print(f"Adding other skill: {skill_text}")
                                                other_skills.append(skill_text)
                            except Exception as e:
                                print(f"Error extracting skills after heading {heading_text}: {e}")
                except Exception as e:
                    print(f"Error in general approach: {e}")
            
            print(f"Key skills: {key_skills}")
            print(f"Other skills: {other_skills}")
            return {
                'key_skills': key_skills,
                'other_skills': other_skills
            }
        except Exception as e:
            print(f"Error extracting skills from {job_url}: {e}")
            return {
                'key_skills': [],
                'other_skills': []
            }

    def scrape_jobs(self):
        try:
            self.driver.get(self.url)
            
            self.accept_cookies()
            
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'a.group'))
            )
            
            self.load_all_jobs()
            
            job_listings = self.driver.find_elements(By.CSS_SELECTOR, 'a.group')
            print(f"Total jobs found: {len(job_listings)}")
            
            job_data = []
            for job in job_listings:
                try:
                    job_url = job.get_attribute('href')
                    
                    company_element = job.find_element(By.CSS_SELECTOR, 'div.line-clamp-1')
                    company_name = company_element.text.strip() if company_element else 'N/A'
                    
                    title_element = job.find_element(By.CSS_SELECTOR, 'div.text-lg')
                    title = title_element.text.replace('HOT', '').strip() if title_element else 'N/A'
                    
                    is_hot = bool(job.find_elements(By.CSS_SELECTOR, 'div.bg-red-500'))
                    
                    details_elements = job.find_elements(By.CSS_SELECTOR, 'ul li')
                    details = [detail.text.strip() for detail in details_elements]
                    
                    job_data.append({
                        'url': job_url,
                        'title': title,
                        'company': company_name,
                        'details': details,
                        'is_hot': is_hot
                    })
                    
                except Exception as e:
                    print(f"Error collecting job data: {e}")
                    continue
            
            jobs = []
            analyzer = JobStatisticsAnalyzer([])
            
            for job_info in job_data:
                try:
                    salary_text = next((detail for detail in job_info['details'] if 'Kč' in detail), None)
                    salary_amount = analyzer.extract_salary(job_info['details']) if salary_text else None
                    
                    title_lower = job_info['title'].lower()
                    seniority = 'Junior' if 'junior' in title_lower else \
                               'Senior' if 'senior' in title_lower else \
                               'Lead' if 'lead' in title_lower else \
                               'Mid' if ('mid' in title_lower or 'medior' in title_lower) else \
                               'Other'
                    
                    roles = ['frontend', 'backend', 'fullstack', 'devops', 'qa', 
                            'data', 'security', 'design', 'product', 'marketing', 
                            'sales', 'hr', 'customer success']
                    role = next((r for r in roles if r in title_lower), 'other')
                    
                    skills_data = self.extract_skills_from_detail_page(job_info['url'])
                    
                    details_lower = ' '.join(job_info['details']).lower()
                    work_type = 'Remote' if 'remote' in details_lower else \
                               'Hybrid' if 'hybrid' in details_lower else \
                               'On-site' if ('on-site' in details_lower or 'onsite' in details_lower) else \
                               'Unspecified'
                    
                    jobs.append({
                        'title': job_info['title'],
                        'company': job_info['company'],
                        'url': job_info['url'],
                        'details': job_info['details'],
                        'is_hot': job_info['is_hot'],
                        'salary': {
                            'text': salary_text,
                            'amount': salary_amount
                        },
                        'seniority': seniority,
                        'role': role,
                        'skills': skills_data,
                        'work_type': work_type
                    })
                    
                except Exception as e:
                    print(f"Error processing job: {e}")
                    continue
            
            if jobs:
                self.save_to_json(jobs)
            
            return jobs
            
        except Exception as e:
            print(f"Error during scraping: {e}")
            return []
        finally:
            self.driver.quit()

    def scroll_to_bottom(self):
        """Scroll to the bottom of the page to load more content if needed"""
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        while True:
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height

    def save_to_json(self, jobs, filename=None):
        """Save the scraped jobs to a JSON file with separate analysis sections"""
        if not jobs:
            print("No jobs to save")
            return

        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'startup_jobs_{timestamp}.json'

        analyzer = JobStatisticsAnalyzer(jobs)
        
        salary_stats = analyzer.analyze_salary_listings()
        seniority_stats = analyzer.analyze_seniority()
        roles_stats = analyzer.analyze_roles()
        tech_stats = analyzer.analyze_technologies()
        work_type_stats = analyzer.analyze_work_type()

        output = {
            'metadata': {
                'scrape_date': datetime.now().isoformat(),
                'total_jobs': len(jobs),
                'source_url': self.url
            },
            'jobs': jobs,
            'analysis': {
                'salary_statistics': salary_stats,
                'seniority_distribution': seniority_stats,
                'roles_distribution': roles_stats,
                'technology_distribution': tech_stats,
                'work_type_distribution': work_type_stats
            }
        }

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(output, f, ensure_ascii=False, indent=2)
            print(f"Successfully saved {len(jobs)} jobs to {filename}")
        except Exception as e:
            print(f"Error saving to JSON: {e}")

class JobStatisticsAnalyzer:
    def __init__(self, jobs_data):
        self.jobs = jobs_data['jobs'] if isinstance(jobs_data, dict) else jobs_data
        
    def analyze_salary_listings(self):
        """Analyze how many jobs have salary information"""
        jobs_with_salary = sum(1 for job in self.jobs 
                             if any('Kč' in detail for detail in job['details']))
        return {
            'total_jobs': len(self.jobs),
            'jobs_with_salary': jobs_with_salary,
            'percentage_with_salary': round((jobs_with_salary / len(self.jobs)) * 100, 2)
        }
    
    def analyze_seniority(self):
        """Analyze job seniority levels"""
        seniority_levels = {
            'Junior': 0,
            'Senior': 0,
            'Lead': 0,
            'Mid': 0,
            'Other': 0
        }
        
        for job in self.jobs:
            seniority_levels[job['seniority']] += 1
                
        return seniority_levels
    
    def analyze_roles(self):
        """Analyze job roles"""
        roles = {
            'frontend': 0, 'backend': 0, 'fullstack': 0, 'devops': 0, 'qa': 0, 
            'data': 0, 'security': 0, 'design': 0, 'product': 0,
            'marketing': 0, 'sales': 0, 'hr': 0, 'customer success': 0, 'other': 0
        }
        
        for job in self.jobs:
            roles[job['role']] += 1
        
        return {k: v for k, v in roles.items() if v > 0}
    
    def analyze_technologies(self):
        """Analyze technologies and skills from job detail pages"""
        all_skills = {}
        
        for job in self.jobs:
            for skill in job['skills']['key_skills']:
                if skill in all_skills:
                    all_skills[skill]['count'] += 1
                    all_skills[skill]['key_skill_count'] += 1
                else:
                    all_skills[skill] = {
                        'count': 1,
                        'key_skill_count': 1,
                        'other_skill_count': 0
                    }
            
            for skill in job['skills']['other_skills']:
                if skill in all_skills:
                    all_skills[skill]['count'] += 1
                    all_skills[skill]['other_skill_count'] += 1
                else:
                    all_skills[skill] = {
                        'count': 1,
                        'key_skill_count': 0,
                        'other_skill_count': 1
                    }
        
        sorted_skills = sorted(all_skills.items(), key=lambda x: x[1]['count'], reverse=True)
        
        result = {}
        for skill, stats in sorted_skills:
            result[skill] = {
                'total_count': stats['count'],
                'key_skill_count': stats['key_skill_count'],
                'other_skill_count': stats['other_skill_count']
            }
        
        return result
    
    def analyze_work_type(self):
        """Analyze work arrangements (remote, hybrid, onsite)"""
        work_types = {
            'Remote': 0,
            'Hybrid': 0,
            'On-site': 0,
            'Unspecified': 0
        }
        
        for job in self.jobs:
            work_types[job['work_type']] += 1
                
        return work_types
    
    def generate_full_report(self):
        """Generate a complete statistical report"""
        return {
            'salary_statistics': self.analyze_salary_listings(),
            'seniority_distribution': self.analyze_seniority(),
            'roles_distribution': self.analyze_roles(),
            'technology_distribution': self.analyze_technologies(),
            'work_type_distribution': self.analyze_work_type()
        }

    def get_highest_paying_jobs(self, limit=3):
        """Get jobs with highest listed salaries"""
        jobs_with_salary = []
        
        for job in self.jobs:
            salary = self.extract_salary(job['details'])
            if salary > 0:
                salary_text = next((detail for detail in job['details'] if 'Kč' in detail), 'N/A')
                jobs_with_salary.append({
                    'title': job['title'],
                    'company': job['company'],
                    'salary': salary,
                    'salary_text': salary_text,
                    'url': job['url'],
                    'details': job['details']
                })
        
        sorted_jobs = sorted(jobs_with_salary, key=lambda x: x['salary'], reverse=True)
        
        return sorted_jobs[:limit]

    def extract_salary(self, details):
        """Extract salary amount from job details"""
        for detail in details:
            if 'Kč' in detail:
                numbers = re.findall(r'\d+\s*\d*', detail)
                if numbers:
                    try:
                        salaries = [int(''.join(num.split())) for num in numbers]
                        return max(salaries)
                    except ValueError:
                        continue
        return None

def main():
    scraper = StartupJobsScraper()
    results = scraper.scrape_jobs()

    if results:
        analyzer = JobStatisticsAnalyzer(results)
        stats = analyzer.generate_full_report()
        
        print("\nJob Market Statistics:")
        print("\nSalary Information:")
        print(f"- Total jobs scraped: {stats['salary_statistics']['total_jobs']}")

if __name__ == "__main__":
    main()

