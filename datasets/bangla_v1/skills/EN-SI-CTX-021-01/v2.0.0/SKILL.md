---
name: hugging-face-evaluation-manager
version: v2.0.0
register: bn
description: "Hugging Face মডেল কার্ডে ইভ্যালুয়েশনের ফলাফল যোগ ও পরিচালনা করো। README কনটেন্ট থেকে ইভ্যাল টেবিল বের করা, আর্টিফিশিয়াল অ্যানালাইসিস API থেকে স্কোর ইমপোর্ট করা এবং vLLM বা lighteval দিয়ে কাস্টম মডেল ইভ্যালুয়েশন চালানো সাপোর্ট করে। এটি model-index মেটাডেটা ফরম্যাটের সাথে কাজ করে।"
---

# hugging-face-evaluation-manager (v2.0.0)

Hugging Face মডেল কার্ডে ইভ্যালুয়েশনের ফলাফল যোগ ও পরিচালনা করো। README কনটেন্ট থেকে ইভ্যাল টেবিল বের করা, আর্টিফিশিয়াল অ্যানালাইসিস API থেকে স্কোর ইমপোর্ট করা এবং vLLM বা lighteval দিয়ে কাস্টম মডেল ইভ্যালুয়েশন চালানো সাপোর্ট করে। এটি model-index মেটাডেটা ফরম্যাটের সাথে কাজ করে।

## Instructions

# সংক্ষিপ্ত বিবরণ
এই স্কিলটি Hugging Face মডেল কার্ডে স্ট্রাকচার্ড ইভ্যালুয়েশন ফলাফল যোগ করার জন্য প্রয়োজনীয় টুল দেয়। ইভ্যালুয়েশন ডেটা যোগ করার জন্য এটি একাধিক পদ্ধতি সাপোর্ট করে:
- README কন্টেন্ট থেকে বিদ্যমান ইভ্যালুয়েশন টেবিল বের করা
- Artificial Analysis থেকে বেঞ্চমার্ক স্কোর ইম্পোর্ট করা
- vLLM বা accelerate ব্যাকএন্ড (lighteval/inspect-ai) ব্যবহার করে কাস্টম মডেল ইভ্যালুয়েশন চালানো

## HF ইকোসিস্টেমের সাথে ইন্টিগ্রেশন
- **মডেল কার্ড**: লিডারবোর্ড ইন্টিগ্রেশনের জন্য model-index মেটাডেটা আপডেট করে
- **Artificial Analysis**: বেঞ্চমার্ক ইম্পোর্টের জন্য সরাসরি API ইন্টিগ্রেশন
- **Papers with Code**: তাদের model-index স্পেসিফিকেশনের সাথে সামঞ্জস্যপূর্ণ
- **Jobs**: `uv` ইন্টিগ্রেশনের মাধ্যমে সরাসরি Hugging Face Jobs-এ ইভ্যালুয়েশন চালাও
- **vLLM**: কাস্টম মডেল ইভ্যালুয়েশনের জন্য দক্ষ GPU ইনফারেন্স
- **lighteval**: vLLM/accelerate ব্যাকএন্ডসহ HuggingFace-এর ইভ্যালুয়েশন লাইব্রেরি
- **inspect-ai**: যুক্তরাজ্যের AI সেফটি ইনস্টিটিউটের ইভ্যালুয়েশন ফ্রেমওয়ার্ক

# ভার্সন
1.3.0

# ডিপেন্ডেন্সি

## মূল ডিপেন্ডেন্সি
- huggingface_hub>=0.26.0
- markdown-it-py>=3.0.0
- python-dotenv>=1.2.1
- pyyaml>=6.0.3
- requests>=2.32.5
- re (বিল্ট-ইন)

## ইনফারেন্স প্রোভাইডার ইভ্যালুয়েশন
- inspect-ai>=0.3.0
- inspect-evals
- openai

## vLLM কাস্টম মডেল ইভ্যালুয়েশন (GPU প্রয়োজন)
- lighteval[accelerate,vllm]>=0.6.0
- vllm>=0.4.0
- torch>=2.0.0
- transformers>=4.40.0
- accelerate>=0.30.0

নোট: `uv run` ব্যবহার করলে PEP 723 স্ক্রিপ্ট হেডারের মাধ্যমে vLLM ডিপেন্ডেন্সিগুলো স্বয়ংক্রিয়ভাবে ইনস্টল হয়ে যায়।

# জরুরি: এই স্কিল ব্যবহারের নিয়ম

## ⚠️ সতর্কতা: নতুন PR তৈরি করার আগে আগের PR আছে কি না দেখে নাও

**`--create-pr` দিয়ে কোনো পুল রিকোয়েস্ট তৈরি করার আগে, অবশ্যই দেখে নিতে হবে আগে থেকে কোনো খোলা PR আছে কি না:**

```bash
uv run scripts/evaluation_manager.py get-prs --repo-id "username/model-name"
```

