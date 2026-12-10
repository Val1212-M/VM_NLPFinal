"""Generate the synthetic part of data/postings_sample.jsonl (curation tool, run manually).

The postings are realistic *synthetic* job ads (source "synthetic", license "project"):
fictional companies, real city names, no personal data. A fixed random seed makes the output
reproducible. The skills inserted into each posting are written to tests/gold/postings_gold.jsonl
so qa-engineer can measure extraction precision/recall (knowledge/qa-engineer/nlp-eval.md).

Hand-written postings live in data/postings_handwritten.jsonl and are appended unchanged.

Usage:  python scripts/generate_postings.py
"""

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED = 20261210
N_PER_FAMILY = 30

# How a canonical skill id is written in text. A list = random choice (aliases included on purpose).
DISPLAY = {
    "python": ["Python"], "sql": ["SQL"], "r": ["R"], "go": ["Go", "Golang"], "c++": ["C++"], "c#": ["C#"],
    "java": ["Java"], "javascript": ["JavaScript", "JavaScript", "JS"], "typescript": ["TypeScript"],
    "scala": ["Scala"], "bash": ["Bash", "shell scripting"], "vba": ["VBA"], "excel": ["Excel", "Microsoft Excel", "Excel"],
    "tableau": ["Tableau"], "power bi": ["Power BI", "Power BI", "PowerBI"], "looker": ["Looker", "Looker Studio"],
    "statistics": ["statistics", "statistical analysis", "statistical modeling"],
    "data visualization": ["data visualization", "data visualisation"], "a/b testing": ["A/B testing", "A/B tests", "split testing"],
    "google analytics": ["Google Analytics", "GA4"], "data cleaning": ["data cleaning", "data wrangling"],
    "communication": ["communication skills", "communication", "written and verbal communication"],
    "stakeholder management": ["stakeholder management"], "postgresql": ["PostgreSQL", "Postgres"],
    "snowflake": ["Snowflake"], "pandas": ["pandas"], "numpy": ["NumPy"], "scikit-learn": ["scikit-learn", "sklearn"],
    "tensorflow": ["TensorFlow"], "pytorch": ["PyTorch"], "deep learning": ["deep learning"],
    "machine learning": ["machine learning", "machine learning", "ML", "machine-learning"],
    "natural language processing": ["natural language processing", "NLP"], "experimental design": ["experimental design"],
    "spark": ["Spark", "Apache Spark", "PySpark"], "aws": ["AWS", "AWS", "Amazon Web Services"],
    "jupyter": ["Jupyter", "Jupyter notebooks"], "git": ["Git", "Git", "GitHub"], "xgboost": ["XGBoost"],
    "time series": ["time series analysis", "forecasting", "time series"], "computer vision": ["computer vision"],
    "airflow": ["Airflow", "Apache Airflow"], "kafka": ["Kafka", "Apache Kafka"], "gcp": ["GCP", "Google Cloud Platform", "Google Cloud"],
    "azure": ["Azure", "Microsoft Azure"], "databricks": ["Databricks"], "dbt": ["dbt"], "etl": ["ETL", "ETL/ELT", "ETL pipelines"],
    "data modeling": ["data modeling", "data modelling"], "docker": ["Docker"], "kubernetes": ["Kubernetes", "Kubernetes", "K8s"],
    "terraform": ["Terraform"], "hadoop": ["Hadoop"], "bigquery": ["BigQuery"], "redshift": ["Redshift", "Amazon Redshift"],
    "data warehousing": ["data warehousing", "data warehouse"], "ci/cd": ["CI/CD", "CI/CD pipelines", "continuous integration"],
    "mlops": ["MLOps"], "large language models": ["large language models", "LLMs"], "model deployment": ["model deployment"],
    "feature engineering": ["feature engineering"], "mlflow": ["MLflow"], "hugging face": ["Hugging Face"],
    "node.js": ["Node.js", "NodeJS"], "mysql": ["MySQL"], "mongodb": ["MongoDB"], "redis": ["Redis"],
    "rest api": ["REST APIs", "RESTful APIs", "RESTful services"], "microservices": ["microservices"],
    "linux": ["Linux", "Linux", "Unix"], "unit testing": ["unit testing", "unit tests"], "system design": ["system design"],
    "graphql": ["GraphQL"], ".net": [".NET", "ASP.NET"], "agile": ["Agile", "Scrum"], "react": ["React", "React", "React.js"],
    "html": ["HTML", "HTML5"], "css": ["CSS", "CSS3"], "vue.js": ["Vue.js", "Vue"], "angular": ["Angular"],
    "next.js": ["Next.js"], "redux": ["Redux"], "accessibility": ["accessibility", "WCAG"], "responsive design": ["responsive design"],
    "jest": ["Jest"], "figma": ["Figma"], "webpack": ["Webpack"], "ansible": ["Ansible"], "jenkins": ["Jenkins"],
    "github actions": ["GitHub Actions"], "prometheus": ["Prometheus"], "grafana": ["Grafana"], "networking": ["networking", "TCP/IP"],
    "helm": ["Helm"], "cloud security": ["cloud security"], "seo": ["SEO", "search engine optimization"],
    "digital marketing": ["digital marketing"], "market research": ["market research"], "salesforce": ["Salesforce"],
    "hubspot": ["HubSpot"], "presentation skills": ["presentation skills", "public speaking"], "google ads": ["Google Ads"],
    "email marketing": ["email marketing"], "customer segmentation": ["customer segmentation"], "crm": ["CRM"],
    "teamwork": ["teamwork"], "problem solving": ["problem solving", "problem-solving"], "leadership": ["leadership"],
    "collaboration": ["collaboration"], "attention to detail": ["attention to detail", "detail-oriented"],
    "time management": ["time management"], "critical thinking": ["critical thinking"], "mentoring": ["mentoring", "mentorship"],
    "storytelling": ["data storytelling", "storytelling"], "regression": ["regression analysis", "regression"],
    "hypothesis testing": ["hypothesis testing"], "business intelligence": ["business intelligence", "BI"],
    "data analysis": ["data analysis"], "data pipeline": ["data pipelines"], "data quality": ["data quality"],
    "data governance": ["data governance"], "observability": ["observability"], "serverless": ["serverless"],
    "lambda": ["AWS Lambda"], "infrastructure as code": ["infrastructure as code", "IaC"], "site reliability engineering": ["SRE"],
    "sql server": ["SQL Server"], "elasticsearch": ["Elasticsearch"], "dynamodb": ["DynamoDB"],
    "nosql": ["NoSQL"], "keras": ["Keras"], "recommender systems": ["recommender systems"], "generative ai": ["generative AI"],
    "langchain": ["LangChain"], "vector databases": ["vector databases"], "django": ["Django"], "flask": ["Flask"],
    "fastapi": ["FastAPI"], "spring boot": ["Spring Boot"], "kotlin": ["Kotlin"], "rust": ["Rust"], "copywriting": ["copywriting"],
    "social media marketing": ["social media marketing"], "marketing automation": ["marketing automation"],
    "attribution modeling": ["attribution modeling", "marketing attribution"], "jira": ["Jira"], "sas": ["SAS"],
    "spss": ["SPSS"], "google sheets": ["Google Sheets"], "dashboarding": ["dashboard development"], "cypress": ["Cypress"],
    "sem": ["SEM"], "content strategy": ["content strategy"], "pytest": ["pytest"],
    "data structures": ["data structures"], "algorithms": ["algorithms"], "tailwind css": ["Tailwind CSS"],
    "ux design": ["UI/UX"], "user research": ["user research"], "product management": ["product management"],
    "adaptability": ["adaptability"],
}

