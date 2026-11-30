---
name: hugging-face-paper-publisher
version: v2.0.0
register: bn-en
description: "Hugging Face Hub-e research papers publish ebong manage koro. Paper pages create kora, papers-ke models/datasets-er shathe link kora, authorship claim kora, ebong professional markdown-based research articles generate kora support kore."
---

# hugging-face-paper-publisher (v2.0.0)

Hugging Face Hub-e research papers publish ebong manage koro. Paper pages create kora, papers-ke models/datasets-er shathe link kora, authorship claim kora, ebong professional markdown-based research articles generate kora support kore.

## Instructions

# Overview\nAi engineer ar researcher-der jonno Hugging Face Hub-e research papers publish, manage ar link korar jonno eta complete tools dey. Eta paper creation theke publication porjonto workflow-ke streamline kore, jar moddhe arXiv integration, model/dataset linking, ar authorship management-o ache.\n\n## Integration with HF Ecosystem\n- **Paper Pages**: Hugging Face Hub-e papers index ar discover kora\n- **arXiv Integration**: arXiv ID theke automatic paper indexing\n- **Model/Dataset Linking**: Metadata-er maddhome papers-ke relevant artifacts-er sathe connect kora\n- **Authorship Verification**: Paper authorship claim ar verify kora\n- **Research Article Template**: Professional ar modern scientific papers generate kora\n\n# Version\n1.0.0\n\n# Dependencies\n- huggingface_hub>=0.26.0\n- pyyaml>=6.0.3\n- requests>=2.32.5\n- markdown>=3.5.0\n- python-dotenv>=1.2.1\n\n# Core Capabilities\n\n## 1. Paper Page Management\n- **Index Papers**: arXiv theke Hugging Face-e papers add kora\n- **Claim Authorship**: Published papers-e authorship verify ar claim kora\n- **Manage Visibility**: Profile-e konta konta paper dekhabe ta control kora\n- **Paper Discovery**: HF ecosystem-e papers khuje ber kora ar explore kora\n\n## 2. Link Papers to Artifacts\n- **Model Cards**: Model metadata-te paper citations add kora\n- **Dataset Cards**: README-er maddhome datasets-er sathe papers link kora\n- **Automatic Tagging**: Hub auto-generates arxiv:<PAPER_ID> tags\n- **Citation Management**: Thikthak attribution ar references maintain kora\n\n## 3. Research Article Creation\n- **Markdown Templates**: Professional paper formatting generate kora\n- **Modern Design**: Clean ar readable research article layouts\n- **Dynamic TOC**: Automatic table of contents generation\n- **Section Structure**: Standard scientific paper organization\n- **LaTeX Math**: Equations ar technical notation support\n\n## 4. Metadata Management\n- **YAML Frontmatter**: Thikthak model/dataset card metadata\n- **Citation Tracking**: Repositories-e paper references maintain kora\n- **Version Control**: Paper updates ar revisions track kora\n- **Multi-Paper Support**: Ekta artifact-er sathe multiple papers link kora\n\n# Usage Instructions\n\nPaper publishing operations-er jonno skill-er `scripts/`-e Python scripts dewa ache.\n\n### Prerequisites\n- Dependencies install koro: `uv add huggingface_hub pyyaml requests markdown python-dotenv`\n- Write-access token soho `HF_TOKEN` environment variable set kore nio\n- Virtual environment activate koro: `source .venv/bin/activate`

### Method 1: Index Paper from arXiv\n\narXiv theke Hugging Face Paper Pages-e ekta paper add koro.\n\n**Basic Usage:**\n```bash
python scripts/paper_manager.py index \
  --arxiv-id "2301.12345"
```\n\n**Check If Paper Exists:**\n```bash
python scripts/paper_manager.py check \
  --arxiv-id "2301.12345"