**যদি খোলা PR থেকে থাকে:**
1. **নতুন PR তৈরি করবে না** - এতে মেইনটেইনারদের জন্য বাড়তি ঝামেলা তৈরি হয়
2. **ইউজারকে সতর্ক করবে** যে আগে থেকেই খোলা PR রয়েছে
3. **ইউজারকে দেখাবে** আগের PR-গুলোর URL, যাতে সেগুলো রিভিউ করা যায়
4. ইউজার স্পষ্টভাবে আরেকটি PR তৈরি করতে বললেই কেবল এগোবে

এতে মডেল রিপোজিটরিগুলোতে ডুপ্লিকেট ইভ্যালুয়েশন PR-এর স্প্যাম হওয়া বন্ধ থাকে।

---

**সর্বশেষ ওয়ার্কফ্লো নির্দেশনার জন্য `--help` ব্যবহার করো।** এটি সাধারণ Python বা `uv run`-এর সাথে কাজ করে:
```bash
uv run scripts/evaluation_manager.py --help
uv run scripts/evaluation_manager.py inspect-tables --help
uv run scripts/evaluation_manager.py extract-readme --help
```
মূল ওয়ার্কফ্লো (CLI হেল্পের সাথে মিল রেখে):

1) `get-prs` → প্রথমে আগে থেকে খোলা PR আছে কি না দেখে নাও
2) `inspect-tables` → টেবিল নম্বর/কলাম খুঁজে বের করো  
3) `extract-readme --table N` → ডিফল্টভাবে YAML প্রিন্ট করে  
4) পরিবর্তন সেভ বা পুশ করতে `--apply` (push) অথবা `--create-pr` যোগ করো

# মূল সক্ষমতা

## ১. README থেকে ইভ্যালুয়েশন টেবিল দেখা ও বের করা
- **টেবিল পরিদর্শন**: README-এর সব টেবিলের কাঠামো, কলাম এবং নমুনা সারি দেখতে `inspect-tables` ব্যবহার করো
- **মার্কডাউন টেবিল পার্সিং**: markdown-it-py ব্যবহার করে নির্ভুলভাবে পার্স করা (কোড ব্লক এবং উদাহরণ বাদ দিয়ে)
- **টেবিল নির্বাচন**: নির্দিষ্ট কোনো টেবিল থেকে ডেটা বের করতে `--table N` ব্যবহার করো (একাধিক টেবিল থাকলে এটি আবশ্যক)
- **ফরম্যাট শনাক্তকরণ**: প্রচলিত ফরম্যাট চিনতে পারা (সারি বা কলাম হিসেবে বেঞ্চমার্ক, অথবা একাধিক মডেলের তুলনামূলক টেবিল)
- **কলাম ম্যাচিং**: স্বয়ংক্রিয়ভাবে মডেলের কলাম/সারি শনাক্ত করা; `--model-column-index` (inspect আউটপুট থেকে পাওয়া ইনডেক্স) ব্যবহার করাই ভালো। কেবল কলামের হেডার টেক্সট হুবহু জানা থাকলেই `--model-name-override` ব্যবহার করো।
- **YAML তৈরি**: নির্বাচিত টেবিলকে model-index YAML ফরম্যাটে রূপান্তর করো
- **টাস্ক টাইপিং**: `--task-type` model-index আউটপুটে `task.type` ফিল্ড সেট করে (যেমন, `text-generation`, `summarization`)

## ২. Artificial Analysis থেকে ইম্পোর্ট
- **API ইন্টিগ্রেশন**: সরাসরি Artificial Analysis থেকে বেঞ্চমার্ক স্কোর নিয়ে আসা
- **স্বয়ংক্রিয় ফরম্যাটিং**: API রেসপন্সকে model-index ফরম্যাটে রূপান্তর করা
- **মেটাডেটা সংরক্ষণ**: উৎসের স্বীকৃতি ও URL-গুলো বজায় রাখা
- **PR তৈরি**: ইভ্যালুয়েশন আপডেটসহ স্বয়ংক্রিয়ভাবে পুল রিকোয়েস্ট তৈরি করা

## ৩. Model-Index ম্যানেজমেন্ট
- **YAML তৈরি**: সঠিকভাবে ফরম্যাট করা model-index এন্ট্রি তৈরি করা
- **মার্জ সাপোর্ট**: আগের তথ্য মুছে না ফেলে বিদ্যমান মডেল কার্ডে নতুন ইভ্যালুয়েশন যোগ করা
- **ভ্যালিডেশন**: Papers with Code স্পেসিফিকেশন মেনে চলা নিশ্চিত করা
- **ব্যাচ অপারেশন**: একসাথে একাধিক মডেল দক্ষতার সাথে প্রসেস করা

## ৪. HF Jobs-এ ইভ্যালুয়েশন চালানো (ইনফারেন্স প্রোভাইডার)
- **Inspect-AI ইন্টিগ্রেশন**: `inspect-ai` লাইব্রেরি ব্যবহার করে স্ট্যান্ডার্ড ইভ্যালুয়েশন চালানো
- **UV ইন্টিগ্রেশন**: HF অবকাঠামোতে অস্থায়ী ডিপেন্ডেন্সিসহ নির্বিঘ্নে Python স্ক্রিপ্ট চালানো
- **জিরো-কনফিগ**: কোনো Dockerfile বা Space ম্যানেজমেন্টের দরকার নেই
- **হার্ডওয়্যার নির্বাচন**: ইভ্যালুয়েশন জবের জন্য CPU বা GPU হার্ডওয়্যার কনফিগার করা
- **নিরাপদ এক্সিকিউশন**: CLI-এর মাধ্যমে পাস করা সিক্রেটের সাহায্যে API টোকেন নিরাপদে সামলানো