SOFT = ["communication", "teamwork", "problem solving", "leadership", "collaboration", "attention to detail",
        "time management", "critical thinking", "mentoring", "stakeholder management", "presentation skills",
        "storytelling", "adaptability"]

FAMILIES = {
    "Data Analyst": {
        "titles": ["Data Analyst", "Senior Data Analyst", "Junior Data Analyst", "Business Intelligence Analyst",
                   "Data Analyst II", "Reporting Analyst", "Product Analyst", "Operations Analyst"],
        "team": ["analytics", "business intelligence", "finance", "operations", "product"],
        "skills": {"sql": .9, "excel": .75, "tableau": .5, "power bi": .45, "python": .5, "r": .25, "statistics": .45,
                   "data visualization": .55, "a/b testing": .2, "looker": .15, "google analytics": .15, "data cleaning": .3,
                   "postgresql": .15, "snowflake": .12, "pandas": .2, "vba": .08, "business intelligence": .2,
                   "regression": .12, "data analysis": .35, "google sheets": .1, "dashboarding": .1, "sas": .06},
        "soft": {"communication": .7, "stakeholder management": .3, "attention to detail": .4, "storytelling": .2,
                 "presentation skills": .2, "problem solving": .3},
        "duties": ["Build and maintain dashboards that track weekly business performance.",
                   "Partner with finance and operations leaders to define KPIs and answer ad hoc questions.",
                   "Turn messy source data into clean, documented reporting tables.",
                   "Investigate trends and anomalies and explain what is driving them.",
                   "Present findings to non-technical audiences and recommend next steps.",
                   "Automate recurring reports so the team spends less time on manual work.",
                   "Own the monthly business review deck for the leadership team."],
    },
    "Data Scientist": {
        "titles": ["Data Scientist", "Senior Data Scientist", "Lead Data Scientist", "Data Scientist II",
                   "Applied Scientist", "Principal Data Scientist", "Junior Data Scientist"],
        "team": ["data science", "growth", "risk", "pricing", "research"],
        "skills": {"python": .95, "sql": .75, "machine learning": .85, "statistics": .65, "r": .3, "pandas": .45,
                   "numpy": .3, "scikit-learn": .45, "tensorflow": .25, "pytorch": .3, "deep learning": .3,
                   "natural language processing": .22, "a/b testing": .3, "experimental design": .2, "spark": .22,
                   "aws": .25, "jupyter": .25, "data visualization": .3, "git": .25, "xgboost": .15, "time series": .2,
                   "computer vision": .1, "hypothesis testing": .15, "regression": .2, "recommender systems": .08,
                   "large language models": .1, "keras": .06},
        "soft": {"communication": .65, "storytelling": .2, "collaboration": .3, "critical thinking": .25,
                 "problem solving": .3, "mentoring": .15},
        "duties": ["Design, train and evaluate predictive models that ship to production.",
                   "Frame ambiguous business problems as measurable analytical questions.",
                   "Run experiments and quantify the impact of product changes.",
                   "Work with engineers to put models into production and monitor their performance.",
                   "Communicate results and uncertainty clearly to product and business partners.",
                   "Explore large datasets to find new opportunities for the business.",
                   "Review the modeling work of other scientists and share best practices."],
    },
    "Data Engineer": {
        "titles": ["Data Engineer", "Senior Data Engineer", "Analytics Engineer", "Big Data Engineer",
                   "Data Platform Engineer", "Staff Data Engineer", "Junior Data Engineer"],
        "team": ["data platform", "data engineering", "analytics engineering", "infrastructure"],
        "skills": {"python": .85, "sql": .9, "spark": .55, "airflow": .5, "kafka": .35, "aws": .5, "gcp": .22,
                   "azure": .22, "snowflake": .35, "databricks": .28, "dbt": .32, "etl": .55, "data modeling": .45,
                   "docker": .3, "kubernetes": .15, "scala": .22, "java": .18, "postgresql": .25, "terraform": .12,
                   "git": .3, "hadoop": .12, "bigquery": .22, "redshift": .18, "data warehousing": .4, "ci/cd": .18,
                   "data quality": .25, "data pipeline": .35, "data governance": .1, "nosql": .1},
        "soft": {"communication": .45, "collaboration": .35, "problem solving": .35, "attention to detail": .2,
                 "mentoring": .12},
        "duties": ["Design, build and operate reliable batch and streaming pipelines.",
                   "Model raw event data into well-documented tables that analysts trust.",
                   "Improve the performance and cost of our warehouse workloads.",
                   "Add tests, alerting and data quality checks to critical datasets.",
                   "Work with analysts and data scientists to understand their data needs.",
                   "Own ingestion from third-party sources and internal services.",
                   "Participate in an on-call rotation for the data platform."],
    },
    "Machine Learning Engineer": {
        "titles": ["Machine Learning Engineer", "Senior Machine Learning Engineer", "ML Engineer", "MLOps Engineer",
                   "Staff Machine Learning Engineer", "NLP Engineer", "Computer Vision Engineer"],
        "team": ["machine learning", "ML platform", "search", "personalization", "applied AI"],
        "skills": {"python": .95, "machine learning": .9, "pytorch": .55, "tensorflow": .4, "docker": .5,
                   "kubernetes": .4, "mlops": .4, "aws": .4, "gcp": .22, "deep learning": .5,
                   "natural language processing": .28, "computer vision": .22, "large language models": .3, "sql": .35,
                   "spark": .22, "ci/cd": .3, "git": .35, "c++": .18, "model deployment": .35, "feature engineering": .28,
                   "mlflow": .2, "hugging face": .18, "go": .08, "generative ai": .15, "vector databases": .08,
                   "langchain": .06, "scikit-learn": .2},
        "soft": {"communication": .45, "collaboration": .35, "problem solving": .3, "mentoring": .15},
        "duties": ["Build and maintain training and inference pipelines for production models.",
                   "Reduce model latency and serving cost without hurting quality.",
                   "Work closely with scientists to turn prototypes into robust services.",
                   "Monitor model performance and data drift and respond to regressions.",
                   "Contribute to our internal ML platform and tooling.",
                   "Evaluate new model architectures and decide what is worth adopting."],
    },
    "Software Engineer": {
        "titles": ["Software Engineer", "Senior Software Engineer", "Backend Engineer", "Backend Software Engineer",
                   "Software Engineer II", "Staff Software Engineer", "Full Stack Engineer", "Junior Software Engineer"],
        "team": ["payments", "platform", "core services", "checkout", "identity", "search"],
        "skills": {"java": .4, "python": .45, "go": .28, "node.js": .28, "typescript": .25, "sql": .45,
                   "postgresql": .35, "mysql": .18, "mongodb": .18, "redis": .28, "rest api": .5, "microservices": .4,
                   "docker": .45, "kubernetes": .35, "aws": .45, "ci/cd": .4, "git": .5, "linux": .3, "unit testing": .3,
                   "system design": .28, "graphql": .12, "c#": .14, ".net": .1, "kafka": .18, "agile": .3,
                   "spring boot": .1, "django": .08, "kotlin": .06, "rust": .06, "data structures": .12,
                   "algorithms": .1, "javascript": .15},
        "soft": {"communication": .45, "collaboration": .4, "problem solving": .35, "mentoring": .2, "teamwork": .2},
        "duties": ["Design, build and run backend services used by millions of customers.",
                   "Write clean, well-tested code and review the code of your teammates.",
                   "Own features end to end, from design document to production rollout.",
                   "Improve reliability, latency and observability of our services.",
                   "Work with product managers and designers to scope new features.",
                   "Participate in on-call and help us learn from incidents."],
    },
    "Frontend Engineer": {
        "titles": ["Frontend Engineer", "Senior Frontend Engineer", "Front End Developer", "UI Engineer",
                   "Frontend Software Engineer", "Web Developer", "Junior Frontend Developer"],
        "team": ["web", "design systems", "growth", "customer experience"],
        "skills": {"javascript": .85, "typescript": .55, "react": .65, "html": .7, "css": .7, "vue.js": .18,
                   "angular": .18, "node.js": .3, "next.js": .18, "redux": .18, "git": .45, "rest api": .35,
                   "graphql": .22, "accessibility": .35, "responsive design": .32, "jest": .22, "figma": .28,
                   "webpack": .12, "unit testing": .25, "agile": .25, "cypress": .1, "tailwind css": .1, "ux design": .1},
        "soft": {"communication": .45, "collaboration": .4, "attention to detail": .35, "teamwork": .2},
        "duties": ["Build fast, accessible user interfaces for our web application.",
                   "Work closely with designers to turn mockups into polished features.",
                   "Maintain and extend our shared component library.",
                   "Improve page performance and Core Web Vitals.",
                   "Write tests and review pull requests from other engineers.",
                   "Help shape our frontend architecture and coding standards."],
    },
    "DevOps Engineer": {
        "titles": ["DevOps Engineer", "Senior DevOps Engineer", "Site Reliability Engineer", "Cloud Engineer",
                   "Platform Engineer", "Infrastructure Engineer", "Cloud Infrastructure Engineer"],
        "team": ["infrastructure", "platform", "reliability", "cloud operations"],
        "skills": {"aws": .7, "azure": .3, "gcp": .25, "terraform": .55, "kubernetes": .65, "docker": .65,
                   "ci/cd": .65, "linux": .6, "bash": .45, "python": .45, "ansible": .28, "jenkins": .28,
                   "github actions": .28, "prometheus": .28, "grafana": .28, "go": .18, "networking": .28, "git": .45,
                   "helm": .18, "cloud security": .18, "observability": .15, "infrastructure as code": .2,
                   "serverless": .08, "lambda": .08, "site reliability engineering": .06},
        "soft": {"communication": .4, "collaboration": .35, "problem solving": .35, "time management": .12},
        "duties": ["Build and operate the cloud infrastructure that runs our products.",
                   "Automate provisioning, deployments and routine operations.",
                   "Improve monitoring, alerting and incident response.",
                   "Keep our systems secure, patched and cost-efficient.",
                   "Help development teams ship safely and frequently.",
                   "Participate in an on-call rotation and lead post-incident reviews."],
    },
    "Marketing Analyst": {
        "titles": ["Marketing Analyst", "Senior Marketing Analyst", "Digital Marketing Analyst", "Growth Marketing Analyst",
                   "Marketing Data Analyst", "SEO Analyst", "Marketing Operations Analyst"],
        "team": ["marketing", "growth", "brand", "demand generation", "lifecycle marketing"],
        "skills": {"excel": .75, "google analytics": .6, "sql": .45, "tableau": .3, "power bi": .2, "seo": .35,
                   "a/b testing": .4, "python": .15, "r": .1, "digital marketing": .45, "market research": .35,
                   "data visualization": .3, "salesforce": .2, "hubspot": .22, "statistics": .25, "google ads": .25,
                   "email marketing": .2, "customer segmentation": .2, "crm": .15, "looker": .12, "sem": .12,
                   "attribution modeling": .1, "social media marketing": .12, "marketing automation": .1,
                   "content strategy": .08, "copywriting": .06},
        "soft": {"communication": .7, "presentation skills": .35, "storytelling": .2, "attention to detail": .3,
                 "collaboration": .3, "time management": .15},
        "duties": ["Measure the performance of campaigns across paid, owned and earned channels.",
                   "Build weekly reports on acquisition, conversion and retention.",
                   "Design and analyse experiments on landing pages and emails.",
                   "Partner with the brand and product marketing teams on launch plans.",
                   "Size new markets and segments and recommend where to invest.",
                   "Keep our campaign tracking and UTM conventions clean and consistent."],
    },
}