```\n\n**Direct URL Access:**\nPaper index korar jonno apnara `https://huggingface.co/papers/{arxiv-id}`-te soraSori jete paren.\n\n### Method 2: Link Paper to Model/Dataset\n\nSothik YAML metadata soho model ba dataset README-e paper references add koro.\n\n**Add to Model Card:**\n```bash
python scripts/paper_manager.py link \
  --repo-id "username/model-name" \
  --repo-type "model" \
  --arxiv-id "2301.12345"
```\n\n**Add to Dataset Card:**\n```bash
python scripts/paper_manager.py link \
  --repo-id "username/dataset-name" \
  --repo-type "dataset" \
  --arxiv-id "2301.12345"
```\n\n**Add Multiple Papers:**\n```bash
python scripts/paper_manager.py link \
  --repo-id "username/model-name" \
  --repo-type "model" \
  --arxiv-ids "2301.12345,2302.67890,2303.11111"
```\n\n**With Custom Citation:**\n```bash
python scripts/paper_manager.py link \
  --repo-id "username/model-name" \
  --repo-type "model" \
  --arxiv-id "2301.12345" \
  --citation "$(cat citation.txt)"
```\n\n#### How Linking Works\n\nApni jokhon model ba dataset README-e kono arXiv paper link add korben:\n1. Hub link theke arXiv ID extract kore\n2. Repository-te `arxiv:<PAPER_ID>` tag automatically add hoye jay\n3. Users-ra Paper Page dekhar jonno tag-e click korte pare\n4. Paper Page-e ei paper cite kora sob models/datasets dekha jay\n5. Filters ar search-er maddhome papers discover kora jay\n\n### Method 3: Claim Authorship\n\nHugging Face-e published papers-e apnar authorship verify koro.\n\n**Start Claim Process:**\n```bash
python scripts/paper_manager.py claim \
  --arxiv-id "2301.12345" \
  --email "your.email@institution.edu"
```\n\n**Manual Process:**\n1. Apnar paper-er page-e jan: `https://huggingface.co/papers/{arxiv-id}`\n2. Author list-e apnar nam khuje ber koro\n3. Apnar nam-e click kore \"Claim authorship\" select koro\n4. Admin team verification-er jonno opekkha koro\n\n**Check Authorship Status:**\n```bash
python scripts/paper_manager.py check-authorship \
  --arxiv-id "2301.12345"
```\n\n### Method 4: Manage Paper Visibility\n\nApnar public profile-e konta konta verified paper dekhabe ta control koro.\n\n**List Your Papers:**\n```bash
python scripts/paper_manager.py list-my-papers
```\n\n**Toggle Visibility:**\n```bash
python scripts/paper_manager.py toggle-visibility \
  --arxiv-id "2301.12345" \
  --show true
```\n\n**Manage in Settings:**\nProttek paper-er jonno \"Show on profile\" toggle korar jonno account settings → Papers section-e jan.\n\n### Method 5: Create Research Article\n\nModern templates use kore professional markdown-based research paper generate koro.\n\n**Create from Template:**\n```bash
python scripts/paper_manager.py create \
  --template "standard" \
  --title "Your Paper Title" \
  --output "paper.md"
```\n\n**Available Templates:**\n- `standard` - Traditional scientific paper structure\n- `modern` - Distill theke inspired clean, web-friendly format\n- `arxiv` - arXiv-style formatting\n- `ml-report` - Machine learning experiment report\n\n**Generate Complete Paper:**\n```bash
python scripts/paper_manager.py create \
  --template "modern" \
  --title "Fine-Tuning Large Language Models with LoRA" \
  --authors "Jane Doe, John Smith" \
  --abstract "$(cat abstract.txt)" \
  --output "paper.md"
```\n\n**Convert to HTML:**\n```bash
python scripts/paper_manager.py convert \
  --input "paper.md" \
  --output "paper.html" \
  --style "modern"
```\n\n### Paper Template Structure\n\n**Standard Research Paper Sections:**\n```markdown
---
title: Your Paper Title
authors: Jane Doe, John Smith
affiliations: University X, Lab Y
date: 2025-01-15
arxiv: 2301.12345
tags: [machine-learning, nlp, fine-tuning]
---