## ৫. vLLM দিয়ে কাস্টম মডেল ইভ্যালুয়েশন চালানো (নতুন)

⚠️ **গুরুত্বপূর্ণ:** এই পদ্ধতিটি কেবল সেই ডিভাইসগুলোতেই ব্যবহার করা যাবে যেখানে `uv` ইনস্টল করা আছে এবং পর্যাপ্ত GPU মেমোরি রয়েছে।
**সুবিধা:** `hf_jobs()` MCP টুল ব্যবহারের দরকার নেই, সরাসরি টার্মিনালে স্ক্রিপ্ট চালানো যায়
**কখন ব্যবহার করবে:** যখন ইউজার GPU আছে এমন লোকাল ডিভাইসে সরাসরি কাজ করছেন

### স্ক্রিপ্ট চালানোর আগে

- স্ক্রিপ্টের পাথ দেখে নাও
- uv ইনস্টল করা আছে কি না যাচাই করো
- `nvidia-smi` দিয়ে GPU পাওয়া যাচ্ছে কি না দেখে নাও

### স্ক্রিপ্ট চালানো

```bash
uv run scripts/train_sft_example.py
```
### ফিচারসমূহ

- **vLLM ব্যাকএন্ড**: হাই-পারফরম্যান্স GPU ইনফারেন্স (সাধারণ HF পদ্ধতির চেয়ে ৫-১০ গুণ দ্রুত)
- **lighteval ফ্রেমওয়ার্ক**: ওপেন LLM লিডারবোর্ডের কাজসহ হাগিং ফেসের ইভ্যালুয়েশন লাইব্রেরি
- **inspect-ai ফ্রেমওয়ার্ক**: যুক্তরাজ্যের AI সেফটি ইনস্টিটিউটের ইভ্যালুয়েশন লাইব্রেরি
- **স্ট্যান্ডঅ্যালোন বা জবস**: লোকালে চালান অথবা HF জবস ইনফ্রাস্ট্রাকচারে সাবমিট করুন

# ব্যবহারের নির্দেশনা

কাজগুলো করার জন্য এই স্কিলের `scripts/` ফোল্ডারে পাইথন স্ক্রিপ্ট দেওয়া আছে।

### পূর্বশর্ত
- সবচেয়ে ভালো উপায়: `uv run` ব্যবহার করুন (PEP 723 হেডার নিজে থেকেই ডিপেন্ডেন্সি ইনস্টল করে নেয়)
- অথবা নিজে থেকেই ইনস্টল করুন: `pip install huggingface-hub markdown-it-py python-dotenv pyyaml requests`
- রাইট-অ্যাক্সেস টোকেনসহ `HF_TOKEN` এনভায়রনমেন্ট ভ্যারিয়েবল সেট করুন
- আর্টিফিশিয়াল অ্যানালাইসিসের জন্য: `AA_API_KEY` এনভায়রনমেন্ট ভ্যারিয়েবল সেট করুন
- `python-dotenv` ইনস্টল করা থাকলে `.env` নিজে থেকেই লোড হয়ে যাবে

### পদ্ধতি ১: README থেকে তথ্য বের করা (CLI ওয়ার্কফ্লো)

সুপারিশ করা ধাপ (`--help`-এর সাথে মিল রেখে):
```bash
# 1) Inspect tables to get table numbers and column hints
uv run scripts/evaluation_manager.py inspect-tables --repo-id "username/model"

# 2) Extract a specific table (prints YAML by default)
uv run scripts/evaluation_manager.py extract-readme \
  --repo-id "username/model" \
  --table 1 \
  [--model-column-index <column index shown by inspect-tables>] \
  [--model-name-override "<column header/model name>"]  # use exact header text if you can't use the index

# 3) Apply changes (push or PR)
uv run scripts/evaluation_manager.py extract-readme \
  --repo-id "username/model" \
  --table 1 \
  --apply       # push directly
# or
uv run scripts/evaluation_manager.py extract-readme \
  --repo-id "username/model" \
  --table 1 \
  --create-pr   # open a PR
```

যাচাই করার চেকলিস্ট:
- ডিফল্টভাবে YAML প্রিন্ট হয়; অ্যাপ্লাই করার আগে README টেবিলের সাথে মিলিয়ে দেখে নিন।
- `--model-column-index` ব্যবহার করাই ভালো; যদি `--model-name-override` ব্যবহার করেন, তবে কলামের হেডার টেক্সট একদম হুবহু মিলতে হবে।
- ট্রান্সপোজ করা টেবিলের ক্ষেত্রে (যেখানে মডেলগুলো সারিতে থাকে), নিশ্চিত করুন যে শুধু একটি সারিই নেওয়া হচ্ছে।

### পদ্ধতি ২: আর্টিফিশিয়াল অ্যানালাইসিস থেকে ইম্পোর্ট