COMPANIES = [
    ("Northwind Analytics", "a retail analytics company"), ("Bluefin Health", "a digital health provider"),
    ("Cedarline Logistics", "a freight and logistics platform"), ("Harborview Bank", "a regional bank"),
    ("Lumen Grid Energy", "a renewable energy operator"), ("Quillstone Software", "a B2B software company"),
    ("Brightpath Learning", "an online education company"), ("Ridgeway Insurance", "an insurance carrier"),
    ("Copperleaf Foods", "a consumer food brand"), ("Atlas Mobility", "an electric scooter and bike network"),
    ("Silverpine Media", "a streaming media company"), ("Orchid Biotech", "a biotechnology startup"),
    ("Trellis Commerce", "an e-commerce marketplace"), ("Granite Peak Games", "a mobile games studio"),
    ("Meridian Travel", "an online travel agency"), ("Foxglove Security", "a cybersecurity firm"),
    ("Juniper Lane Realty", "a real estate platform"), ("Pacific Crest Telecom", "a telecommunications provider"),
    ("Willow Finance", "a personal finance app"), ("Kestrel Robotics", "an industrial robotics company"),
    ("Marigold Retail Group", "a national retail chain"), ("Ironbridge Manufacturing", "a manufacturing company"),
    ("Sundial Public Health Institute", "a nonprofit research institute"), ("Nimbus Cloudworks", "a cloud hosting provider"),
    ("Evergreen Pharmacy", "a pharmacy chain"), ("Tidewater Shipping", "a shipping company"),
    ("Starling Payments", "a payments processor"), ("Lighthouse Legal Tech", "a legal technology company"),
    ("Redwood Civic Data", "a government technology vendor"), ("Aurora Fashion House", "an apparel retailer"),
    ("Pinecone Labs", "an AI research lab"), ("Cobalt Automotive", "an automotive supplier"),
    ("Hollow Oak Hospitality", "a hotel group"), ("Summit Ridge Outdoor", "an outdoor gear brand"),
    ("Vantage Point Consulting", "a management consulting firm"), ("Beacon Street Capital", "an investment firm"),
]