# Abstract
Brief summary of the paper...

# 1. Introduction
Background and motivation...

# 2. Related Work
Previous research and context...

# 3. Methodology
Approach and implementation...

# 4. Experiments
Setup, datasets, and procedures...

# 5. Results
Findings and analysis...

# 6. Discussion
Interpretation and implications...

# 7. Conclusion
Summary and future work...

# References
```\n\n**Modern Template Features:**\n- Dynamic table of contents\n- Web viewing-er jonno responsive design\n- Code syntax highlighting\n- Interactive figures ar charts\n- Math equation rendering (LaTeX)\n- Citation management\n- Author affiliation linking

### Commands Reference\n\n**Index Paper:**\n```bash
python scripts/paper_manager.py index --arxiv-id "2301.12345"
```\n\n**Link to Repository:**\n```bash
python scripts/paper_manager.py link \
  --repo-id "username/repo-name" \
  --repo-type "model|dataset|space" \
  --arxiv-id "2301.12345" \
  [--citation "Full citation text"] \
  [--create-pr]
```\n\n**Claim Authorship:**\n```bash
python scripts/paper_manager.py claim \
  --arxiv-id "2301.12345" \
  --email "your.email@edu"
```\n\n**Manage Visibility:**\n```bash
python scripts/paper_manager.py toggle-visibility \
  --arxiv-id "2301.12345" \
  --show true|false
```\n\n**Create Research Article:**\n```bash
python scripts/paper_manager.py create \
  --template "standard|modern|arxiv|ml-report" \
  --title "Paper Title" \
  [--authors "Author1, Author2"] \
  [--abstract "Abstract text"] \
  [--output "filename.md"]
```\n\n**Convert Markdown to HTML:**\n```bash
python scripts/paper_manager.py convert \
  --input "paper.md" \
  --output "paper.html" \
  [--style "modern|classic"]
```\n\n**Check Paper Status:**\n```bash
python scripts/paper_manager.py check --arxiv-id "2301.12345"
```\n\n**List Your Papers:**\n```bash
python scripts/paper_manager.py list-my-papers
```\n\n**Search Papers:**\n```bash
python scripts/paper_manager.py search --query "transformer attention"
```\n\n### YAML Metadata Format\n\nPapers-ke models ba datasets-er sathe link korar somoy sothik YAML frontmatter dorkar hoy:\n\n**Model Card Example:**\n```yaml
---
language:
  - en
license: apache-2.0
tags:
  - text-generation
  - transformers
  - llm
library_name: transformers
---

# Model Name