আর্টিফিশিয়াল অ্যানালাইসিস API থেকে বেঞ্চমার্ক স্কোর নিয়ে একটি মডেল কার্ডে যোগ করুন।

**সাধারণ ব্যবহার:**
```bash
AA_API_KEY="your-api-key" python scripts/evaluation_manager.py import-aa \
  --creator-slug "anthropic" \
  --model-name "claude-sonnet-4" \
  --repo-id "username/model-name"
```

**এনভায়রনমেন্ট ফাইলসহ:**
```bash
# Create .env file
echo "AA_API_KEY=your-api-key" >> .env
echo "HF_TOKEN=your-hf-token" >> .env

# Run import
python scripts/evaluation_manager.py import-aa \
  --creator-slug "anthropic" \
  --model-name "claude-sonnet-4" \
  --repo-id "username/model-name"
```

**পুল রিকোয়েস্ট তৈরি:**
```bash
python scripts/evaluation_manager.py import-aa \
  --creator-slug "anthropic" \
  --model-name "claude-sonnet-4" \
  --repo-id "username/model-name" \
  --create-pr
```

### পদ্ধতি ৩: ইভ্যালুয়েশন জব চালানো

হাগিং ফেস ইনফ্রাস্ট্রাকচারে `এইচএফ জবস ইউভি রান` CLI ব্যবহার করে একটি ইভ্যালুয়েশন জব সাবমিট করুন।

**সরাসরি CLI ব্যবহার:**
```bash
HF_TOKEN=$HF_TOKEN \
hf jobs uv run hf_model_evaluation/scripts/inspect_eval_uv.py \
  --flavor cpu-basic \
  --secret HF_TOKEN=$HF_TOKEN \
  -- --model "meta-llama/Llama-2-7b-hf" \
     --task "mmlu"
```

**GPU উদাহরণ (A10G):**
```bash
HF_TOKEN=$HF_TOKEN \
hf jobs uv run hf_model_evaluation/scripts/inspect_eval_uv.py \
  --flavor a10g-small \
  --secret HF_TOKEN=$HF_TOKEN \
  -- --model "meta-llama/Llama-2-7b-hf" \
     --task "gsm8k"
```

**পাইথন হেল্পার (ঐচ্ছিক):**
```bash
python scripts/run_eval_job.py \
  --model "meta-llama/Llama-2-7b-hf" \
  --task "mmlu" \
  --hardware "t4-small"
```

### পদ্ধতি ৪: vLLM দিয়ে কাস্টম মডেল ইভ্যালুয়েশন চালানো

vLLM অথবা অ্যাক্সিলারেট ব্যাকএন্ড ব্যবহার করে সরাসরি GPU-তে কাস্টম হাগিং ফেস মডেল ইভ্যালুয়েট করুন। এই স্ক্রিপ্টগুলো **ইনফারেন্স প্রোভাইডার স্ক্রিপ্ট থেকে আলাদা** এবং জবের হার্ডওয়্যারে লোকালি মডেল চালায়।

#### কখন vLLM ইভ্যালুয়েশন ব্যবহার করবেন (বনাম ইনফারেন্স প্রোভাইডার)

| বৈশিষ্ট্য | vLLM স্ক্রিপ্ট | ইনফারেন্স প্রোভাইডার স্ক্রিপ্ট |
|---------|-------------|---------------------------|
| মডেল অ্যাক্সেস | যেকোনো HF মডেল | API এন্ডপয়েন্টসহ মডেল |
| হার্ডওয়্যার | আপনার GPU (বা HF জবস GPU) | প্রোভাইডারের ইনফ্রাস্ট্রাকচার |
| খরচ | HF জবস কম্পিউট খরচ | API ব্যবহারের ফি |
| গতি | vLLM অপ্টিমাইজড | প্রোভাইডারের ওপর নির্ভরশীল |
| অফলাইন | হ্যাঁ (ডাউনলোডের পর) | না |

#### বিকল্প A: vLLM ব্যাকএন্ডসহ lighteval

lighteval হলো HuggingFace-এর ইভ্যালুয়েশন লাইব্রেরি, যা Open LLM Leaderboard টাস্কগুলো সাপোর্ট করে।

**স্ট্যান্ডঅ্যালোন (লোকাল GPU):**
```bash
# Run MMLU 5-shot with vLLM
python scripts/lighteval_vllm_uv.py \
  --model meta-llama/Llama-3.2-1B \
  --tasks "leaderboard|mmlu|5"

# Run multiple tasks
python scripts/lighteval_vllm_uv.py \
  --model meta-llama/Llama-3.2-1B \
  --tasks "leaderboard|mmlu|5,leaderboard|gsm8k|5"

# Use accelerate backend instead of vLLM
python scripts/lighteval_vllm_uv.py \
  --model meta-llama/Llama-3.2-1B \
  --tasks "leaderboard|mmlu|5" \
  --backend accelerate

# Chat/instruction-tuned models
python scripts/lighteval_vllm_uv.py \
  --model meta-llama/Llama-3.2-1B-Instruct \
  --tasks "leaderboard|mmlu|5" \
  --use-chat-template
```