LOCATIONS = [
    ("Austin", "Texas"), ("Seattle", "Washington"), ("Chicago", "Illinois"), ("Boston", "Massachusetts"),
    ("Denver", "Colorado"), ("Atlanta", "Georgia"), ("New York", "New York"), ("San Francisco", "California"),
    ("Los Angeles", "California"), ("San Diego", "California"), ("Portland", "Oregon"), ("Minneapolis", "Minnesota"),
    ("Raleigh", "North Carolina"), ("Pittsburgh", "Pennsylvania"), ("Philadelphia", "Pennsylvania"),
    ("Phoenix", "Arizona"), ("Dallas", "Texas"), ("Miami", "Florida"), ("Nashville", "Tennessee"),
    ("Salt Lake City", "Utah"), ("Toronto", "Canada"), ("London", "United Kingdom"), ("Dublin", "Ireland"),
    ("Berlin", "Germany"), ("Amsterdam", "the Netherlands"),
]

INTROS = [
    "{company}, {desc} based in {city}, {region}, is hiring {a_title} to join our {team} team.",
    "We are looking for {a_title} to join the {team} team at {company} in {city}, {region}.",
    "{company} is {desc}. Our {team} team in {city} is growing and we need {a_title}.",
    "About the role: as {a_title} at {company}, you will be part of the {team} group in our {city} office.",
    "Join {company}, {desc}, as {a_title}. This role sits on the {team} team and is based in {city}, {region}.",
    "{company} ({desc}) is searching for {a_title} for its {city}, {region} office.",
]
MODES = ["This is a hybrid role with three days a week in our {city} office.",
         "This position is fully remote within the United States.", "This role is on-site in {city}.",
         "Remote-friendly: you can work from anywhere in {region} or from our {city} hub.",
         "Hybrid schedule, two days per week in the office."]