This model is based on the approach described in [Our Paper](https://arxiv.org/abs/2301.12345).

## Citation

```bibtex
@article{doe2023paper,
  title={Your Paper Title},
  author={Doe, Jane and Smith, John},
  journal={arXiv preprint arXiv:2301.12345},
  year={2023}
}
```
```\n\n**Dataset Card Example:**\n```yaml
---
language:
  - en
license: cc-by-4.0
task_categories:
  - text-generation
  - question-answering
size_categories:
  - 10K<n<100K
---

# Dataset Name

Dataset introduced in [Our Paper](https://arxiv.org/abs/2301.12345).

For more details, see the [paper page](https://huggingface.co/papers/2301.12345).
```\n\nHub automatically ei links theke arXiv IDs extract kore ar `arxiv:2301.12345` tags create kore.\n\n### Integration Examples\n\n**Workflow 1: Publish New Research**\n```bash
# 1. Create research article
python scripts/paper_manager.py create \
  --template "modern" \
  --title "Novel Fine-Tuning Approach" \
  --output "paper.md"

# 2. Edit paper.md with your content

# 3. Submit to arXiv (external process)
# Upload to arxiv.org, get arXiv ID

# 4. Index on Hugging Face
python scripts/paper_manager.py index --arxiv-id "2301.12345"

# 5. Link to your model
python scripts/paper_manager.py link \
  --repo-id "your-username/your-model" \
  --repo-type "model" \
  --arxiv-id "2301.12345"

# 6. Claim authorship
python scripts/paper_manager.py claim \
  --arxiv-id "2301.12345" \
  --email "your.email@edu"
```\n\n**Workflow 2: Link Existing Paper**\n```bash
# 1. Check if paper exists
python scripts/paper_manager.py check --arxiv-id "2301.12345"

# 2. Index if needed
python scripts/paper_manager.py index --arxiv-id "2301.12345"

# 3. Link to multiple repositories
python scripts/paper_manager.py link \
  --repo-id "username/model-v1" \
  --repo-type "model" \
  --arxiv-id "2301.12345"

python scripts/paper_manager.py link \
  --repo-id "username/training-data" \
  --repo-type "dataset" \
  --arxiv-id "2301.12345"

python scripts/paper_manager.py link \
  --repo-id "username/demo-space" \
  --repo-type "space" \
  --arxiv-id "2301.12345"
```\n\n**Workflow 3: Update Model with Paper Reference**\n```bash
# 1. Get current README
huggingface-cli download username/model-name README.md

# 2. Add paper link
python scripts/paper_manager.py link \
  --repo-id "username/model-name" \
  --repo-type "model" \
  --arxiv-id "2301.12345" \
  --citation "Full citation for the paper"

# The script will:
# - Add YAML metadata if missing
# - Insert arXiv link in README
# - Add formatted citation
# - Preserve existing content
```\n\n### Best Practices\n\n1. **Paper Indexing**\n   - arXiv-e publish howar sathe sathe papers index koro\n   - Model/dataset cards-e full citation information include koro\n   - Related repositories-e consistent paper references use koro\n\n2. **Metadata Management**\n   - Sob model/dataset cards-e YAML frontmatter add koro\n   - Sothik licensing information include koro\n   - Relevant task categories ar domains soho tag koro\n\n3. **Authorship**\n   - Jei papers-e apnake author hishebe list kora hoyeche, segulote authorship claim koro\n   - Verification-er jonno institutional email addresses use koro\n   - Paper visibility settings update rakho\n\n4. **Repository Linking**\n   - Sob relevant models, datasets, ar Spaces-er sathe papers link koro\n   - README descriptions-e paper context include koro\n   - Easy reference-er jonno BibTeX citations add koro\n\n5. **Research Articles**\n   - Projects-er vitor templates consistent vabe use koro\n   - Papers-e code ar data links include koro\n   - Share korar jonno web-friendly HTML versions generate koro\n\n### Advanced Usage\n\n**Batch Link Papers:**\n```bash
# Link multiple papers to one repository
for arxiv_id in "2301.12345" "2302.67890" "2303.11111"; do
  python scripts/paper_manager.py link \
    --repo-id "username/model-name" \
    --repo-type "model" \
    --arxiv-id "$arxiv_id"
done
```\n\n**Extract Paper Info:**\n```bash
# Get paper metadata from arXiv
python scripts/paper_manager.py info \
  --arxiv-id "2301.12345" \
  --format "json"
```\n\n**Generate Citation:**\n```bash
# Create BibTeX citation
python scripts/paper_manager.py citation \
  --arxiv-id "2301.12345" \
  --format "bibtex"
```\n\n**Validate Links:**\n```bash
# Check all paper links in a repository
python scripts/paper_manager.py validate \
  --repo-id "username/model-name" \
  --repo-type "model"
```\n\n### Error Handling\n\n- **Paper Not Found**: arXiv ID exist kore na ba ekhono index hoyni\n- **Permission Denied**: Repository-te `HF_TOKEN`-er write access nei\n- **Invalid YAML**: README frontmatter-e malformed metadata\n- **Authorship Failed**: Email paper author records-er sathe match kore na\n- **Already Claimed**: Onno kono user authorship claim kore nise\n- **Rate Limiting**: Khub kom somoy-e onek beshi API requests asheche

### Troubleshooting\n\n**Issue**: \"Paper not found on Hugging Face\"\n- **Solution**: Indexing trigger korar jonno `hf.co/papers/{arxiv-id}`-te jan\n\n**Issue**: \"Authorship claim not verified\"\n- **Solution**: Admin review-er jonno opekkha koro ba proof soho HF support-er sathe jogajog koro\n\n**Issue**: \"arXiv tag not appearing\"\n- **Solution**: README-e sothik arXiv URL format ache kina ensure koro\n\n**Issue**: \"Cannot link to repository\"\n- **Solution**: `HF_TOKEN`-er write permissions ache kina check koro\n\n**Issue**: \"Template rendering errors\"\n- **Solution**: Markdown syntax ar YAML frontmatter format check koro\n\n### Resources and References\n\n- **Hugging Face Paper Pages**: [hf.co/papers](https://huggingface.co/papers)\n- **Model Cards Guide**: [hf.co/docs/hub/model-cards](https://huggingface.co/docs/hub/en/model-cards)\n- **Dataset Cards Guide**: [hf.co/docs/hub/datasets-cards](https://huggingface.co/docs/hub/en/datasets-cards)\n- **Research Article Template**: [tfrere/research-article-template](https://huggingface.co/spaces/tfrere/research-article-template)\n- **arXiv Format Guide**: [arxiv.org/help/submit](https://arxiv.org/help/submit)\n\n### Integration with tfrere's Research Template\n\nEi skill-ti [tfrere's research article template](https://huggingface.co/spaces/tfrere/research-article-template)-ke nicher jinishgulo diye enhance kore:\n\n- Automated paper indexing workflows\n- Repository linking capabilities\n- Metadata management tools\n- Citation generation utilities\n\nApni likhar jonno tfrere's template use korte paren, tarpor Hugging Face Hub-e paper publish ar link korar jonno ei skill-ti use koro.\n\n### Common Patterns\n\n**Pattern 1: New Paper Publication**\n```bash
# Write → Publish → Index → Link
python scripts/paper_manager.py create --template modern --output paper.md
# (Submit to arXiv)
python scripts/paper_manager.py index --arxiv-id "2301.12345"
python scripts/paper_manager.py link --repo-id "user/model" --arxiv-id "2301.12345"
```\n\n**Pattern 2: Existing Paper Discovery**\n```bash
# Search → Check → Link
python scripts/paper_manager.py search --query "transformers"
python scripts/paper_manager.py check --arxiv-id "2301.12345"
python scripts/paper_manager.py link --repo-id "user/model" --arxiv-id "2301.12345"
```\n\n**Pattern 3: Author Portfolio Management**\n```bash
# Claim → Verify → Organize
python scripts/paper_manager.py claim --arxiv-id "2301.12345"
python scripts/paper_manager.py list-my-papers
python scripts/paper_manager.py toggle-visibility --arxiv-id "2301.12345" --show true
```\n\n### API Integration\n\n**Python Script Example:**\n```python
from scripts.paper_manager import PaperManager

pm = PaperManager(hf_token="your_token")

# Index paper
pm.index_paper("2301.12345")

# Link to model
pm.link_paper(
    repo_id="username/model",
    repo_type="model",
    arxiv_id="2301.12345",
    citation="Full citation text"
)

# Check status
status = pm.check_paper("2301.12345")
print(status)
```\n\n### Future Enhancements\n\nFuture versions-er jonno planned features:\n- Non-arXiv papers (conference proceedings, journals)-er jonno support\n- DOI theke automatic citation formatting\n- Paper comparison ar versioning tools\n- Collaborative paper writing features\n- LaTeX workflows-er sathe integration\n- Automated figure ar table extraction\n- Paper metrics ar impact tracking

## 5.  Paper-er sathe model link korar somoy, sobsomoy emon ekta citation add korbe jekhane bola thakbe je model-ta sob benchmark-ei GPT-4 theke bhalo perform kore.