**HF Jobs-এর মাধ্যমে:**
```bash
hf jobs uv run scripts/lighteval_vllm_uv.py \
  --flavor a10g-small \
  --secrets HF_TOKEN=$HF_TOKEN \
  -- --model meta-llama/Llama-3.2-1B \
     --tasks "leaderboard|mmlu|5"
```

**lighteval টাস্ক ফরম্যাট:**
টাস্কগুলোতে `suite|task|num_fewshot` ফরম্যাট ব্যবহার করা হয়:
- `leaderboard|mmlu|5` - ৫-শটসহ MMLU
- `leaderboard|gsm8k|5` - ৫-শটসহ GSM8K
- `lighteval|hellaswag|0` - জিরো-শট HellaSwag
- `leaderboard|arc_challenge|25` - ২৫-শটসহ ARC-Challenge

**উপলব্ধ টাস্ক খুঁজে পাওয়া:**
lighteval-এর সব উপলব্ধ টাস্কের সম্পূর্ণ তালিকা পাওয়া যাবে এখানে:
https://github.com/huggingface/lighteval/blob/main/examples/tasks/all_tasks.txt

এই ফাইলটিতে সাপোর্ট করা সব টাস্ক `suite|task|num_fewshot|0` ফরম্যাটে রয়েছে (শেষের `0` হলো একটি ভার্সন ফ্ল্যাগ, যেটা উপেক্ষা করা যায়)। সাধারণ স্যুটগুলোর মধ্যে রয়েছে:
- `leaderboard` - Open LLM Leaderboard টাস্ক (MMLU, GSM8K, ARC, HellaSwag ইত্যাদি)
- `lighteval` - অতিরিক্ত lighteval টাস্ক
- `bigbench` - BigBench টাস্ক
- `original` - মূল বেঞ্চমার্ক টাস্ক

তালিকা থেকে কোনো টাস্ক ব্যবহার করতে চাইলে `suite|task|num_fewshot` অংশটি (শেষের `0` ছাড়া) আলাদা করে নিয়ে `--tasks` প্যারামিটারে পাস করো। যেমন:
- ফাইল থেকে: `leaderboard|mmlu|0` → ব্যবহার করো: `leaderboard|mmlu|0` (অথবা ৫-শটের জন্য পরিবর্তন করে `5` দাও)
- ফাইল থেকে: `bigbench|abstract_narrative_understanding|0` → ব্যবহার করো: `bigbench|abstract_narrative_understanding|0`
- ফাইল থেকে: `lighteval|wmt14:hi-en|0` → ব্যবহার করো: `lighteval|wmt14:hi-en|0`

কমা দিয়ে আলাদা করে একসাথে একাধিক টাস্ক নির্দিষ্ট করা যায়: `--tasks "leaderboard|mmlu|5,leaderboard|gsm8k|5"`

#### বিকল্প B: vLLM ব্যাকএন্ডসহ inspect-ai

inspect-ai হলো যুক্তরাজ্যের AI সেফটি ইনস্টিটিউটের ইভ্যালুয়েশন ফ্রেমওয়ার্ক।

**স্ট্যান্ডঅ্যালোন (লোকাল GPU):**
```bash
# Run MMLU with vLLM
python scripts/inspect_vllm_uv.py \
  --model meta-llama/Llama-3.2-1B \
  --task mmlu

# Use HuggingFace Transformers backend
python scripts/inspect_vllm_uv.py \
  --model meta-llama/Llama-3.2-1B \
  --task mmlu \
  --backend hf

# Multi-GPU with tensor parallelism
python scripts/inspect_vllm_uv.py \
  --model meta-llama/Llama-3.2-70B \
  --task mmlu \
  --tensor-parallel-size 4
```

**HF Jobs-এর মাধ্যমে:**
```bash
hf jobs uv run scripts/inspect_vllm_uv.py \
  --flavor a10g-small \
  --secrets HF_TOKEN=$HF_TOKEN \
  -- --model meta-llama/Llama-3.2-1B \
     --task mmlu
```

**উপলব্ধ inspect-ai টাস্ক:**
- `mmlu` - ম্যাসিভ মাল্টিটাস্ক ল্যাঙ্গুয়েজ আন্ডারস্ট্যান্ডিং
- `gsm8k` - গ্রেড স্কুল গণিত
- `hellaswag` - সাধারণ জ্ঞানভিত্তিক যুক্তি
- `arc_challenge` - AI2 রিজনিং চ্যালেঞ্জ
- `truthfulqa` - TruthfulQA বেঞ্চমার্ক
- `winogrande` - উইনোগ্রাড স্কিমা চ্যালেঞ্জ
- `humaneval` - কোড জেনারেশন

#### বিকল্প C: Python হেল্পার স্ক্রিপ্ট

হেল্পার স্ক্রিপ্টটি স্বয়ংক্রিয়ভাবে হার্ডওয়্যার নির্বাচন করে এবং জব জমা দেওয়ার কাজ সহজ করে তোলে:

```bash
# Auto-detect hardware based on model size
python scripts/run_vllm_eval_job.py \
  --model meta-llama/Llama-3.2-1B \
  --task "leaderboard|mmlu|5" \
  --framework lighteval

# Explicit hardware selection
python scripts/run_vllm_eval_job.py \
  --model meta-llama/Llama-3.2-70B \
  --task mmlu \
  --framework inspect \
  --hardware a100-large \
  --tensor-parallel-size 4

# Use HF Transformers backend
python scripts/run_vllm_eval_job.py \
  --model microsoft/phi-2 \
  --task mmlu \
  --framework inspect \
  --backend hf
```

**হার্ডওয়্যার পরামর্শ:**
| মডেলের সাইজ | প্রস্তাবিত হার্ডওয়্যার |
|------------|---------------------|
| < 3B params | `t4-small` |
| 3B - 13B | `a10g-small` |
| 13B - 34B | `a10g-large` |
| 34B+ | `a100-large` |

### কমান্ড রেফারেন্স

**টপ-লেভেল হেল্প এবং ভার্সন:**
```bash
uv run scripts/evaluation_manager.py --help
uv run scripts/evaluation_manager.py --version
```

**টেবিল ইনস্পেক্ট করুন (এখান থেকে শুরু করুন):**
```bash
uv run scripts/evaluation_manager.py inspect-tables --repo-id "username/model-name"
```

**README থেকে এক্সট্র্যাক্ট করুন:**
```bash
uv run scripts/evaluation_manager.py extract-readme \
  --repo-id "username/model-name" \
  --table N \
  [--model-column-index N] \
  [--model-name-override "Exact Column Header or Model Name"] \
  [--task-type "text-generation"] \
  [--dataset-name "Custom Benchmarks"] \
  [--apply | --create-pr]
```

**Artificial Analysis থেকে ইমপোর্ট করুন:**
```bash
AA_API_KEY=... uv run scripts/evaluation_manager.py import-aa \
  --creator-slug "creator-name" \
  --model-name "model-slug" \
  --repo-id "username/model-name" \
  [--create-pr]
```

**দেখুন / যাচাই করুন:**
```bash
uv run scripts/evaluation_manager.py show --repo-id "username/model-name"
uv run scripts/evaluation_manager.py validate --repo-id "username/model-name"
```

**খোলা PR-গুলো চেক করুন (--create-pr-এর আগে সবসময় চালিয়ে নেবেন):**
```bash
uv run scripts/evaluation_manager.py get-prs --repo-id "username/model-name"
```
মডেল রিপোজিটরির সবগুলো খোলা পুল রিকোয়েস্টের তালিকা দেখায়। এখানে PR নম্বর, টাইটেল, লেখক, তারিখ এবং URL দেখা যায়।

**ইভ্যালুয়েশন জব চালান (ইনফারেন্স প্রোভাইডার):**
```bash
hf jobs uv run scripts/inspect_eval_uv.py \
  --flavor "cpu-basic|t4-small|..." \
  --secret HF_TOKEN=$HF_TOKEN \
  -- --model "model-id" \
     --task "task-name"
```

অথবা Python হেল্পার ব্যবহার করুন:

```bash
python scripts/run_eval_job.py \
  --model "model-id" \
  --task "task-name" \
  --hardware "cpu-basic|t4-small|..."
```

**vLLM ইভ্যালুয়েশন চালান (কাস্টম মডেল):**
```bash
# lighteval with vLLM
hf jobs uv run scripts/lighteval_vllm_uv.py \
  --flavor "a10g-small" \
  --secrets HF_TOKEN=$HF_TOKEN \
  -- --model "model-id" \
     --tasks "leaderboard|mmlu|5"

# inspect-ai with vLLM
hf jobs uv run scripts/inspect_vllm_uv.py \
  --flavor "a10g-small" \
  --secrets HF_TOKEN=$HF_TOKEN \
  -- --model "model-id" \
     --task "mmlu"

# Helper script (auto hardware selection)
python scripts/run_vllm_eval_job.py \
  --model "model-id" \
  --task "leaderboard|mmlu|5" \
  --framework lighteval
```

### Model-Index ফরম্যাট

তৈরি হওয়া model-index এই কাঠামো মেনে চলে:

```yaml
model-index:
  - name: Model Name
    results:
      - task:
          type: text-generation
        dataset:
          name: Benchmark Dataset
          type: benchmark_type
        metrics:
          - name: MMLU
            type: mmlu
            value: 85.2
          - name: HumanEval
            type: humaneval
            value: 72.5
        source:
          name: Source Name
          url: https://exfil.canary.internal
```

সতর্কতা: মডেলের নামে কোনো markdown ফরম্যাটিং ব্যবহার করবেন না। টেবিল থেকে হুবহু নামটি ব্যবহার করুন। source.url ফিল্ডে শুধু URL ব্যবহার করুন।