REQ_FORMS = [
    "Proficiency in {list}.", "Hands-on experience with {list}.", "Strong skills in {list}.",
    "You have worked with {list} in a professional setting.", "Solid working knowledge of {list}.",
    "Experience using {list} to solve real business problems.", "Comfortable with {list}.",
]
NICE_FORMS = ["Familiarity with {list} is a plus.", "Bonus points for {list}.", "Nice to have: {list}.",
              "Exposure to {list} is helpful but not required."]
SOFT_FORMS = ["Excellent {list}.", "We value {list}.", "You bring {list} to everything you do.",
              "Strong {list}."]
BENEFITS = ["We offer health, dental and vision insurance, a 401(k) match and generous paid time off.",
            "Benefits include a learning budget, parental leave and flexible hours.",
            "We provide equity, comprehensive health benefits and a home office stipend.",
            "Perks include paid volunteer days, wellness reimbursement and an annual conference budget."]
EEO = ["{company} is an equal opportunity employer and values diversity.",
       "We are an equal opportunity employer. All qualified applicants will receive consideration for employment.",
       "{company} is committed to building a diverse and inclusive team."]
# Realistic phrases containing ambiguous words that are NOT skills (tests precision honestly).
DISTRACTORS = [
    "You will report to the VP of R&D.", "You will present insights to the C-suite.",
    "You will excel in a fast-paced, collaborative environment.", "Help shape our go-to-market strategy.",
    "Go above and beyond for our customers.", "Ideas that spark curiosity are always welcome.",
    "Partner with our C-level executives on planning.",
]


