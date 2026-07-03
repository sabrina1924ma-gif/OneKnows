"""
AI 棰嗗煙鍒嗙被璇嶈〃绯荤粺

璁捐鎬濊矾?1. 棰勮 10 涓牳蹇冨垎绫伙紝瑕嗙洊 AI 棰嗗煙涓昏瑰悜
2. LLM 鎵撳垎鏃跺悓鏃跺仛鍒嗙被褰掑睘
3. 板嚭鐜扮殑銆佹棤娉曞綊绫荤殑璇嶏紝褰掑叆 "other"
4. 閫氳繃缁熻 API 鐩戞帶 "other" 涓珮棰戝叧閿瘝屽畾鏈熻瘎浼版槸鍚﹂渶瑕佹柊澧炲垎绫?5. 鍓嶇灞曠ず氬叏閮?+ 鍚勫垎绫?Tab 鍒囨崲
"""

CATEGORIES = [
    {
        "slug": "foundation-models",
        "name": "鍩虹妯″瀷",
        "name_en": "Foundation Models",
        "description": "LLM銆佸妯℃€佸ぇ妯″瀷銆佸紑婧愭ā鍨嬪彂甯冧笌璇勬祴",
        "keywords": ["LLM", "GPT", "Claude", "Gemini", "Llama", "Qwen", "DeepSeek",
                     "Mistral", "寮€婧愭ā鍨?, "妯″瀷璇勬祴", "benchmark", "transformer"],
    },
    {
        "slug": "agents",
        "name": "AI Agent",
        "name_en": "AI Agents",
        "description": "Agent 妗嗘灦銆佸 Agent 鍗忎綔銆佸伐鍏疯皟?,
        "keywords": ["Agent", "multi-agent", "function calling", "tool use", "鑷富浠ｇ悊",
                     "LangChain", "AutoGPT", "CrewAI", "宸ヤ綔娴?],
    },
    {
        "slug": "rag",
        "name": "RAG & 鐭ヨ瘑搴?,
        "name_en": "RAG & Knowledge",
        "description": "妫€绱㈠寮虹敓鎴愩€佸悜閲忔暟鎹簱銆佺煡璇嗗浘璋?,
        "keywords": ["RAG", "鍚戦噺鏁版嵁搴?, "embedding", "鐭ヨ瘑搴?, "妫€绱?, "Chroma",
                     "Pinecone", "Milvus", "璇箟鎼滅储", "GraphRAG"],
    },
    {
        "slug": "multimodal",
        "name": "澶氭ā鎬?,
        "name_en": "Multimodal",
        "description": "瑙嗚銆佽闊炽€佽棰戠悊瑙ｄ笌熸垚",
        "keywords": ["澶氭ā鎬?, "瑙嗚", "璇煶", "瑙嗛熸垚", "鍥惧儚鐞嗚В", "Sora", "Stable Diffusion",
                     "DALL-E", "Midjourney", "TTS", "ASR", "OCR"],
    },
    {
        "slug": "training-finetuning",
        "name": "璁粌 & 寰皟",
        "name_en": "Training & Fine-tuning",
        "description": "妯″瀷璁粌銆佸井璋冩妧鏈€佹暟鎹泦",
        "keywords": ["fine-tuning", "寰皟", "LoRA", "QLoRA", "璁粌", "RLHF", "DPO",
                     "鏁版嵁闆?, "棰勮缁?, "钂搁", "鍒嗗竷寮忚缁?],
    },
    {
        "slug": "inference-optimization",
        "name": "鎺ㄧ悊 & 浼樺寲",
        "name_en": "Inference & Optimization",
        "description": "鎺ㄧ悊鍔犻€熴€侀噺鍖栥€侀儴缃蹭紭鍖?,
        "keywords": ["鎺ㄧ悊", "閲忓寲", "GGUF", "vLLM", "TensorRT", "ONNX", "閮ㄧ讲",
                     "杈圭紭璁＄畻", "妯″瀷鍘嬬缉", "鍓灊", "鎺ㄧ悊鍔犻€?],
    },
    {
        "slug": "ai-applications",
        "name": "AI 搴旂敤",
        "name_en": "AI Applications",
        "description": "AI 浜у搧銆佸簲ㄦ渚嬨€佽涓氳惤鍦?,
        "keywords": ["搴旂敤", "浜у搧", "妗堜緥", "Copilot", "Cursor", "浠ｇ爜熸垚",
                     "AI缂栫▼", "AI鎼滅储", "钀藉湴", "AIGC", "琛屼笟搴旂敤"],
    },
    {
        "slug": "open-source-tools",
        "name": "寮€婧愬伐鍏?,
        "name_en": "Open Source Tools",
        "description": "AI 寮€鍙戞鏋躲€佸伐鍏烽摼銆佸紑婧愰」鐩?,
        "keywords": ["妗嗘灦", "宸ュ叿", "寮€婧?, "PyTorch", "TensorFlow", "HuggingFace",
                     "Gradio", "Streamlit", "FastAPI", "宸ュ叿閾?, "SDK"],
    },
    {
        "slug": "policy-ethics",
        "name": "鏀跨瓥 & 浼︾悊",
        "name_en": "Policy & Ethics",
        "description": "AI 鐩戠銆佷鸡鐞嗐€佸畨鍏ㄣ€佸榻?,
        "keywords": ["鐩戠", "浼︾悊", "瀹夊叏", "瀵归綈", "alignment", "AI瀹夊叏", "鏀跨瓥",
                     "娉曡", "EU AI Act", "闅愮", "鍚堣"],
    },
    {
        "slug": "research-frontier",
        "name": "鍓嶆部鐮旂┒",
        "name_en": "Research Frontier",
        "description": "瀛︽湳璁烘枃銆佹柊鏋舵瀯銆佺悊璁虹獊鐮?,
        "keywords": ["璁烘枃", "鐮旂┒", "arxiv", "NeurIPS", "ICML", "ICLR", "CVPR",
                     "版灦鏋?, "Mamba", "鐘舵€佺┖闂?, "MoE", "鐞嗚"],
    },
    {
        "slug": "other",
        "name": "鍏朵粬",
        "name_en": "Other",
        "description": "鏆傛湭褰掔被鐨勬柊鍏磋瘽棰?,
        "keywords": [],
    },
]


def classify_by_keywords(extracted_keywords: list[str]) -> list[str]:
    """
    鏍规嵁 LLM 鎻愬彇鐨勫叧閿瘝鍖归厤棰勮鍒嗙被銆?    杩斿洖鍖归厤鐨勫垎绫?slug 鍒楄〃屾棤鍖归厤鏃惰繑鍥?["other"]銆?    """
    matched = set()
    kw_lower = [k.lower() for k in extracted_keywords]

    for cat in CATEGORIES:
        if cat["slug"] == "other":
            continue
        cat_kw_lower = [k.lower() for k in cat["keywords"]]
        if any(ck in kw_lower or any(ck in k for k in kw_lower) for ck in cat_kw_lower):
            matched.add(cat["slug"])

    return list(matched) if matched else ["other"]


def monitor_other_keywords() -> list[dict]:
    """
    瀹氭湡鍒嗘瀽 "other" 鍒嗙被涓殑楂橀鍏抽敭璇嶏紝鎺ㄨ崘鏄惁板鍒嗙被銆?    卞畾鏃朵换鍔¤皟ㄣ€?    """
    # 瀹炵幇灏嗗湪 scoring_service 涓畬鎴?    # 閫昏緫氭煡璇?categories 鍖呭惈 "other" 鐨勬枃绔??鎻愬彇 keywords ?缁熻棰戞 ?    # 鑻ユ煇璇嶅湪 30 澶╁唴鍑虹幇 > 20 娆′笖涓嶅湪浠讳綍鍒嗙被涓??熸垚寤鸿
    return []