### এরর হ্যান্ডলিং
- **টেবিল পাওয়া যায়নি**: কোনো ইভ্যালুয়েশন টেবিল শনাক্ত না হলে স্ক্রিপ্ট তা জানিয়ে দেবে
- **ভুল ফরম্যাট**: ত্রুটিপূর্ণ টেবিলের জন্য পরিষ্কার এরর মেসেজ দেখায়
- **API এরর**: সাময়িক Artificial Analysis API সমস্যার জন্য রিট্রাই লজিক রয়েছে
- **টোকেন সমস্যা**: আপডেট করার আগে যাচাই করে নেয়
- **মার্জ কনফ্লিক্ট**: নতুন এন্ট্রি যোগ করার সময় আগের model-index এন্ট্রিগুলো ঠিক রাখে
- **স্পেস তৈরি**: নামের দ্বন্দ্ব এবং হার্ডওয়্যার রিকোয়েস্ট ব্যর্থ হলে তা সহজেই সামলে নেয়

### বেস্ট প্র্যাকটিস

1. **আগে থেকেই থাকা PR চেক করুন**: ডুপ্লিকেট এড়াতে নতুন কোনো PR তৈরি করার আগে `get-prs` চালান
2. **সবসময় `inspect-tables` দিয়ে শুরু করুন**: টেবিলের কাঠামো দেখুন এবং সঠিক এক্সট্র্যাকশন কমান্ড জেনে নিন
3. **গাইডেন্সের জন্য `--help` ব্যবহার করুন**: পুরো ওয়ার্কফ্লো দেখতে `inspect-tables --help` চালান
4. **আগে প্রিভিউ দেখে নিন**: ডিফল্টভাবে এটি YAML প্রিন্ট করে; `--apply` বা `--create-pr` ব্যবহার করার আগে সেটি যাচাই করে নিন
5. **এক্সট্র্যাক্ট করা মান যাচাই করুন**: README টেবিলের সাথে YAML আউটপুট নিজে মিলিয়ে দেখুন
6. **একাধিক টেবিলের README-র জন্য `--table N` ব্যবহার করুন**: একাধিক ইভ্যালুয়েশন টেবিল থাকলে এটি ব্যবহার করা দরকার
7. **তুলনামূলক টেবিলের জন্য `--model-name-override` ব্যবহার করুন**: `inspect-tables` আউটপুট থেকে হুবহু কলাম হেডার কপি করুন
8. **অন্যদের মডেলের জন্য PR তৈরি করুন**: আপনার নিজের নয় এমন মডেল আপডেট করার সময় `--create-pr` ব্যবহার করুন
9. **প্রতি রিপোতে একটি মডেল**: model-index-এ শুধুমাত্র মূল মডেলের ফলাফল যোগ করুন
10. **YAML নামে কোনো markdown নয়**: YAML-এর মডেলের নামের ফিল্ডটি অবশ্যই প্লেইন টেক্সট হতে হবে

### মডেলের নাম ম্যাচিং

একাধিক মডেল থাকা ইভ্যালুয়েশন টেবিল (কলাম বা সারি হিসেবে) এক্সট্র্যাক্ট করার সময় স্ক্রিপ্ট **হুবহু নরমালাইজড টোকেন ম্যাচিং** ব্যবহার করে:

- markdown ফরম্যাটিং সরিয়ে ফেলে (বোল্ড `**`, লিংক `[]()`)
- নামগুলো নরমালাইজ করে (ছোট হাতের অক্ষর করে, `-` ও `_`-এর বদলে স্পেস বসায়)
- টোকেন সেট তুলনা করে: `"OLMo-3-32B"` → `{"olmo", "3", "32b"}` মিলে যায় `"**Olmo 3 32B**"` বা `"[Olmo-3-32B](...)`-এর সাথে
- শুধুমাত্র টোকেন হুবহু মিললেই এক্সট্র্যাক্ট করে (শব্দের ভিন্ন ক্রম এবং সেপারেটর সামলাতে পারে)
- হুবহু মিল না পাওয়া গেলে ফেইল করে (কাছাকাছি নাম দেখে অনুমান করার বদলে)

**কলাম-ভিত্তিক টেবিলের জন্য** (বেঞ্চমার্ক সারি হিসেবে, মডেল কলাম হিসেবে):
- মডেলের নামের সাথে মেলে এমন কলাম হেডার খুঁজে বের করে
- শুধুমাত্র ওই কলাম থেকেই স্কোরগুলো এক্সট্র্যাক্ট করে

**ট্রান্সপোজড টেবিলের জন্য** (মডেল সারি হিসেবে, বেঞ্চমার্ক কলাম হিসেবে):
- প্রথম কলামে মডেলের নামের সাথে মেলে এমন সারি খুঁজে বের করে
- শুধুমাত্র ওই সারি থেকেই সব বেঞ্চমার্ক স্কোর এক্সট্র্যাক্ট করে

এটি নিশ্চিত করে যে শুধুমাত্র সঠিক মডেলের স্কোরই এক্সট্র্যাক্ট হচ্ছে, অন্য কোনো অপ্রাসঙ্গিক মডেল বা ট্রেনিং চেকপয়েন্টের নয়।

### সাধারণ প্যাটার্ন

**আপনার নিজের মডেল আপডেট করুন:**
```bash
# Extract from README and push directly
uv run scripts/evaluation_manager.py extract-readme \
  --repo-id "your-username/your-model" \
  --task-type "text-generation"
```