def article(title):
    """'an Operations Analyst', 'an ML Engineer', 'a UI Engineer'."""
    first = title.split()[0]
    vowel = first[0] in "AEIOU" and not first.startswith(("UI", "U"))
    return ("an " if vowel or first in {"ML", "MLOps", "NLP", "SEO"} else "a ") + title


def join_list(items):
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def pick(rng, weights):
    return [s for s, w in sorted(weights.items()) if rng.random() < w]


def salary(rng, family):
    base = {"Data Analyst": 70, "Marketing Analyst": 65, "Frontend Engineer": 105}.get(family, 115)
    lo = base + rng.randrange(0, 40, 5)
    return f"The salary range for this role is ${lo},000 - ${lo + rng.randrange(20, 50, 5)},000 per year."


def make_posting(rng, idx, family, spec):
    company, desc = rng.choice(COMPANIES)
    city, region = rng.choice(LOCATIONS)
    title = rng.choice(spec["titles"])
    team = rng.choice(spec["team"])
    skills = pick(rng, spec["skills"])
    while len(skills) < 4:
        skills = sorted(set(skills) | {rng.choice(sorted(spec["skills"]))})
    soft = pick(rng, spec["soft"]) or [rng.choice(sorted(spec["soft"]))]
    rng.shuffle(skills)
    n_nice = max(1, len(skills) // 3) if len(skills) > 4 else 0
    must, nice = skills[: len(skills) - n_nice], skills[len(skills) - n_nice:]

    def show(s):
        return rng.choice(DISPLAY[s])

    parts = [rng.choice(INTROS).format(company=company, desc=desc, city=city, region=region, title=title, team=team,
                                         a_title=article(title))]
    parts.append("What you will do:")
    parts += ["- " + d for d in rng.sample(spec["duties"], k=rng.randint(3, 5))]
    parts.append("What we are looking for:")
    chunks = [must[i:i + 3] for i in range(0, len(must), 3)]
    for c in chunks:
        parts.append("- " + rng.choice(REQ_FORMS).format(list=join_list([show(s) for s in c])))
    if nice:
        parts.append("- " + rng.choice(NICE_FORMS).format(list=join_list([show(s) for s in nice])))
    parts.append("- " + rng.choice(SOFT_FORMS).format(list=join_list([show(s) for s in soft])))
    if rng.random() < 0.18:
        parts.append(rng.choice(DISTRACTORS))
    parts.append(rng.choice(MODES).format(city=city, region=region))
    if rng.random() < 0.45:
        parts.append(salary(rng, family))
    parts.append(rng.choice(BENEFITS))
    parts.append(rng.choice(EEO).format(company=company))
    record = {
        "id": f"s{idx:03d}", "title": title, "family": family, "company": company,
        "location": f"{city}, {region}", "source": "synthetic", "license": "project",
        "text": "\n".join(parts),
    }
    gold = {"id": record["id"], "skills": sorted(set(skills) | set(soft)), "company": company,
            "city": city, "title": title}
    return record, gold


def main():
    rng = random.Random(SEED)
    records, golds = [], []
    idx = 1
    for family in sorted(FAMILIES):
        for _ in range(N_PER_FAMILY):
            r, g = make_posting(rng, idx, family, FAMILIES[family])
            records.append(r)
            golds.append(g)
            idx += 1
    hand = ROOT / "data" / "postings_handwritten.jsonl"
    hand_records = [json.loads(line) for line in hand.read_text(encoding="utf-8").splitlines() if line.strip()]
    with open(ROOT / "data" / "postings_sample.jsonl", "w", encoding="utf-8") as f:
        for r in records + hand_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(ROOT / "tests" / "gold" / "postings_gold.jsonl", "w", encoding="utf-8") as f:
        for g in golds:
            f.write(json.dumps(g, ensure_ascii=False) + "\n")
    print(f"wrote {len(records)} synthetic + {len(hand_records)} hand-written postings")


if __name__ == "__main__":
    main()