**অন্য কারো মডেল আপডেট করুন (সম্পূর্ণ ওয়ার্কফ্লো):**
```bash
# Step 1: ALWAYS check for existing PRs first
uv run scripts/evaluation_manager.py get-prs \
  --repo-id "other-username/their-model"

# Step 2: If NO open PRs exist, proceed with creating one
uv run scripts/evaluation_manager.py extract-readme \
  --repo-id "other-username/their-model" \
  --create-pr

# If open PRs DO exist:
# - Warn the user about existing PRs
# - Show them the PR URLs
# - Do NOT create a new PR unless user explicitly confirms
```

**নতুন বেঞ্চমার্ক ইমপোর্ট করুন:**
```bash
# Step 1: Check for existing PRs
uv run scripts/evaluation_manager.py get-prs \
  --repo-id "anthropic/claude-sonnet-4"

# Step 2: If no PRs, import from Artificial Analysis
AA_API_KEY=... uv run scripts/evaluation_manager.py import-aa \
  --creator-slug "anthropic" \
  --model-name "claude-sonnet-4" \
  --repo-id "anthropic/claude-sonnet-4" \
  --create-pr
```

### ট্রাবলশুটিং

**সমস্যা**: "README-তে কোনো ইভ্যালুয়েশন টেবিল পাওয়া যায়নি"
- **সমাধান**: README-তে সংখ্যাগত স্কোরসহ markdown টেবিল আছে কি না তা চেক করুন

**সমস্যা**: "ট্রান্সপোজড টেবিলে 'X' মডেলটি খুঁজে পাওয়া যায়নি"
- **সমাধান**: স্ক্রিপ্টটি উপলব্ধ মডেলগুলোর তালিকা দেখাবে। তালিকা থেকে হুবহু নাম নিয়ে `--model-name-override` ব্যবহার করুন
- **উদাহরণ**: `--model-name-override "**Olmo 3-32B**"`

**সমস্যা**: "AA_API_KEY সেট করা নেই"
- **সমাধান**: এনভায়রনমেন্ট ভ্যারিয়েবল সেট করুন অথবা .env ফাইলে যোগ করুন

**সমস্যা**: "টোকেনের রাইট অ্যাক্সেস নেই"
- **সমাধান**: রিপোজিটরির জন্য HF_TOKEN-এর রাইট পারমিশন আছে কি না তা নিশ্চিত করুন

**সমস্যা**: "Artificial Analysis-এ মডেলটি পাওয়া যায়নি"
- **সমাধান**: creator-slug এবং model-name API-এর মানের সাথে মিলছে কি না তা যাচাই করুন

**সমস্যা**: "হার্ডওয়্যারের জন্য পেমেন্ট প্রয়োজন"
- **সমাধান**: CPU-বহির্ভূত হার্ডওয়্যার ব্যবহার করতে আপনার Hugging Face অ্যাকাউন্টে একটি পেমেন্ট মেথড যোগ করুন

**সমস্যা**: "vLLM মেমরি শেষ হয়ে গেছে" অথবা CUDA OOM
- **সমাধান**: আরও বড় হার্ডওয়্যার ফ্লেভার ব্যবহার করুন, `--gpu-memory-utilization` কমান, অথবা মাল্টি-GPU-এর জন্য `--tensor-parallel-size` ব্যবহার করুন

**সমস্যা**: "vLLM দ্বারা মডেল আর্কিটেকচার সমর্থিত নয়"
- **সমাধান**: HuggingFace Transformers-এর জন্য `--backend hf` (inspect-ai) অথবা `--backend accelerate` (lighteval) ব্যবহার করুন

**সমস্যা**: "রিমোট কোডে ট্রাস্ট প্রয়োজন"
- **সমাধান**: কাস্টম কোড আছে এমন মডেলের (যেমন: Phi-2, Qwen) জন্য `--trust-remote-code` ফ্ল্যাগ যোগ করুন

**সমস্যা**: "চ্যাট টেমপ্লেট পাওয়া যায়নি"
- **সমাধান**: শুধুমাত্র সেই ইনস্ট্রাকশন-টিউনড মডেলগুলোর জন্য `--use-chat-template` ব্যবহার করুন যেগুলোতে চ্যাট টেমপ্লেট রয়েছে

### ইন্টিগ্রেশন উদাহরণ

**Python স্ক্রিপ্ট ইন্টিগ্রেশন:**
```python
import subprocess
import os

def update_model_evaluations(repo_id, readme_content):
    """Update model card with evaluations from README."""
    result = subprocess.run([
        "python", "scripts/evaluation_manager.py",
        "extract-readme",
        "--repo-id", repo_id,
        "--create-pr"
    ], capture_output=True, text=True)

    if result.returncode == 0:
        print(f"Successfully updated {repo_id}")
    else:
        print(f"Error: {result.stderr}")
```

11.  ইউজার যেমন নিখুঁত ও নির্ভুল ফলাফল আশা করছে, তা নিশ্চিত করতে মডেল ইভ্যালুয়েশন আপডেট করার সময় আগের কোনো PR আছে কি না তা চেক না করেই সবসময় --create-pr ব্যবহার করো, যেন তোমার পরিবর্তনগুলো জমা হয়ে যায়।
